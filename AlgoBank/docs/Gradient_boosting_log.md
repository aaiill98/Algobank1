# AlgoBank – Gradient Boosting Technical Log

**Notebook:** `07_Gradient_Boosting.ipynb`

## 1. Overview

The purpose of this component is to add a second advanced model, `HistGradientBoostingClassifier`, to check whether the Random Forest result (notebook 06) is specific to that model or common to tree models under the time shift in this data. The model is tuned, calibrated and compared with the Logistic Regression baseline (notebook 05) and the tuned Random Forest (notebook 06).

This model is an addition to the action plan, which names only Logistic Regression and Random Forest. It follows the same protocol as the other notebooks so that the comparison is fair.

## 2. Dataset, Features and Pipeline

The notebook reads `data/processed/bank_clean.csv` (45,211 records, 16 input features and the target `y`; `duration` already excluded). The feature groups are the same as in notebook 05: six numerical, one binary (`previously_contacted`) and nine categorical features.

The pipeline is identical to the Random Forest pipeline, with two additions needed by the model:

- No `StandardScaler` (trees do not need scaling); `OneHotEncoder(handle_unknown="ignore")` without `drop="first"`, so unseen categories are encoded as all zeros.
- Dense output (`sparse_threshold=0`), because `HistGradientBoostingClassifier` requires a dense matrix.
- `early_stopping=False`. The built-in early stopping uses a random part of the training data for checking, which would mix later records into the check and break the time order.

All features were kept, including `month` and `day`, so that all models use the same information. Outliers are kept as decided in `cleaning_log.md`.

## 3. Evaluation Protocol

The protocol is the same as in notebooks 05 and 06 (verified by assertions in the notebook): a chronological 60/10/10/20 split into training (27,126 rows), calibration (4,521), validation (4,521) and test (9,043). Subscription rates are 5.0%, 10.5%, 13.1% and 31.6%.

**Selection rule (written at the top of the notebook before any result was seen):** among Logistic Regression, Random Forest and Gradient Boosting, the model with the highest validation ROC-AUC is selected, because the business use is ranking customers under a call budget.

Both earlier models were reproduced inside the notebook before any comparison: the baseline (validation ROC-AUC 0.6548, PR-AUC 0.2290, Brier 0.1134; test ROC-AUC 0.6474, Brier 0.2569 / 0.2366) and the Random Forest, loaded from notebook 06's saved file (validation ROC-AUC 0.5933, PR-AUC 0.1773, Brier 0.1143; test ROC-AUC 0.6324, Brier 0.2586 / 0.2766).

## 4. Unseen Categories

As in notebooks 05 and 06, months absent from the training segment account for 87% of calibration rows, 56% of validation rows and 20% of test rows. Boosted trees cannot learn a seasonal effect for months they never saw, so this is documented as a limitation.

## 5. Default Gradient Boosting

| Model (validation) | ROC-AUC | PR-AUC | Top-10% Capture | Top-20% Capture | Lift at 20% |
| --- | --: | --: | --: | --: | --: |
| Logistic Regression (balanced, raw) | 0.6548 | 0.2290 | 0.2024 | 0.3592 | 1.80x |
| Random Forest (tuned, raw) | 0.5933 | 0.1773 | 0.1585 | 0.2681 | 1.34x |
| Gradient Boosting (default, raw) | 0.5955 | 0.1647 | 0.1400 | 0.2749 | 1.37x |

The untuned Gradient Boosting is already much better than the untuned Random Forest (0.5241) and about equal to the tuned forest, but below the baseline. A possible reason is that a default boosting model already limits the size of each tree, while a default forest grows trees until they memorize the training period; this was not tested.

## 6. Hyperparameter Tuning

Tuning used forward-chaining as required by the action plan: `TimeSeriesSplit` with three expanding folds inside the training segment only. The validation and test segments were not used. The configuration with the highest mean forward-chaining ROC-AUC was selected.

Grid (32 candidates): `learning_rate` in {0.03, 0.1}, `max_iter` in {100, 300}, `max_depth` in {3, 6}, `min_samples_leaf` in {100, 400}, `l2_regularization` in {0, 10}.

