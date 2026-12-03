# AlgoBank – Output files the dashboard reads

## Model outputs (as the notebooks already save them)

Each model's files stay where the modeller uploads them in the repo (the dashboard also accepts a copy in `dashboard/outputs/<folder>/`). File names are the notebook's own:

| Folder | Owner | Files |
|---|---|---|
| `models/logistic_regression/metrics/` | Reuf (notebook 05) ✅ | `logreg_baseline_metrics.csv`, `logreg_forward_chaining.csv`, `logreg_calibration_metrics.csv`, `logreg_call_budget_test.csv`, `logreg_lift_recall_vs_random.csv`, `logreg_confusion_matrix_test.csv`, `logreg_threshold_analysis.csv`, `logreg_unseen_categories.csv`, plus the 3 export files below |
| `models/mlp/` (or `dashboard/outputs/mlp/`) | MLP, **primary model** ✅ | `mlp_final_test_metrics.csv`, `mlp_final_budget_table_test.csv`, `mlp_random_split_reference.csv`, `mlp_forward_chaining_stability.csv`, `mlp_tuning_forward_chaining.csv`, `mlp_validation_comparison_raw.csv`, `mlp_validation_calibration.csv`, `mlp_validation_budget_table.csv`, `mlp_permutation_importance.csv`, `mlp_test_predictions.csv` (generated from the saved model, see `utils/mlp_features.py`) |
| `models/random_forest/metrics/` | Eman (notebook 06) | same files with the `rf_` prefix |

Export files (one extra cell at the end of the notebook, see `EXPORT_CELL.md`):

| File | Columns |
|---|---|
| `<prefix>_test_predictions.csv` | `customer_id` (row in bank_clean.csv), `y_true`, `probability` (selected, calibrated), `raw_score`, `rank` |
| `<prefix>_coefficients.csv` (LR) or `<prefix>_feature_importance.csv` (RF) | `feature`, `coefficient` / `importance` |
| `<prefix>_random_split_metrics.csv` | `model`, `precision`, `recall`, `f1`, `roc_auc`, `pr_auc`, `top10%_capture` |

---

# Other agreed files (PROPOSED, needs team approval)

All files go in `dashboard/outputs/`. CSV, comma-separated, UTF-8, header row.
Column names are lowercase. Probabilities are 0–1 (not %). Every number must come from actual
model evaluation (no example values).

`customer_id` = the **row index of the cleaned dataset** (0-based), so the dashboard can join
customer details. Please keep the cleaned file's row order fixed.

| File | Owner | Due | Required columns | Optional |
|---|---|---|---|---|
| `data/processed/bank_clean.csv` | Aseel Alamri | Nov 18 ✅ | delivered (`y` = 0/1, `duration` removed) | — |
| `model_metrics.csv` | Reuf + Eman | Nov 23 | `model`, `split`, `precision`, `recall`, `pr_auc` | `f1`, `roc_auc`, `threshold` |
| `calibration.csv` | Reuf + Eman | Nov 23 | `model`, `split`, `mean_predicted`, `fraction_positive` | `count` |
| `model_selection.json` | Eman | Nov 23 | `{"selected_model": "...", "reason": "..."}` | — |
| `ranked_customers.csv` | Abdulaziz | Nov 27 | `customer_id`, `probability`, `rank` | `y_true` (0/1, test set only) |
| `lift_recall_at_k.csv` | Abdulaziz | Nov 27 | `k_pct`, `model_lift`, `model_recall` | `random_recall` (= k_pct/100), `n_called`, `n_found` |
| `feature_importance.csv` | Abdulaziz | Nov 27 | `feature`, `importance`, `method` (`shap` / `impurity` / `coef`) | — |
| `group_ranking.csv` | Abdulaziz + Aseel Alamri | Nov 27 | `group_type` (`age_group` / `job`), `group`, `n_customers`, `lift_at_k`, `recall_at_k` | `k_pct`, `n_positives` |
| `assistant/assistant.py` (repo root) | Batool | Nov 30 | function `answer(question: str, context: dict, history: list[dict]) -> str` | — |

## Value conventions
- `model`: `Logistic Regression`, `Random Forest`
- `split`: `random`, `time`
- `k_pct`: integer percent of customers called (5, 10, 15, … 50)
- Age groups: `<25`, `25-34`, `35-44`, `45-54`, `55-64`, `65+`
- If `ranked_customers.csv` includes `y_true`, the dashboard computes Lift/Recall live for any
  call budget from the slider. Please include it for the evaluation (test) set.

## Assistant privacy rule
The dashboard passes the assistant an aggregated `context` dict only (rates by group, model
metrics, lift table, feature importance). No customer-level rows are sent to the LLM.
