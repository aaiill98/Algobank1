"""
algobank_utils.py  (algobank_utils v1.0)

Shared helpers for the AlgoBank notebooks 08-19 (feature engineering, extra models, comparison).
Every notebook writes this file to <project>/src/ if it is missing, so the notebooks stay independent.
The dashboard can import it too:  sys.path.insert(0, "<project>/src"); import algobank_utils

Why a module and not notebook cells?  The saved pipelines contain the feature-engineering function.
joblib stores it by reference, so it must live in an importable module, otherwise the saved model
cannot be loaded outside the notebook that created it.

Everything here is stateless (no statistics are learned from data), so it cannot leak information
from validation/test into training. Anything that learns from data lives inside the sklearn Pipeline
and is fitted on the training rows only.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.compose import ColumnTransformer
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import ParameterGrid
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

RANDOM_STATE = 42
UTILS_VERSION = "algobank_utils v1.0"

# ----------------------------------------------------------------------------------------------
# 1. Feature engineering
# ----------------------------------------------------------------------------------------------
BASE_NUM = ["age", "balance", "day", "campaign", "pdays", "previous"]
BASE_BIN = ["previously_contacted"]
BASE_CAT = ["job", "marital", "education", "default", "housing", "loan",
            "contact", "month", "poutcome"]

# new columns created by each group (the Pipeline needs to know their type)
FEATURE_GROUPS = {
    "age":          {"num": [],                    "bin": ["is_senior", "is_young"],
                     "cat": ["age_band"]},
    "balance":      {"num": ["log_balance"],       "bin": ["neg_balance"],            "cat": []},
    "campaign":     {"num": ["log_campaign"],      "bin": ["many_calls"],            "cat": []},
    "loans":        {"num": ["n_loans"],           "bin": ["no_loans"],              "cat": []},
    "previous":     {"num": ["prev_per_campaign"], "bin": ["prev_success", "prev_failed", "recent_contact"],
                     "cat": []},
    "job_edu":      {"num": ["edu_level"],         "bin": [],                        "cat": ["job_group"]},
    "interactions": {"num": [],                    "bin": ["success_x_cellular", "free_cash"], "cat": []},
    # risky groups: they depend on the calendar, and the calendar is exactly what drifts in this file
    "season":       {"num": [],                    "bin": [],                        "cat": ["season"]},
    "day_period":   {"num": [],                    "bin": [],                        "cat": ["day_period"]},
}
SAFE_GROUPS = ["age", "balance", "campaign", "loans", "previous", "job_edu", "interactions"]
RISKY_GROUPS = ["season", "day_period"]

_JOB_GROUP = {
    "management": "white_collar", "admin.": "white_collar", "technician": "white_collar",
    "blue-collar": "blue_collar", "services": "blue_collar", "housemaid": "blue_collar",
    "entrepreneur": "self_employed", "self-employed": "self_employed",
    "retired": "not_working", "student": "not_working", "unemployed": "not_working",
}
_EDU_LEVEL = {"primary": 1, "secondary": 2, "tertiary": 3}
_SEASON = {"dec": "winter", "jan": "winter", "feb": "winter",
           "mar": "spring", "apr": "spring", "may": "spring",
           "jun": "summer", "jul": "summer", "aug": "summer",
           "sep": "autumn", "oct": "autumn", "nov": "autumn"}


def _yes(s):
    return s.astype(str).str.strip().str.lower().isin(["yes", "1", "true", "y"])


def add_features(d, groups=SAFE_GROUPS):
    """Return a copy of the raw frame with the engineered columns of `groups` added."""
    d = d.copy()
    groups = set(groups or [])
    d["previously_contacted"] = d["previously_contacted"].astype(int)

    n_loans = _yes(d["housing"]).astype(int) + _yes(d["loan"]).astype(int)
    pout = d["poutcome"].astype(str).str.strip().str.lower()

    if "age" in groups:
        d["is_senior"] = (d["age"] >= 60).astype(int)
        d["is_young"] = (d["age"] <= 25).astype(int)
        d["age_band"] = pd.cut(d["age"], [-np.inf, 24, 34, 44, 59, np.inf],
                               labels=["<25", "25-34", "35-44", "45-59", "60+"]).astype(str)
    if "balance" in groups:
        d["log_balance"] = np.sign(d["balance"]) * np.log1p(d["balance"].abs())
        d["neg_balance"] = (d["balance"] < 0).astype(int)
    if "campaign" in groups:
        d["log_campaign"] = np.log1p(d["campaign"].clip(lower=0))
        d["many_calls"] = (d["campaign"] > 5).astype(int)
    if "loans" in groups:
        d["n_loans"] = n_loans
        d["no_loans"] = (n_loans == 0).astype(int)
    if "previous" in groups:
        d["prev_success"] = (pout == "success").astype(int)
        d["prev_failed"] = (pout == "failure").astype(int)
        d["prev_per_campaign"] = d["previous"] / d["campaign"].clip(lower=1)
        d["recent_contact"] = ((d["pdays"] > 0) & (d["pdays"] <= 90)).astype(int)
    if "job_edu" in groups:
        d["job_group"] = d["job"].astype(str).str.strip().str.lower().map(_JOB_GROUP).fillna("other")
        d["edu_level"] = d["education"].astype(str).str.strip().str.lower().map(_EDU_LEVEL).fillna(0)
    if "interactions" in groups:
        d["success_x_cellular"] = ((pout == "success") &
                                   (d["contact"].astype(str).str.lower() == "cellular")).astype(int)
        d["free_cash"] = ((d["balance"] > 1000) & (n_loans == 0)).astype(int)
    if "season" in groups:
        d["season"] = d["month"].astype(str).str.strip().str.lower().str[:3].map(_SEASON).fillna("unknown")
    if "day_period" in groups:
        d["day_period"] = pd.cut(d["day"], [-np.inf, 10, 20, np.inf],
                                 labels=["start", "mid", "end"]).astype(str)
    return d


def feature_lists(groups=SAFE_GROUPS, drop=()):
    """(numeric, binary, categorical) column names after feature engineering."""
    drop = set(drop or [])
    num = [c for c in BASE_NUM if c not in drop]
    bin_ = [c for c in BASE_BIN if c not in drop]
    cat = [c for c in BASE_CAT if c not in drop]
    for g in (groups or []):
        spec = FEATURE_GROUPS[g]
        num += [c for c in spec["num"] if c not in drop]
        bin_ += [c for c in spec["bin"] if c not in drop]
        cat += [c for c in spec["cat"] if c not in drop]
    return num, bin_, cat


def select_columns(d, cols):
    return d[list(cols)]


def load_feature_choice(reports_dir):
    """Groups chosen by notebook 08 (reports/feature_engineering/selected_features.json).
    If notebook 08 has not been run yet, the default is every SAFE group."""
    path = Path(reports_dir) / "feature_engineering" / "selected_features.json"
    if path.exists():
        d = json.loads(path.read_text())
        return list(d["groups"]), tuple(d.get("drop", [])), "notebook 08 (selected_features.json)"
    return list(SAFE_GROUPS), (), "default (notebook 08 not run yet: all SAFE groups)"


def make_preprocessor(kind, num, bin_, cat):
    """kind='scaled': numeric standardised (linear / distance / neural models).
       kind='tree'  : numeric untouched (tree models).  Categories are one-hot in both cases;
       a category never seen in training becomes all zeros (handle_unknown='ignore')."""
    num_t = StandardScaler() if kind == "scaled" else "passthrough"
    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    return ColumnTransformer([("num", num_t, num), ("cat", enc, cat), ("bin", "passthrough", bin_)])


def build_pipeline(clf, kind, groups=SAFE_GROUPS, drop=()):
    """fe -> prep -> clf.   kind='native' skips one-hot (CatBoost reads the categories itself)."""
    num, bin_, cat = feature_lists(groups, drop)
    fe = FunctionTransformer(add_features, kw_args={"groups": tuple(groups or [])})
    if kind == "native":
        sel = FunctionTransformer(select_columns, kw_args={"cols": tuple(num + bin_ + cat)})
        return Pipeline([("fe", fe), ("select", sel), ("clf", clf)])
    return Pipeline([("fe", fe), ("prep", make_preprocessor(kind, num, bin_, cat)), ("clf", clf)])


class DecisionAsProba(ClassifierMixin, BaseEstimator):
    """Wrap a classifier that only has decision_function (e.g. SVC) so it exposes predict_proba.
    The 'probability' is just a monotone sigmoid of the margin (ranking is unchanged);
    real probabilities come later from the calibration step."""

    def __init__(self, estimator=None):
        self.estimator = estimator

    def fit(self, X, y, **kw):
        self.estimator_ = clone(self.estimator).fit(X, y, **kw)
        self.classes_ = self.estimator_.classes_
        return self

    def decision_function(self, X):
        return self.estimator_.decision_function(X)

    def predict_proba(self, X):
        z = np.clip(self.decision_function(X), -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        return np.column_stack([1.0 - p, p])

    def predict(self, X):
        return self.classes_[(self.decision_function(X) > 0).astype(int)]


def sample_candidates(grid, n_iter, seed=RANDOM_STATE):
    """All grid combinations, or a reproducible random subset of n_iter of them."""
    cands = list(ParameterGrid(grid))
    if len(cands) > n_iter:
        idx = np.random.RandomState(seed).choice(len(cands), n_iter, replace=False)
        cands = [cands[i] for i in sorted(idx)]
    return cands


# ----------------------------------------------------------------------------------------------
# 2. Metrics (same definitions as notebook 05)
# ----------------------------------------------------------------------------------------------
def logit(p):
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)).reshape(-1, 1)


def rank_order(p, s=None):
    """Customers from most to least likely; the calibrated probability first, raw score breaks ties."""
    s = p if s is None else s
    return np.lexsort((-np.asarray(s), -np.asarray(p)))


def top_capture(y_true, p, s=None, pct=0.10):
    y_true = np.asarray(y_true)
    order = rank_order(p, s)
    k = int(len(order) * pct)
    return y_true[order[:k]].sum() / y_true.sum()


def budget_metrics(y_true, p, s=None, budget=0.20):
    """Call exactly the top `budget` share of customers by rank (Policy B)."""
    y_true = np.asarray(y_true)
    order = rank_order(p, s)
    k = max(int(len(order) * budget), 1)
    tp = y_true[order[:k]].sum()
    precision = tp / k
    recall = tp / y_true.sum()
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"precision": precision, "recall": recall, "f1": f1,
            "lift": precision / y_true.mean(), "subscribers_per_100_calls": 100 * precision}


def full_metrics(y_true, p, s=None, budget=0.20):
    """One row with every metric the project reports. Accuracy is not reported (11.7% positives)."""
    y_true = np.asarray(y_true)
    b = budget_metrics(y_true, p, s, budget)
    return {
        "roc_auc": roc_auc_score(y_true, p),
        "pr_auc": average_precision_score(y_true, p),
        "precision@budget": b["precision"], "recall@budget": b["recall"], "f1@budget": b["f1"],
        "lift@budget": b["lift"],
        "top10%_capture": top_capture(y_true, p, s, 0.10),
        "top20%_capture": top_capture(y_true, p, s, 0.20),
        "brier": brier_score_loss(y_true, np.clip(p, 0, 1)),
        "mean_pred": float(np.mean(p)), "actual_rate": float(y_true.mean()),
    }


def budget_table(y_true, p, s=None, budgets=(0.05, 0.10, 0.20, 0.30, 0.50)):
    y_true = np.asarray(y_true)
    rows = []
    for b in budgets:
        m = budget_metrics(y_true, p, s, b)
        rows.append({"call_budget_%": int(round(b * 100)), **m})
    return pd.DataFrame(rows).set_index("call_budget_%")


def threshold_table(y_true, p, thresholds):
    y_true = np.asarray(y_true)
    rows = []
    for t in thresholds:
        mask = np.asarray(p) >= t
        k = int(mask.sum())
        prec = y_true[mask].mean() if k else 0.0
        rec = y_true[mask].sum() / y_true.sum()
        rows.append({"threshold": t, "flagged_%": 100 * k / len(y_true), "precision": prec, "recall": rec,
                     "f1": (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0})
    return pd.DataFrame(rows).set_index("threshold")


# ----------------------------------------------------------------------------------------------
# 3. Calibration (fitted on the calibration segment only)
# ----------------------------------------------------------------------------------------------
def fit_calibrators(s_cal, y_cal):
    s_cal = np.asarray(s_cal)
    return {"Raw": None,
            "Sigmoid": LogisticRegression(C=1e6, max_iter=1000).fit(logit(s_cal), np.asarray(y_cal)),
            "Isotonic": IsotonicRegression(out_of_bounds="clip").fit(s_cal, np.asarray(y_cal))}


def apply_calibrator(calibration, calibrator, s):
    s = np.asarray(s)
    if calibration == "Raw" or calibrator is None:
        return s
    if calibration == "Sigmoid":
        return calibrator.predict_proba(logit(s))[:, 1]
    return calibrator.predict(s)