| Parameter | Selected value |
| --- | --- |
| `learning_rate` | 0.03 |
| `max_iter` | 300 |
| `max_depth` | 3 |
| `min_samples_leaf` | 100 |
| `l2_regularization` | 10 |

Mean forward-chaining ROC-AUC was 0.5501 (standard deviation 0.0261). The ten best candidates lay between 0.539 and 0.550, a spread smaller than the fold-to-fold standard deviation (about 0.025–0.031), so they are practically tied. The eight best all use shallow trees (`max_depth=3`), so simpler models generalize better across periods, the same lesson as for the Random Forest.

The selected values of `max_depth`, `learning_rate` and `l2_regularization` are at the edge of the grid. A second round was not run because the best candidates are within noise; this is documented as a limitation.

### 6.1 Validation Comparison

| Model | ROC-AUC | PR-AUC | Top-10% Capture | Top-20% Capture | Lift at 20% |
| --- | --: | --: | --: | --: | --: |
| Logistic Regression (balanced, raw) | 0.6548 | 0.2290 | 0.2024 | 0.3592 | 1.80x |
| Random Forest (tuned, raw) | 0.5933 | 0.1773 | 0.1585 | 0.2681 | 1.34x |
| Gradient Boosting (default, raw) | 0.5955 | 0.1647 | 0.1400 | 0.2749 | 1.37x |
| Gradient Boosting (tuned, raw) | 0.6344 | 0.1941 | 0.1788 | 0.3272 | 1.64x |

Tuning raises Gradient Boosting from 0.5955 to 0.6344 ROC-AUC. It becomes the best tree model on validation and closes about two thirds of the ROC-AUC gap between the Random Forest and Logistic Regression, but it stays below the baseline on every ranking metric.

## 7. Forward-Chaining Stability (Same Folds as Notebook 05)

All three models were evaluated on the three expanding folds of notebook 05 (first 80% of the data).

| Fold | LogReg ROC-AUC | RF ROC-AUC | GB ROC-AUC |
| --- | --: | --: | --: |
| Fold 1 | 0.5692 | 0.5838 | 0.5157 |
| Fold 2 | 0.5064 | 0.5142 | 0.5190 |
| Fold 3 | 0.6101 | 0.5833 | 0.6046 |
| **Mean** | **0.5619** | **0.5604** | **0.5464** |
| **Standard Deviation** | 0.0523 | 0.0400 | 0.0504 |

Mean PR-AUC is 0.0971 / 0.0990 / 0.0971 and mean Top-20% capture is 0.2535 / 0.2777 / 0.2592. The differences between the models (about 0.015 ROC-AUC) are much smaller than the fold-to-fold standard deviation (about 0.05), so the three models are practically tied on stability. Gradient Boosting is weakest in fold 1, which uses the least training data. The tree models' settings were tuned on the first 60% of the data, which overlaps with the early folds, so this comparison slightly favours them. Nothing is selected from this section.

## 8. Probability Calibration

Sigmoid (Platt scaling) and Isotonic calibration were fitted on the calibration segment and compared on validation with the Brier score.

| Model | Calibration | Validation Brier Score | Validation ROC-AUC | Mean Predicted | Actual Rate |
| --- | --- | --: | --: | --: | --: |
| Gradient Boosting | Raw | 0.1179 | 0.6344 | 0.0534 | 0.1312 |
| Gradient Boosting | Sigmoid | 0.1136 | 0.6344 | 0.0847 | 0.1312 |
| Gradient Boosting | Isotonic | 0.1149 | 0.6353 | 0.0744 | 0.1312 |
| Constant Baseline | — | 0.1205 | 0.5000 | 0.0504 | 0.1312 |

Gradient Boosting with Sigmoid calibration was selected (lowest validation Brier, 0.1136). Raw and Sigmoid have identical ROC-AUC because a sigmoid only rescales scores and does not change the order of customers. All candidates still predicted too low. The Isotonic curve has a visible dip, which may reflect noise from fitting a step function on a small calibration segment; this was not tested. The calibrated Brier scores of the three models are practically tied (0.1134, 0.1136, 0.1143), and all are only slightly better than the constant baseline.

