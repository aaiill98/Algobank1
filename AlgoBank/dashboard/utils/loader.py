"""Shared data loading for the AlgoBank dashboard.

Every page reads files through this module so that file names and column
names live in one place (see SCHEMAS.md). A missing file returns None and
the page shows a "waiting for output" notice instead of placeholder numbers.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent          # dashboard/
REPO_ROOT = ROOT.parent                                 # AlgoBank/
OUTPUTS_DIR = ROOT / "outputs"
CLEAN_FILE = "bank_clean.csv"


def find_clean_data() -> Path | None:
    """Find data/processed/bank_clean.csv even if folders are nested one level off."""
    for base in [REPO_ROOT, ROOT, REPO_ROOT.parent]:
        direct = base / "data" / "processed" / CLEAN_FILE
        if direct.exists():
            return direct
    for base in [REPO_ROOT, REPO_ROOT.parent]:
        for hit in base.glob(f"*/data/processed/{CLEAN_FILE}"):
            return hit
        for hit in base.glob(f"*/*/data/processed/{CLEAN_FILE}"):
            return hit
    return None


_found = find_clean_data()
DATA_DIR = _found.parent if _found else REPO_ROOT / "data" / "processed"
if _found:
    REPO_ROOT = _found.parent.parent.parent

# Cleaned dataset from the Data Engineering workstream (do not move it).
CLEAN_DATA_CANDIDATES = [CLEAN_FILE]

# Agreed output files (one owner each). Keys are used by the pages.
OUTPUT_FILES = {
    "model_metrics": "model_metrics.csv",            # Reuf + Eman
    "calibration": "calibration.csv",                # Reuf + Eman
    "ranked_customers": "ranked_customers.csv",      # Abdulaziz
    "lift_recall": "lift_recall_at_k.csv",           # Abdulaziz
    "feature_importance": "feature_importance.csv",  # Abdulaziz
    "group_ranking": "group_ranking.csv",            # Abdulaziz + Aseel Alamri
    "model_selection": "model_selection.json",       # Eman
}

REQUIRED_COLUMNS = {
    "model_metrics": ["model", "split", "precision", "recall", "pr_auc"],
    "calibration": ["model", "split", "mean_predicted", "fraction_positive"],
    "ranked_customers": ["customer_id", "probability", "rank"],
    "lift_recall": ["k_pct", "model_lift", "model_recall"],
    "feature_importance": ["feature", "importance", "method"],
    "group_ranking": ["group_type", "group", "n_customers", "lift_at_k", "recall_at_k"],
}


def _read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)  # fast C parser
    if df.shape[1] == 1 and ";" in df.columns[0]:  # semicolon-separated file
        df = pd.read_csv(path, sep=";")
    df.columns = [c.strip() for c in df.columns]
    return df


@st.cache_data(show_spinner=False)
def load_clean_data() -> pd.DataFrame | None:
    for name in CLEAN_DATA_CANDIDATES:
        path = DATA_DIR / name
        if path.exists():
            df = _read_csv(path)
            return normalise_target(df)
    return None


def normalise_target(df: pd.DataFrame) -> pd.DataFrame:
    """Add a numeric `subscribed` column (1 = yes) from the target `y`."""
    df = df.copy()
    target = next((c for c in ["y", "target", "subscribed", "deposit"] if c in df.columns), None)
    if target is not None:
        col = df[target]
        if col.dtype == object:
            df["subscribed"] = col.astype(str).str.strip().str.lower().isin(["yes", "1", "true"]).astype(int)
        else:
            df["subscribed"] = col.astype(int)
    return df


@st.cache_data(show_spinner=False)
def load_output(key: str):
    path = OUTPUTS_DIR / OUTPUT_FILES[key]
    if not path.exists():
        return None
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    df = _read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS.get(key, []) if c not in df.columns]
    if missing:
        st.error(
            f"`{path.name}` is missing required columns: {', '.join(missing)}. "
            "Check SCHEMAS.md and ask the file owner to fix it."
        )
        return None
    return df


def waiting_notice(key: str, owner: str, due: str) -> None:
    from utils.theme import waiting
    waiting(OUTPUT_FILES[key], owner, due)


def no_data_notice() -> None:
    st.warning(
        f"No cleaned dataset found. The dashboard folder is `{ROOT}` and it looked for "
        f"`data/processed/bank_clean.csv` next to it (in `{ROOT.parent}`). Make sure the `dashboard` "
        "folder sits inside the AlgoBank repo, beside the `data` folder."
    )


def output_status() -> pd.DataFrame:
    rows = []
    for key, name in OUTPUT_FILES.items():
        rows.append({"file": name, "available": (OUTPUTS_DIR / name).exists()})
    return pd.DataFrame(rows)


AGE_BINS = [0, 25, 35, 45, 55, 65, 200]
AGE_LABELS = ["<25", "25-34", "35-44", "45-54", "55-64", "65+"]
MONTH_ORDER = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def add_age_group(df: pd.DataFrame) -> pd.DataFrame:
    if "age" in df.columns and "age_group" not in df.columns:
        df = df.copy()
        df["age_group"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS, right=False)
    return df


# ---------------------------------------------------------------------------
# Model outputs, read in the format the modelling notebooks already save.
# Each model has its own folder in outputs/ and a file-name prefix:
#   outputs/logreg/logreg_<name>.csv   (Reuf, notebook 05)
#   outputs/rf/rf_<name>.csv           (Eman, notebook 06, same protocol)
# ---------------------------------------------------------------------------
PRIMARY_MODEL = "CatBoost"
BASELINE_MODEL = "Logistic Regression"
COMPARISON_MODELS: list[str] = []   # the dashboard shows two models only

# Two models. The first one is the primary model and is shown first on every page.
#   outputs/catboost/catboost_<name>.csv  (CatBoost, primary model)
#   outputs/logreg/logreg_<name>.csv      (Logistic Regression, baseline)
MODELS = {
    PRIMARY_MODEL: {"folder": "catboost", "repo_dir": "models/catboost/metrics", "extra_dirs": ["models/catboost"], "prefix": "catboost",
                    "model_file": "models/catboost/catboost_temporal_calibrated.joblib",
                    "role": "Primary model", "owner": "Team", "due": "pending export", "notebook": "11_CatBoost.ipynb"},
    BASELINE_MODEL: {"folder": "logreg", "repo_dir": "models/logistic_regression/metrics", "prefix": "logreg",
                     "model_file": "models/logistic_regression/logreg_temporal_calibrated.joblib",
                     "role": "Baseline", "owner": "Reuf", "due": "Nov 23", "notebook": "05_Logistic_Regression_Baseline.ipynb"},
}
# The dashboard reads the exported CSV reports (and catboost_test_predictions.csv, scored from the saved model).
# The saved .joblib files are only a fallback: CatBoost needs `catboost`, scikit-learn==1.6.1 and src/algobank_utils.py.


def model_dirs(model: str) -> list[Path]:
    """Where a model's files may be: the repo folder the modeller uploads to, then dashboard/outputs/."""
    m = MODELS[model]
    extra = [REPO_ROOT / e for e in m.get("extra_dirs", [])] + [ROOT / e for e in m.get("extra_dirs", [])]
    return [REPO_ROOT / m["repo_dir"], ROOT / m["repo_dir"], *extra, OUTPUTS_DIR / m["folder"]]


