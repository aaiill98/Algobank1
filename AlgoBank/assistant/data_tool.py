"""
A safe data tool Claude can call to get exact numbers from bank_clean.csv,
instead of guessing. Only fixed operations are allowed (no free code execution).
"""
import pandas as pd
from .knowledge import CLEAN_CSV

_df = None

ALLOWED_COLUMNS = ["age", "job", "marital", "education", "default", "balance", "housing",
                   "loan", "contact", "day", "month", "campaign", "pdays", "previous",
                   "poutcome", "previously_contacted"]
NUMERIC = ["age", "balance", "day", "campaign", "pdays", "previous"]


def _data() -> pd.DataFrame:
    global _df
    if _df is None:
        from pathlib import Path
        # the repo's data/processed copy first, then the copy that ships inside the dashboard folder
        for f in (CLEAN_CSV, Path(CLEAN_CSV).parents[2] / "dashboard" / "data" / "processed" / "bank_clean.csv"):
            if Path(f).exists():
                _df = pd.read_csv(f)
                break
        else:
            raise FileNotFoundError("bank_clean.csv was not found (looked in data/processed and dashboard/data/processed).")
    return _df


TOOL_SPEC = {
    "name": "subscription_stats",
    "description": (
        "Compute exact statistics from the cleaned dataset (data/processed/bank_clean.csv, 45,211 clients, "
        "target y: 1 = subscribed). Returns client count, subscribers and subscription rate (%) per group. "
        "Use it whenever the user asks for a number that is not already in the project notes. "
        "Numeric columns used in group_by are split into bins (e.g. age groups)."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "group_by": {
                "type": "array", "items": {"type": "string", "enum": ALLOWED_COLUMNS},
                "description": "0-2 columns to group by. Empty = overall numbers.",
            },
            "filters": {
                "type": "object",
                "description": 'Optional exact-match filters, e.g. {"housing": "no", "job": "student"}.',
                "additionalProperties": {"type": ["string", "number"]},
            },
            "bins": {
                "type": "integer",
                "description": "Number of bins for numeric group_by columns (default 6).",
            },
        },
        "required": ["group_by"],
    },
}


def subscription_stats(group_by, filters=None, bins=6) -> str:
    df = _data().copy()

    for col, val in (filters or {}).items():
        if col not in ALLOWED_COLUMNS:
            return f"Error: unknown filter column '{col}'."
        if col in NUMERIC + ["previously_contacted"]:
            df = df[df[col] == float(val)]
        else:
            df = df[df[col] == str(val)]
    if df.empty:
        return "No clients match these filters."

    group_by = [c for c in group_by if c in ALLOWED_COLUMNS][:2]
    if not group_by:
        return (f"clients={len(df)}, subscribers={int(df['y'].sum())}, "
                f"rate={df['y'].mean() * 100:.2f}%")

    keys = []
    for col in group_by:
        if col in NUMERIC and df[col].nunique() > 12:
            keys.append(pd.qcut(df[col], q=bins, duplicates="drop").astype(str).rename(col))
        else:
            keys.append(df[col])

    out = df.groupby(keys, observed=True)["y"].agg(clients="count", subscribers="sum", rate="mean")
    out["rate"] = (out["rate"] * 100).round(2)
    out = out.rename(columns={"rate": "rate_%"})
    return out.to_string()
