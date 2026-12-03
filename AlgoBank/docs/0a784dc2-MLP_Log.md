# Multi-Layer Perceptron – Complete Model Documentation

## 1. Model identity and purpose

- **Full name:** Multi-Layer Perceptron
- **Algorithm:** Feed-forward neural-network classifier
- **Project:** AlgoBank – customer subscription prediction for term-deposit phone-marketing campaigns.
- **Purpose:** Estimate the probability that a customer subscribes (`y = yes`) and support ranking customers for campaign prioritization.
- **Model role:** Additional candidate model. The project's current selected model is MLP, based on the available validation results.

## 2. How the model works

A feed-forward neural network learns nonlinear relationships by passing transformed customer features through hidden layers and an output layer. Its output score estimates the likelihood of the positive class and is calibrated before use as a probability.

The model's output score is calibrated using the selected calibration method before it is interpreted as a probability. Customers can then be ranked from highest to lowest predicted probability.

## Dataset, preprocessing, and evaluation protocol

- **Dataset:** UCI Bank Marketing (`bank-full.csv`), represented in the project by `bank_clean.csv`.
- **Dataset size:** 45,211 customer-contact records.
- **Target:** `y` (`yes` / `no`), indicating whether the customer subscribed to a term deposit.
- **Temporal order:** records are treated as chronological (May 2008–November 2010); the dataset has no explicit date column in the modelling table.
- **Temporal split:** first 60% for training, next 10% for calibration, next 10% for validation, and final 20% for test. The split preserves row order and does not shuffle.
- **Tuning:** three expanding forward-chaining folds are used within the development/training portion; model candidates are compared using forward-chaining ROC-AUC.
- **Preprocessing:** numerical variables are standardized for models configured with scaled preprocessing; categorical variables are one-hot encoded. Preprocessing is inside the pipeline so transformations are fitted on training data.
- **Leakage prevention:** `duration` (call duration) is excluded because it is not available before the marketing call.
- **Feature engineering:** Notebook 08 selected the `previous` and `job_edu` groups. These groups are added through fixed, rule-based transformations.
- **Calibration:** sigmoid/Platt and isotonic calibrators are fitted using the calibration segment; the preferred calibration is selected using validation results.
- **Campaign assumption:** the operational call budget is set to 20% for evaluation. This is a project assumption, not a confirmed bank capacity.
- **Test discipline:** validation is used for model and calibration selection. The chronological test segment is intended for final reporting, not further tuning.


## 3. Features used

- **Feature groups recorded for this run:** `previous`, `job_edu`.
- **Feature groups selected by Notebook 08:** `previous`, `job_edu`.
- The engineered groups are generated using fixed rules. The feature engineering notebook accepted `previous` and `job_edu`; other tested groups were rejected under the project's acceptance rule.
- `duration` is excluded from model inputs.

## 4. Model configuration

The selected configuration records one hidden layer with 64 units, `alpha=0.001`, and `learning_rate_init=0.003`. The notebook's default classifier configuration also enables early stopping.

### Hyperparameter search and forward-chaining

- The notebook samples candidate hyperparameter combinations and evaluates them using three expanding forward-chaining folds.
- **Number of candidates evaluated:** 8.
- **Mean forward-chaining ROC-AUC of the selected tuning candidate:** 0.5489.
- **Forward-chaining stability ROC-AUC mean:** 0.5800.
- **Forward-chaining stability ROC-AUC standard deviation:** 0.0305.

## 5. Probability calibration and operating threshold

- **Selected calibration:** Isotonic.
- **Call-budget assumption:** 20% of customers.
- **Threshold selected on validation for the 20% budget:** 0.12716.
- Calibration affects probability quality (including Brier score); ranking metrics may remain unchanged or change only if calibration changes ordering.

## 6. Validation results

The following metrics are from the chronological validation segment. The validation subscription rate in this run was 0.1312.

