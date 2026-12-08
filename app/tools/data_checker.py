import json
from pathlib import Path

import pandas as pd


def check_data(csv_path: str = "data/sample_sales.csv") -> dict:
    """Check a CSV for missing values, duplicates and negative numbers."""
    path = Path(csv_path)
    if not path.exists():
        return {"error": f"File not found: {csv_path}"}

    df = pd.read_csv(path)
    num_cols = list(df.select_dtypes(include="number").columns)

    missing = {c: int(n) for c, n in df.isna().sum().items() if n > 0}
    duplicates = int(df.duplicated().sum())
    negatives = {c: int((df[c] < 0).sum()) for c in num_cols if (df[c] < 0).any()}

    clean = df.drop_duplicates().dropna()
    if num_cols:
        clean = clean[(clean[num_cols] >= 0).all(axis=1)]

    issues = []
    if missing:
        issues.append(f"Missing values: {missing}")
    if duplicates:
        issues.append(f"{duplicates} duplicate row(s)")
    if negatives:
        issues.append(f"Negative values: {negatives}")

    summary = {}
    if {"revenue", "units"}.issubset(clean.columns):
        summary = {
            "total_revenue": float(clean["revenue"].sum()),
            "total_units": int(clean["units"].sum()),
        }
        if "region" in clean.columns:
            summary["revenue_by_region"] = {k: float(v) for k, v in clean.groupby("region")["revenue"].sum().items()}

    return {
        "rows_total": int(len(df)),
        "rows_clean": int(len(clean)),
        "issues": issues or ["No issues found"],
        "clean_summary": summary,
    }


def data_report(csv_path: str = "data/sample_sales.csv") -> str:
    return json.dumps(check_data(csv_path), indent=2)