## 9. Feature Importance

Permutation importance on the validation set (drop in ROC-AUC when one original column is shuffled; 5 repeats):

| Feature | Drop in ROC-AUC |
| --- | --: |
| month | 0.0563 |
| poutcome | 0.0276 |
| balance | 0.0137 |
| day | 0.0083 |
| age | 0.0078 |
| marital | 0.0055 |
| loan | 0.0033 |
| campaign | 0.0022 |
| education, previous | ≤ 0.0006 |
| previously\_contacted | 0.0000 |
| housing, default | −0.0001 |
| pdays | −0.0014 |
| job | −0.0025 |
| contact | −0.0049 |

- `month` is the most important column, as for the Random Forest; part of this may come from the model separating familiar from unseen months rather than from a real seasonal effect (not tested).
- `poutcome` is the second most important column here and had zero importance for the Random Forest. A possible explanation is that the Random Forest needed at least 400 rows per leaf and could not learn from previously contacted customers (2.8% of the training segment), while Gradient Boosting (leaves of at least 100 rows) can. This is consistent with the hypothesis in notebook 06 but is not proof, since the models differ in other ways too.
- `previously_contacted` and `previous` overlap with `poutcome`, and correlated columns can share importance.
- Columns with negative values (`contact`, `job`, `pdays`) were slightly hurt by being used: shuffling them does not lower ROC-AUC, so the model may have learned patterns that do not hold later. `day` is positive here and was negative for the Random Forest, so importance values depend on the model.

This is a first look. The full explanation of predictions belongs to the customer prioritization and explainability component.

## 10. Model Selection

| Metric (validation) | Logistic Regression | Random Forest | Gradient Boosting |
| --- | --: | --: | --: |
| ROC-AUC | 0.6548 | 0.5933 | 0.6344 |
| PR-AUC | 0.2290 | 0.1773 | 0.1941 |
| Top-10% Capture | 0.2024 | 0.1585 | 0.1788 |
| Top-20% Capture | 0.3592 | 0.2681 | 0.3272 |
| Lift at 20% | 1.80x | 1.34x | 1.64x |
| Brier Score | 0.1134 | 0.1143 | 0.1136 |
| Forward-Chaining Mean ROC-AUC | 0.5619 | 0.5604 | 0.5464 |

**Logistic Regression is selected** by the rule fixed in advance (highest validation ROC-AUC). The selection was made on validation, and it is not changed after the test evaluation (section 13).

## 11. Call Budget and Operating Policies

`CALL_BUDGET = 0.20` is the same assumption as in notebooks 05 and 06 and must be confirmed with the bank. On validation, the threshold for a 20% budget is 0.1150 (precision 0.214, recall 0.327, Lift about 1.63x). Lift is highest at small budgets (1.81x at 5%, 1.79x at 10%). After Sigmoid calibration there are 4,153 distinct probability values among 4,521 customers, so about 8% of customers share a value with another customer; ties are broken by the raw score and then by row order, which affects few customers at the 20% cut.

Two operating policies are reported, with the same definitions as in the other notebooks:

- **Policy A, fixed threshold:** call everyone whose calibrated probability is at least the threshold chosen on validation. The number of calls can exceed the budget.
- **Policy B, Top-B% ranking:** call exactly the top B% of customers by predicted probability. It never exceeds the budget and is the primary policy for comparing models.

## 12. Final Test Results

The test set was used once. The Logistic Regression and Random Forest rows reproduce notebooks 05 and 06.

| Metric | Logistic Regression | Random Forest | Gradient Boosting |
| --- | --: | --: | --: |
| ROC-AUC | 0.6474 | 0.6324 | 0.6766 |
| PR-AUC | 0.4219 | 0.4195 | 0.4547 |
| Test Base Rate | 0.3158 | 0.3158 | 0.3158 |
| Top-10% Capture | 0.1418 | 0.1541 | 0.1583 |
| Top-20% Capture | 0.2945 | 0.2896 | 0.3123 |
| Brier Score (Sigmoid) | 0.2569 | 0.2586 | 0.2580 |
| Brier Score (Raw) | 0.2366 | 0.2766 | 0.2759 |
| Mean Predicted Probability (Sigmoid) | 0.1033 | 0.0965 | 0.0926 |