| Metric | Value |
|---|---:|
| ROC-AUC | 0.6419 |
| PR-AUC | 0.2215 |
| Precision at 20% budget | 0.2212 |
| Recall at 20% budget | 0.3373 |
| F1 at 20% budget | 0.2672 |
| Lift@20% | 1.6867 |
| Top-10% subscriber capture | 0.1956 |
| Top-20% subscriber capture | 0.3373 |
| Brier score | 0.1117 |
| Mean predicted probability | 0.0895 |
| Actual subscription rate | 0.1312 |

## 7. Final chronological test results

The following metrics are from the final chronological test segment. The test subscription rate was 0.3158.

| Metric | Value |
|---|---:|
| ROC-AUC | 0.6567 |
| PR-AUC | 0.4326 |
| Precision at 20% budget | 0.5100 |
| Recall at 20% budget | 0.3228 |
| F1 at 20% budget | 0.3954 |
| Lift@20% | 1.6147 |
| Top-10% subscriber capture | 0.1558 |
| Top-20% subscriber capture | 0.3228 |
| Brier score | 0.2522 |
| Mean predicted probability | 0.1144 |
| Actual subscription rate | 0.3158 |

### Interpretation at the 20% call budget

- **Precision@20%:** 0.5100; among the customers selected in the top 20%, this is the proportion who subscribed.
- **Recall@20% / Top-20% capture:** 0.3228; this is the share of all test-set subscribers captured in the selected top 20%.
- **Lift@20%:** 1.6147 relative to random selection at the same budget.
- **Top-10% capture:** 0.1558 of all subscribers captured in the top-ranked 10%.

## 8. Calibration comparison

The notebook compares raw scores, sigmoid calibration, and isotonic calibration using the calibration segment and validation results. The selected method for this model is **Isotonic**. The selected validation Brier score is 0.1117; the raw/calibrated comparison is recorded in the notebook's calibration results.

## 9. Permutation feature importance

Permutation importance is calculated on a validation sample by shuffling one original input feature at a time and measuring the resulting drop in ROC-AUC. Larger drops indicate that the model's validation ranking relied more heavily on that feature. This is a model-specific diagnostic, not a causal effect.

| Rank | Feature | ROC-AUC drop (mean) | Std. dev. |
|---:|---|---:|---:|
| 1 | `month` | 0.04004 | 0.00705 |
| 2 | `pdays` | 0.03196 | 0.00244 |
| 3 | `poutcome` | 0.03158 | 0.00576 |
| 4 | `balance` | 0.01438 | 0.00282 |
| 5 | `marital` | 0.01072 | 0.00332 |
| 6 | `education` | 0.00651 | 0.00165 |
| 7 | `loan` | 0.00624 | 0.00096 |
| 8 | `campaign` | 0.00347 | 0.00207 |

## 10. Business interpretation

- Produces a customer-level subscription score.
- Supports sorting customers by predicted likelihood of subscribing.
- Supports prioritization when the bank has a limited calling capacity.
- Lift and capture metrics help translate ranking quality into campaign terms.
- The 20% call budget is an illustrative project assumption and should be replaced with the bank's actual operational capacity if known.

## 11. Limitations and cautions

- The target subscription rate changes substantially across chronological segments. Validation has a lower positive rate than the final test segment; therefore, probabilities and Brier scores can shift under temporal drift.
- The model's test metrics are a final holdout report and should not be used to select hyperparameters or calibrators.
- Permutation importance describes predictive reliance in this validation sample; it does not establish causality.
- A threshold based on a fixed 20% budget may need recalibration when campaign capacity or the subscription rate changes.
- Model performance should be monitored on later campaigns before deployment.

## 12. Summary

This run used the selected `previous` and `job_edu` feature groups, a chronological train/calibration/validation/test protocol, forward-chaining hyperparameter tuning, and Isotonic probability calibration. Its validation and final test results are reported above. Use validation results for selection and retain the final test results for unbiased final reporting.
