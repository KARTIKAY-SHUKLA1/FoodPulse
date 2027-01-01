import logging
from pathlib import Path
import pandas as pd
from src.source import observed
from src.model import simulate
from src.database import load, queries


def run():
    for folder in [
        "data/processed",
        "data/synthetic",
        "reports/figures",
        "reports/insights",
        "notebooks",
        "dashboards/excel",
    ]:
        Path(folder).mkdir(parents=True, exist_ok=True)
    frames = {"observed": observed(), **simulate()}
    audit = []
    for key, d in frames.items():
        folder = "processed" if key == "observed" else "synthetic"
        d.to_csv(f"data/{folder}/{key}.csv", index=False)
        audit.append(
            dict(
                table_name=key,
                rows=len(d),
                duplicates=d.duplicated().sum(),
                missing=str(d.isna().sum().loc[lambda x: x > 0].to_dict()),
            )
        )
    pd.DataFrame(audit).to_csv("reports/quality.csv", index=False)
    logging.info(audit)
    engine = load(frames)
    logging.info("Loaded %s", engine.name)
    from src.excel import workbook, strip_save_path
    from src.checks import reconcile
    from src.eda import notebook
    import subprocess
    import os

    q = queries(engine)
    workbook(q)
    if os.name == "nt" and os.getenv("NATIVE_EXCEL", "1") == "1":
        import winreg

        try:
            winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "Excel.Application")
        except FileNotFoundError:
            logging.warning("Excel unavailable, using formula caches")
        else:
            subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    "excel.ps1",
                ],
                check=True,
            )
    strip_save_path()
    reconcile(frames, q)
    logging.info("Reconciled SQL and workbook")
    notebook()
    logging.info("Notebook executed")
    return frames, engine


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        run()
    except Exception:
        logging.exception("Pipeline failed")
        raise
