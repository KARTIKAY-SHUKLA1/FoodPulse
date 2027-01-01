"""Run from the repository root. Only the disposable instance is targeted."""

import os
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time

import pandas as pd
import sqlalchemy as sa

from src.database import load, queries
from src.checks import reconcile


def verify():
    frames = {
        t: pd.read_csv(f"data/{'processed' if t=='observed' else 'synthetic'}/{t}.csv")
        for t in ("observed", "campaigns", "sessions", "events", "orders")
    }
    engine = load(frames)
    try:
        with engine.connect() as db:
            print("MySQL", db.exec_driver_sql("SELECT VERSION()").scalar())
        inspector = sa.inspect(engine)
        assert set(inspector.get_table_names()) == set(frames)
        assert inspector.get_view_names() == ["journey"]
        assert all(
            inspector.get_pk_constraint(t)["constrained_columns"] for t in frames
        )
        assert sum(len(inspector.get_foreign_keys(t)) for t in frames) == 3
        actual = queries(engine, export=False)
        reference = queries(sa.create_engine("sqlite:///foodpulse.db"), export=False)
        for key, frame in actual.items():

            def ordered(d):
                return d.sort_values(list(d.columns)).reset_index(drop=True)

            pd.testing.assert_frame_equal(
                ordered(frame),
                ordered(reference[key]),
                check_dtype=False,
                check_exact=False,
                atol=1e-7,
                rtol=1e-7,
                obj=key,
            )
        reconcile(frames, actual)
        print(
            len(actual), "queries matched SQLite, rows:", sum(map(len, actual.values()))
        )
        print("Python and Excel matched")
    finally:
        engine.dispose()


def main():
    server = Path(os.environ["ProgramFiles"]) / "MySQL/MySQL Server 8.0/bin/mysqld.exe"
    with tempfile.TemporaryDirectory(prefix="foodpulse-") as tmp:
        root = Path(tmp)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        args = [
            str(server),
            "--no-defaults",
            f"--basedir={server.parents[1]}",
            f"--datadir={root/'db'}",
            f"--log-error={root/'server.log'}",
            "--innodb-buffer-pool-size=64M",
            "--skip-log-bin",
        ]
        subprocess.run(args + ["--initialize"], check=True)
        password = secrets.token_hex(24)
        init = root / "start.sql"
        init.write_text(
            "CREATE DATABASE foodpulse;\n"
            f"CREATE USER 'fp'@'127.0.0.1' IDENTIFIED BY '{password}';\n"
            "GRANT ALL ON foodpulse.* TO 'fp'@'127.0.0.1';\n"
            "GRANT SHUTDOWN ON *.* TO 'fp'@'127.0.0.1';\n"
        )
        proc = subprocess.Popen(
            args
            + [
                "--bind-address=127.0.0.1",
                "--mysqlx=OFF",
                "--skip-name-resolve",
                f"--port={port}",
                f"--init-file={init}",
            ]
        )
        os.environ["DATABASE_URL"] = (
            f"mysql+pymysql://fp:{password}@127.0.0.1:{port}/foodpulse"
        )
        admin = sa.create_engine(os.environ["DATABASE_URL"])
        try:
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError("Temporary server exited")
                try:
                    with admin.connect() as db:
                        db.exec_driver_sql("SELECT 1")
                    break
                except sa.exc.OperationalError:
                    time.sleep(0.25)
            else:
                raise TimeoutError("Startup failed")
            init.unlink()
            verify()
        finally:
            if proc.poll() is None:
                try:
                    with admin.connect() as db:
                        db.exec_driver_sql("SHUTDOWN")
                except sa.exc.OperationalError:
                    pass  # MySQL may close the connection during SHUTDOWN.
                finally:
                    admin.dispose()
                try:
                    proc.wait(30)
                finally:
                    if proc.poll() is None:
                        proc.terminate()
                        proc.wait()
            admin.dispose()


if __name__ == "__main__":
    main()
