# Export cell for the modelling notebooks

Add this as the **last cell** of notebook 05 (Logistic Regression), then Run All. It changes no result;
it saves three extra files next to the existing reports in `models/logistic_regression/metrics/`,
which is where the dashboard reads them. For notebook 06 (Random Forest) use `models/random_forest/metrics`,
the prefix `rf_`, and save feature importances instead of coefficients.

```python
# ---- Dashboard export (does not change any result above) ----
DASH = ROOT / "models" / "logistic_regression" / "metrics"
DASH.mkdir(parents=True, exist_ok=True)

# Test-set predictions of the selected pipeline (customer_id = row number in bank_clean.csv)
pred = pd.DataFrame({"customer_id": X_te.index, "y_true": yt, "probability": p_te, "raw_score": s_te})
o = rank_order(p_te, s_te)
rank = np.empty(len(o), dtype=int); rank[o] = np.arange(1, len(o) + 1)
pred["rank"] = rank
pred.sort_values("rank").to_csv(DASH / "logreg_test_predictions.csv", index=False)

# Coefficients of the selected base model
coefs.rename("coefficient").rename_axis("feature").reset_index().to_csv(DASH / "logreg_coefficients.csv", index=False)

# Random-split reference metrics (default vs balanced)
pd.DataFrame([evaluate("Default LR", lr_def_r.predict_proba(Xr_te)[:, 1], yr_te),
              evaluate("Balanced LR", lr_bal_r.predict_proba(Xr_te)[:, 1], yr_te)]
             ).round(4).to_csv(DASH / "logreg_random_split_metrics.csv", index=False)
print("Dashboard files saved in", DASH)
```

---

# CatBoost (primary model): `catboost_test_predictions.csv`

**Already generated** in `outputs/catboost/` (scored from `catboost_temporal_calibrated.joblib`; it reproduces the notebook's ROC-AUC 0.6887 and top-20% recall 30.64% exactly).
Run it again only if the model is retrained. Use scikit-learn 1.6.1 and put `src/algobank_utils.py` on the path.

```python
import sys, joblib, numpy as np, pandas as pd
sys.path.insert(0, "src")
import algobank_utils as U
art = joblib.load("models/catboost/catboost_temporal_calibrated.joblib")
df = pd.read_csv("data/processed/bank_clean.csv")
Xte, yte = df.drop(columns=["y"]).iloc[int(len(df) * .8):], df["y"].iloc[int(len(df) * .8):].to_numpy()
s = art["base_model"].predict_proba(Xte)[:, 1]
p = U.apply_calibrator(art["calibration"], art["calibrator"], s)
o = U.rank_order(p, s); rank = np.empty(len(o), int); rank[o] = np.arange(1, len(o) + 1)
pd.DataFrame({"customer_id": Xte.index, "y_true": yte, "probability": p, "raw_score": s, "rank": rank}) \
  .sort_values("rank").to_csv("outputs/catboost/catboost_test_predictions.csv", index=False)
```