def model_path(model: str, name: str) -> Path:
    """First match of <prefix>_<name>.csv; also accepts browser-download copies like '<name> (1).csv'."""
    prefix = MODELS[model]["prefix"]
    for d in model_dirs(model):
        exact = d / f"{prefix}_{name}.csv"
        if exact.exists():
            return exact
        copies = sorted(d.glob(f"{prefix}_{name} (*).csv"))
        if copies:
            return copies[0]
    return OUTPUTS_DIR / MODELS[model]["folder"] / f"{prefix}_{name}.csv"


def available_models() -> list[str]:
    return [m for m in MODELS if model_path(m, "test_predictions").exists()
            or model_path(m, "baseline_metrics").exists() or model_path(m, "final_test_metrics").exists()
            or _model_file(m) is not None]


@st.cache_data(show_spinner=False)
def load_model_file(model: str, name: str) -> pd.DataFrame | None:
    """Read one of a model's saved reports; returns None if it is not there yet."""
    path = model_path(model, name)
    if not path.exists():
        return None
    if name == "calibration_metrics":   # two index columns: stage, candidate
        df = pd.read_csv(path)
        df = df.rename(columns={df.columns[0]: "stage", df.columns[1]: "candidate"})
        return df
    if name == "confusion_matrix_test":
        return pd.read_csv(path, index_col=0)
    if name == "threshold_analysis":
        df = pd.read_csv(path)
        return df.rename(columns={df.columns[0]: "table"})
    return pd.read_csv(path)


def _model_file(model: str) -> Path | None:
    rel = MODELS[model].get("model_file")
    if not rel:
        return None
    for base in (REPO_ROOT, ROOT):
        if (base / rel).exists():
            return base / rel
    return None


