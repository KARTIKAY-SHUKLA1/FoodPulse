import os
from pathlib import Path
import pandas as pd
import sqlalchemy as sa
from dotenv import load_dotenv


def load(frames):
    load_dotenv()
    engine = sa.create_engine(os.getenv("DATABASE_URL", "sqlite:///foodpulse.db"))
    with engine.begin() as db:
        if engine.name == "sqlite":
            db.exec_driver_sql("PRAGMA foreign_keys=ON")
        for statement in (
            Path("sql/schema.sql").read_text(encoding="utf-8-sig").split(";")
        ):
            if statement.strip():
                db.exec_driver_sql(statement)
        for table, col in [
            ("sessions", "buyer"),
            ("orders", "rid"),
            ("observed", "month"),
        ]:
            name = "ix_" + table + "_" + col
            if name not in {x["name"] for x in sa.inspect(db).get_indexes(table)}:
                db.exec_driver_sql(f"CREATE INDEX {name} ON {table}({col})")
    with engine.begin() as db:
        for table in reversed(frames):
            db.exec_driver_sql("DELETE FROM " + table)
        for table, df in frames.items():
            df.to_sql(table, db, if_exists="append", index=False, chunksize=2000)
            if db.exec_driver_sql("SELECT COUNT(*) FROM " + table).scalar() != len(df):
                raise ValueError(table)
    return engine


def queries(engine, export=True):
    out = {}
    with engine.connect() as db:
        if engine.name == "mysql":
            db.exec_driver_sql("SET SESSION div_precision_increment=12")
        for q in (
            Path("sql/analytics_queries.sql").read_text(encoding="utf-8-sig").split(";")
        ):
            if q.strip():
                name = q.strip().split()[1]
                out[name] = pd.read_sql(sa.text(q), db)
                if export:
                    out[name].to_csv(f"data/processed/{name}.csv", index=False)
    return out
