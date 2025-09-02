import pandas as pd
from pathlib import Path
from .db import Database

def export_all(db: Database, outdir: Path):
    rows = db.all()
    if not rows:
        return
    df = pd.DataFrame(rows)
    csv_path = outdir / "businesses.csv"
    xlsx_path = outdir / "businesses.xlsx"
    df.to_csv(csv_path, index=False, encoding="utf-8")
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="businesses", index=False)