@st.cache_resource(show_spinner=False)
def _load_saved_model(path: str):
    """Load the notebook's saved model dict. Returns (artifact, error message)."""
    try:
        import joblib
        return joblib.load(path), None
    except Exception as e:  # usually a scikit-learn version mismatch
        return None, f"{type(e).__name__}: {e}"


def _score_from_model(model: str):
    """Rebuild test predictions and coefficients from the saved model, as described in the modelling log:
    last 20% of rows = test; calibrated = calibrator(logit(clip(raw))); rank = calibrated, raw breaks ties."""
    path = _model_file(model)
    data_path = find_clean_data()
    if path is None or data_path is None:
        return None, None, "model file not found"
    art, err = _load_saved_model(str(path))
    if art is None:
        return None, None, err
    import sys
    import numpy as np
    for src in (ROOT / "src", REPO_ROOT / "src"):   # the pickled pipeline refers to algobank_utils.add_features
        if src.exists() and str(src) not in sys.path:
            sys.path.insert(0, str(src))
    df = pd.read_csv(data_path)
    X, y = df.drop(columns=["y"]), df["y"].to_numpy()
    start = int(len(df) * 0.80)
    Xte, yte = X.iloc[start:], y[start:]
    base = art["base_model"]
    s = base.predict_proba(Xte)[:, 1]
    cal, calib = art.get("calibration"), art.get("calibrator")
    if cal == "Sigmoid" and calib is not None:
        c = np.clip(s, 1e-6, 1 - 1e-6)
        p = calib.predict_proba(np.log(c / (1 - c)).reshape(-1, 1))[:, 1]
    elif cal == "Isotonic" and calib is not None:
        p = calib.predict(s)
    else:
        p = s
    order = np.lexsort((-s, -p))
    rank = np.empty(len(order), dtype=int)
    rank[order] = np.arange(1, len(order) + 1)
    preds = pd.DataFrame({"customer_id": Xte.index, "y_true": yte, "probability": p, "raw_score": s, "rank": rank})
    coefs = None
    clf = base.named_steps.get("clf") if hasattr(base, "named_steps") else None
    if clf is not None and hasattr(clf, "coef_"):
        names = [n.split("__", 1)[1] for n in base.named_steps["prep"].get_feature_names_out()]
        coefs = pd.DataFrame({"feature": names, "coefficient": clf.coef_[0]}).sort_values("coefficient")
    return preds.sort_values("rank").reset_index(drop=True), coefs, None


@st.cache_data(show_spinner=False)
def _model_outputs(model: str):
    """Pick the best available source for predictions and coefficients, and say which one was used."""
    prefix = MODELS[model]["prefix"]
    repo_dirs = [d for d in model_dirs(model) if d != OUTPUTS_DIR / MODELS[model]["folder"]]
    def repo_csv(name):
        for d in repo_dirs:
            if (d / f"{prefix}_{name}.csv").exists():
                return pd.read_csv(d / f"{prefix}_{name}.csv")
        return None
    preds, coefs = repo_csv("test_predictions"), repo_csv("coefficients")
    if preds is not None:
        return preds, coefs, "exported CSV in the repo", None
    local = OUTPUTS_DIR / MODELS[model]["folder"]
    lp, lc = local / f"{prefix}_test_predictions.csv", local / f"{prefix}_coefficients.csv"
    if lp.exists():
        return pd.read_csv(lp), (pd.read_csv(lc) if lc.exists() else None), "dashboard copy (outputs/)", None
    mp, mc, err = _score_from_model(model)
    if mp is not None:
        return mp, (coefs if coefs is not None else mc), "saved model file (.joblib)", None
    return None, None, None, err


@st.cache_data(show_spinner=False)
def budget_policy_table(model: str) -> pd.DataFrame | None:
    """Per call budget: score cut-off (A) vs exact top-k (B), with the columns the Who-to-Call page uses."""
    bt = load_model_file(model, "call_budget_test")
    if bt is not None and "B_recall" in bt.columns:
        return bt
    lr = load_model_file(model, "lift_recall_vs_random")
    if bt is None or lr is None:
        return None
    m = bt.merge(lr, on="call_budget_%", suffixes=("_A", "_B"))
    return pd.DataFrame({"call_budget_%": m["call_budget_%"], "threshold_from_validation": m["threshold_from_validation"],
                         "A_called_%": m["called_%_A"], "A_precision": m["precision_A"], "A_recall": m["recall_A"],
                         "B_called_%": m["called_%_B"], "B_precision": m["precision_B"], "B_recall": m["recall_B"],
                         "B_lift": m["lift"], "B_subscribers_per_100_calls": m["subscribers_per_100_calls"]})


