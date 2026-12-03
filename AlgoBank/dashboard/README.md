# AlgoBank Dashboard (Streamlit)

Owner: Aseel Alghamdi – Dashboard Development

## Run
```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Folders
- Reads the cleaned data from the repo's `data/processed/bank_clean.csv` (not copied).
- `outputs/` – team result files, named exactly as in `SCHEMAS.md`. Each page fills in
  automatically when its file appears; until then it shows a "waiting" notice (no fake numbers).
- `../assistant/` (repo root) – Batool's assistant module (`assistant.py` with an `answer()` function).
- `app.py` – entry point and navigation; `views/` – one file per page.
- `utils/loader.py` – all file names and column checks in one place.

## Pages
1. Campaign Insights – KPIs and response rates by month, age, job, previous outcome (works from the cleaned data now).
2. Model Results – **CatBoost (primary model)** vs Logistic Regression (baseline): metrics on random and time-ordered splits, call-budget table, forward-chaining folds, calibration.
3. Customer Ranking – CatBoost ranks customers from most to least likely to subscribe: call-budget slider, Lift@K / Recall@K, gains curve, downloadable call list.
4. Explainability & Fairness – CatBoost permutation importance, performance by age and job group.
5. AI Assistant – chat UI that sends only aggregated results to the assistant.

## Models
- **CatBoost – primary model.** Predicts each customer's probability of subscribing and ranks customers from most to least likely,
  so the campaign knows who to call first. Files: `outputs/catboost/catboost_*.csv` (including `catboost_test_predictions.csv`, scored from the saved model).
  The saved model is `catboost_temporal_calibrated.joblib` (needs `catboost`, `scikit-learn==1.6.1` and `src/algobank_utils.py`; the dashboard does not need them because it reads the CSV files).
- **Logistic Regression – baseline.** Files in `outputs/logreg/`; saved model in `models/logistic_regression/`.
- `outputs/model_comparison_test.csv` summarises both models on the same test set (also read by the AI assistant).