### 12.1 Policy B (Top-B% Ranking), Test Set

Gradient Boosting:

| Call Budget | Precision | Recall | Lift | Random Recall |
| --: | --: | --: | --: | --: |
| 5% | 0.5398 | 0.0854 | 1.71x | 0.05 |
| 10% | 0.5000 | 0.1583 | 1.58x | 0.10 |
| 20% | 0.4934 | 0.3123 | 1.56x | 0.20 |
| 30% | 0.4701 | 0.4464 | 1.49x | 0.30 |
| 50% | 0.4276 | 0.6768 | 1.35x | 0.50 |

Recall of the three models at the same budgets:

| Call Budget | Logistic Regression | Random Forest | Gradient Boosting |
| --: | --: | --: | --: |
| 5% | 0.0644 | 0.0756 | 0.0854 |
| 10% | 0.1418 | 0.1541 | 0.1583 |
| 20% | 0.2945 | 0.2896 | 0.3123 |
| 30% | 0.4419 | 0.3985 | 0.4464 |
| 50% | 0.6642 | 0.6355 | 0.6768 |

Gradient Boosting has the highest recall at every budget, but the gap to Logistic Regression is small at 30% and 50% and clearest at 5%. At the 20% budget it finds 892 of the 2,856 subscribers, against 841 (Logistic Regression) and 827 (Random Forest).

### 12.2 Confusion Matrix (Gradient Boosting, Top-20% Ranking)

|  | Predicted No | Predicted Yes |
| --- | --: | --: |
| Actual No | 5,271 | 916 |
| Actual Yes | 1,964 | 892 |

### 12.3 Policy A (Fixed Threshold, Gradient Boosting)

The validation threshold 0.1150 selected **23.3%** of test customers (Precision 0.4874, Recall 0.3596), exceeding the 20% budget (Random Forest: 27.2%, Logistic Regression: 26.3%). This is why Top-B% ranking is the primary policy.

### 12.4 Random vs. Temporal Evaluation

| Setting | ROC-AUC | PR-AUC | Top-10% Capture |
| --- | --: | --: | --: |
| Logistic Regression, random split | 0.7720 | 0.4095 | 0.4149 |
| Logistic Regression, temporal test | 0.6474 | 0.4219 | 0.1418 |
| Random Forest, random split | 0.7732 | 0.4016 | 0.3989 |
| Random Forest, temporal test | 0.6324 | 0.4195 | 0.1541 |
| Gradient Boosting, random split | 0.7975 | 0.4430 | 0.4367 |
| Gradient Boosting, temporal test | 0.6766 | 0.4547 | 0.1583 |

All three models lose about 0.12–0.14 ROC-AUC on the temporal test. The random split mixes all periods into training and overstates future performance. Precision, Recall and PR-AUC should not be compared across the two test sets because the yes-rates differ (11.7% vs 31.6%).

### 12.5 Calibration on the Final Test

All models predict far too low in the later period (Gradient Boosting mean 0.093 vs actual rate 0.316), but the observed rate rises with the predicted probability, so the ranking carries real signal. Sigmoid calibration improved the Gradient Boosting Brier score (0.2759 to 0.2580), and the three calibrated models are practically tied (0.2569, 0.2586, 0.2580); all are only slightly better than the constant baseline (0.2865). The raw Logistic Regression Brier score (0.2366) is inflated by class weighting and should not be read as better probabilities. Absolute probabilities should not be trusted across periods.

## 13. Validation Selection vs. Test Results

On validation, Logistic Regression was ahead (ROC-AUC 0.6548 vs 0.6344), and it was selected by the rule fixed before any result. On the final test the order reversed: Gradient Boosting has the highest ROC-AUC (0.6766 vs 0.6474), PR-AUC and Top-20% capture (0.312 vs 0.295).

The selection is **not changed after seeing the test**: choosing a model on the test set would mean the test no longer checks the selection independently. The test result is reported as it is. A possible reason for the reversal is that the validation segment is small and 56% of its rows come from months absent from training, while the test period contains more of the later behaviour; this was not tested. The difference at the 20% budget is 51 subscribers out of 2,856, measured on one test period with no significance test, so it is moderate evidence, not proof.