def model_predictions(model: str) -> pd.DataFrame | None:
    """Test-set predictions: customer_id, y_true, probability, raw_score, rank."""
    return _model_outputs(model)[0]


def model_coefficients(model: str) -> pd.DataFrame | None:
    return _model_outputs(model)[1]


def model_source(model: str) -> tuple[str | None, str | None]:
    """(where the predictions came from, model-file error if the .joblib could not be opened)."""
    _, _, src, err = _model_outputs(model)
    return src, err


# ---------------------------------------------------------------------------
# Headline numbers on the time-ordered test set (same call budget for every model).
# ---------------------------------------------------------------------------
CALL_BUDGET = 0.20  # proposed call budget, pending team approval


def roc_auc(y, score) -> float:
    y = pd.Series(y).astype(bool).to_numpy()
    r = pd.Series(score).rank(method="average").to_numpy()
    n1, n0 = y.sum(), (~y).sum()
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def avg_precision(y, score) -> float:
    import numpy as np
    y, score = np.asarray(y).astype(int), np.asarray(score)
    o = np.argsort(-score, kind="mergesort")
    ys, ss = y[o], score[o]
    last = np.r_[np.where(np.diff(ss))[0], len(ss) - 1]
    tp = np.cumsum(ys)[last]
    return float(np.sum(np.diff(np.r_[0, tp / y.sum()]) * (tp / (last + 1))))


def test_size() -> int | None:
    """Test block = last 20% of the cleaned rows (time-ordered protocol of the modelling log)."""
    df = load_clean_data()
    return None if df is None else len(df) - int(len(df) * 0.80)


def model_headline(model: str) -> dict | None:
    """ROC-AUC, PR-AUC, Recall and Lift at the 20% budget, base rate and test size for one model.

    Uses the customer-level test predictions when they exist; otherwise the notebook's own report files.
    """
    p = model_predictions(model)
    if p is not None:
        p = p.sort_values("rank")
        y = p["y_true"].to_numpy()
        k = int(len(p) * CALL_BUDGET)
        found, base = y[:k].sum(), y.mean()
        return {"roc_auc": roc_auc(y, p["probability"]), "pr_auc": avg_precision(y, p["probability"]),
                "recall20": found / y.sum(), "lift20": (found / k) / base, "base": base, "n": len(p),
                "source": "test predictions"}
    ft, bt = load_model_file(model, "final_test_metrics"), load_model_file(model, "final_budget_table_test")
    if ft is None or bt is None:
        return None
    sel = ft[ft["scores"].str.contains("selected")]
    sel = (sel if not sel.empty else ft).iloc[0]
    row = bt[bt["call_budget_%"] == 20]
    if row.empty:
        return None
    row = row.iloc[0]
    return {"roc_auc": float(sel["roc_auc"]), "pr_auc": float(sel["pr_auc"]), "recall20": float(row["recall"]),
            "lift20": float(row["lift"]), "base": float(sel["actual_rate"]), "n": test_size() or 0,
            "source": "notebook report files", "per100": float(row["subscribers_per_100_calls"])}


# ---------------------------------------------------------------------------
# Customer-prioritization workstream (Abdulaziz): reports/customer_prioritization/*.csv
#   age_analysis, job_analysis, feature_importance, evaluation_metrics, customer_ranking
# ---------------------------------------------------------------------------
PRIORITIZATION_DIRS = [REPO_ROOT / "reports" / "customer_prioritization", ROOT / "reports" / "customer_prioritization",
                       OUTPUTS_DIR / "customer_prioritization"]


@st.cache_data(show_spinner=False)
def load_prioritization(name: str):
    for d in PRIORITIZATION_DIRS:
        f = d / f"{name}.csv"
        if f.exists():
            return pd.read_csv(f)
    return None


# Feature-engineering workstream (notebook 08): reports/feature_engineering/ or outputs/feature_engineering/
FE_DIRS = [REPO_ROOT / "reports" / "feature_engineering", ROOT / "reports" / "feature_engineering",
           OUTPUTS_DIR / "feature_engineering"]


@st.cache_data(show_spinner=False)
def load_feature_engineering(name: str):
    """name with extension, e.g. 'group_decisions.csv' or 'selected_features.json'."""
    for d in FE_DIRS:
        f = d / name
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8")) if f.suffix == ".json" else pd.read_csv(f)
    return None


@st.cache_data(show_spinner=False)
def load_selection_summary():
    """Validation numbers used to choose between models (transcribed from the model logs, with the source column)."""
    f = OUTPUTS_DIR / "model_selection_validation.csv"
    return pd.read_csv(f) if f.exists() else None