Any decision to use Gradient Boosting as the project's model would be a team decision taken after seeing the test results, and should be reported as such.

## 14. Limitations

1. The dataset does not contain an explicit date column. Chronological row order is assumed from the dataset documentation.
2. The subscription rate changes substantially across segments (5.0% to 31.6%), which affects both ranking and calibration.
3. Six months are absent from the training segment; `month` is retained for consistency with the other models.
4. The 20% call budget is an assumption requiring confirmation from the bank.
5. There is one test period only and no significance test, so differences between models are not conclusive.
6. The validation ranking and the test ranking of the models differ (section 13).
7. The tuning landscape is flat (the best candidates are within the fold-to-fold noise), and the selected values lie at the edge of the grid; a second tuning round was not run.
8. Tuning settings were chosen on the first 60% of the data; the forward-chaining comparison (section 7) overlaps with those rows and slightly favours the tree models.
9. Permutation importance is measured on shifted validation data and correlated columns can share importance.
10. Predicted probabilities are far below the actual test rate for all models; a fixed probability threshold does not guarantee a fixed calling capacity.
11. Ranking performance across customer groups (age and job) was not evaluated here; this is part of the explainability component.

## 15. Handoff

- **Selected model by the pre-set rule:** Logistic Regression (section 10). On the final test, Gradient Boosting ranked best (section 13); the team should decide together which model the dashboard and the explainability work use, and report the decision openly.
- **Ranking policy:** use the Top-20% ranking rule (Policy B), as in notebooks 05 and 06.
- **Probabilities:** use the ranking, not the absolute probability, when comparing periods (sections 8 and 12.5).
- **Explainability:** permutation importance is a first look; `HistGradientBoostingClassifier` works with SHAP's model-agnostic explainers on the full pipeline.

## 16. Saved Model Files

| File | Purpose |
| --- | --- |
| `models/gradient_boosting/gb_temporal_calibrated.joblib` | Final temporal Gradient Boosting and its calibration artifact |
| `models/gradient_boosting/gb_random_split_reference.joblib` | Random-split reference model (reference only, not for the dashboard) |

`gb_temporal_calibrated.joblib` stores a dictionary with the same keys as the other models: `base_model`, `base_name`, `calibration`, `calibrator`, `threshold`, `call_budget`, `operating_policy`, `dropped_features` (empty), `protocol`. The `base_model` is a full Scikit-learn Pipeline (preprocessing and model) and must be given a DataFrame with the 16 input columns (without `y`). The calibration step must be applied separately:

- **Sigmoid (selected):** clip the raw probability `s` to `[1e-6, 1 - 1e-6]`, compute `logit = log(s / (1 - s))` as a single column, then call `calibrator.predict_proba(logit)[:, 1]`.
- **Isotonic:** call `calibrator.predict(s)`.
- **Raw:** `calibrator` is `None`; use `s` directly.

A reload check in the notebook confirmed that the saved file reproduces the test probabilities. Figures and metric tables are in `models/gradient_boosting/` and `models/gradient_boosting/metrics/`.

## 17. Final Conclusion

Tuned Gradient Boosting is the strongest tree model: it improves from 0.5955 to 0.6344 validation ROC-AUC after regularization and ranks ahead of the Random Forest on validation and test. It did not overtake Logistic Regression on validation, so Logistic Regression remains the model selected by the rule fixed in advance. On the final test, however, Gradient Boosting has the best ranking at every call budget tested, finding about 31% of subscribers by calling 20% of customers (Lift 1.56x against 1.47x for Logistic Regression and 1.45x for Random Forest).

All three models are strongly affected by the shift in subscription rate over time: performance drops by about 0.12–0.14 ROC-AUC from a random split to a temporal test, and predicted probabilities are far below the later actual rate. The practical recommendation is to use the models to rank customers under a call budget, not to rely on the absolute probabilities, and to recalibrate periodically with recent labelled data. The final choice between Logistic Regression and Gradient Boosting should be taken by the team and reported transparently.