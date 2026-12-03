# AlgoBank – Random Forest Technical Log

**Notebook:** `06_Random_Forest.ipynb`

## 1. Overview

The purpose of this component is to develop an advanced Random Forest model that predicts the likelihood of bank customers subscribing to a term deposit, to tune it, to compare it with the Logistic Regression baseline (notebook 05), to select the best-performing model on validation data, and to assess probability calibration with Platt Scaling (Sigmoid) and Isotonic Regression.

The workflow follows the same protocol as the baseline so that the comparison is fair: the same chronological split, features, metrics and call-budget policy.

## 2. Dataset and Preparation

The notebook reads `data/processed/bank_clean.csv` (45,211 records, 16 input features and the target `y`; `duration` already excluded). The target is imbalanced (approximately 11.7% positive).

### 2.1 Feature Preparation

The feature groups are identical to notebook 05:

- **Numerical:** age, balance, day, campaign, pdays, previous.
- **Binary:** previously\_contacted.
- **Categorical:** job, marital, education, default, housing, loan, contact, month, poutcome.

### 2.2 Preprocessing Pipeline

A Scikit-learn Pipeline combines preprocessing and the model. It differs from the baseline in two deliberate ways, because the model is tree-based:

- **No `StandardScaler`.** Trees split on thresholds, so scaling does not change their result. Numerical columns are passed through unchanged.
- **`OneHotEncoder(handle_unknown="ignore")` without `drop="first"`.** The dropped category is only needed for a linear model. Here a category unseen in training is encoded as all zeros, which no real category has, so unseen months are no longer encoded like August.

Outliers in `balance` and `campaign` are kept, as decided in `cleaning_log.md`. Preprocessing is part of the pipeline, so it is fitted only on the training data of each fit (and of each forward-chaining fold).

## 3. Evaluation Protocol

The protocol is the same as in notebook 05 and was verified by assertions in the notebook (segment sizes and yes-rates match).

| Segment | Proportion | Rows | Purpose |
| --- | --: | --: | --- |
| Training | 60% | 27,126 | Model fitting and tuning (forward-chaining inside this segment) |
| Calibration | 10% | 4,521 | Fitting the calibrators |
| Validation | 10% | 4,521 | Model and calibration selection |
| Test | 20% | 9,043 | Final evaluation (used once) |

Subscription rates are 5.0% (training), 10.5% (calibration), 13.1% (validation) and 31.6% (test). This distribution shift is the main limitation of the project.

Because of the shift, models are compared on **ranking metrics** (ROC-AUC, PR-AUC, Top-10% and Top-20% Capture, Lift), which need only the correct order of customers, not exact probabilities. Calibration is assessed separately. The baseline was rebuilt inside the notebook and reproduced notebook 05 exactly (validation ROC-AUC 0.6548, PR-AUC 0.2290, Brier 0.1134; forward-chaining mean ROC-AUC 0.5619; test ROC-AUC 0.6474, Brier 0.2569 / 0.2366).

## 4. Unseen Categories

The unseen-month situation is the same as in notebook 05. The training segment contains six months (May, June, July, August, October, November); months absent from training account for 87% of calibration rows, 56% of validation rows and 20% of test rows. A forest cannot learn a seasonal effect for months it never saw, so this is documented as a limitation. The same feature set is used for both models so the comparison stays fair.

## 5. Default Random Forest

An untuned Random Forest (300 trees) fitted on the training segment was clearly worse than the baseline on validation:

| Model | ROC-AUC | PR-AUC | Top-20% Capture | Lift at 20% |
| --- | --: | --: | --: | --: |
| Logistic Regression (balanced, raw) | 0.6548 | 0.2290 | 0.3592 | 1.80x |
| Random Forest (default) | 0.5241 | 0.1443 | 0.2260 | 1.13x |

A likely explanation (not tested separately) is that default trees grow until they memorize their training rows, and the training period (5% subscribers, only 2.8% previously contacted customers) differs strongly from later periods. This motivated regularization.

## 6. Feature Check

The three feature configurations from notebook 05 were compared on validation, for a default and a regularized forest (`min_samples_leaf=50`, `max_depth=12`, `class_weight="balanced_subsample"`), both fitted on the training segment:

| Forest | Feature Set | Validation ROC-AUC | Validation PR-AUC |
| --- | --- | --: | --: |
| Default | All features | 0.5241 | 0.1443 |
| Default | Without month | 0.5127 | 0.1453 |
| Default | Without month and day | 0.5193 | 0.1494 |
| Regularized | All features | 0.6079 | 0.1760 |
| Regularized | Without month | 0.5593 | 0.1493 |
| Regularized | Without month and day | 0.6021 | 0.1728 |

All features were retained: this gave the highest ROC-AUC for the regularized forest, and it matches the baseline's feature set. As in notebook 05, part of the benefit of `month` may come from how the unseen months are encoded rather than from a real seasonal signal.

## 7. Hyperparameter Tuning

Tuning used forward-chaining as required by the action plan: `TimeSeriesSplit` with three expanding folds **inside the training segment only** (200 trees per candidate). The validation and test segments were not used. The configuration with the highest mean forward-chaining ROC-AUC was selected.

### 7.1 Round 1

Grid: `min_samples_leaf` in {5, 20, 50, 100}, `max_depth` in {6, 12, None}, `class_weight` in {None, balanced\_subsample} (24 candidates). The best configuration was `min_samples_leaf=100`, `max_depth=12`, no class weighting (mean ROC-AUC 0.5439, standard deviation 0.0369). The ten best candidates lay between 0.537 and 0.544, a spread smaller than the fold-to-fold standard deviation, so they are practically tied. The best leaf size was at the edge of the grid.

### 7.2 Round 2

`max_depth` was fixed at 12. Grid: `min_samples_leaf` in {100, 200, 400, 800}, `max_features` in {sqrt, 0.5}, `class_weight` in {None, balanced\_subsample} (16 candidates). The selected configuration was:

| Parameter | Value |
| --- | --- |
| `min_samples_leaf` | 400 |
| `max_depth` | 12 |
| `max_features` | 0.5 |
| `class_weight` | None |
| `n_estimators` (final model) | 500 |

Mean forward-chaining ROC-AUC was 0.5470 (standard deviation 0.0340); the eight best candidates lay between 0.542 and 0.547. Tuning has therefore reached a plateau, and further grid search is unlikely to change the conclusion. Round 2 was kept because it was selected by the forward-chaining rule; validation was not used to choose between the rounds.

### 7.3 Validation Comparison

| Model | ROC-AUC | PR-AUC | Top-10% Capture | Top-20% Capture | Lift at 20% |
| --- | --: | --: | --: | --: | --: |
| Logistic Regression (balanced, raw) | 0.6548 | 0.2290 | 0.2024 | 0.3592 | 1.80x |
| Random Forest (default) | 0.5241 | 0.1443 | 0.1231 | 0.2260 | 1.13x |
| Random Forest (tuned, round 1) | 0.5923 | 0.1834 | 0.1619 | 0.2884 | 1.44x |
| Random Forest (tuned, round 2) | 0.5933 | 0.1773 | 0.1585 | 0.2681 | 1.34x |

Regularization is the main driver of improvement (0.5241 to 0.5933 ROC-AUC), but the tuned forest remains below the baseline on every ranking metric.

## 8. Forward-Chaining Stability (Same Folds as Notebook 05)

Both models were evaluated on the three expanding folds of notebook 05 (first 80% of the data). The Logistic Regression rows reproduce notebook 05.

| Fold | LogReg ROC-AUC | RF ROC-AUC | LogReg Top-20% | RF Top-20% |
| --- | --: | --: | --: | --: |
| Fold 1 | 0.5692 | 0.5838 | 0.2520 | 0.2972 |
| Fold 2 | 0.5064 | 0.5142 | 0.2036 | 0.2432 |
| Fold 3 | 0.6101 | 0.5833 | 0.3049 | 0.2927 |
| **Mean** | **0.5619** | **0.5604** | **0.2535** | **0.2777** |
| **Standard Deviation** | 0.0523 | 0.0400 | 0.0507 | 0.0299 |

The two models show similar stability: mean ROC-AUC differs by 0.0015 and PR-AUC is about equal (0.0971 vs 0.0990). Random Forest is ahead in folds 1 and 2 and behind in fold 3; with three folds this is not a clear winner. Note that the Random Forest settings were tuned on the first 60% of the data, which overlaps with the early folds, so this comparison slightly favours Random Forest. Nothing is selected from this section.

## 9. Probability Calibration

Sigmoid (Platt scaling on the logit of the raw score) and Isotonic calibration were fitted on the calibration segment and compared on validation with the Brier score, using the same code as notebook 05.

| Model | Calibration | Validation Brier Score | Mean Predicted | Actual Rate |
| --- | --- | --: | --: | --: |
| Random Forest | Raw | 0.1181 | 0.0588 | 0.1312 |
| Random Forest | Sigmoid | 0.1143 | 0.0893 | 0.1312 |
| Random Forest | Isotonic | 0.1146 | 0.0842 | 0.1312 |
| Constant Baseline | — | 0.1205 | 0.0504 | 0.1312 |

Random Forest with Sigmoid calibration was selected (lowest validation Brier, 0.1143), but Isotonic is practically identical, so the choice is a near-tie. Raw and Sigmoid have identical ROC-AUC (0.5933) because a sigmoid only rescales scores and does not change the order of customers. All candidates still predicted too low, and the improvement over the constant baseline is small. The calibrated forest (0.1143) is about the same as the calibrated Logistic Regression (0.1134).

## 10. Feature Importance

Permutation importance on the validation set (drop in ROC-AUC when one original column is shuffled; 5 repeats):

| Feature | Drop in ROC-AUC |
| --- | --: |
| month | 0.0557 |
| balance | 0.0328 |
| marital | 0.0135 |
| campaign | 0.0045 |
| age | 0.0041 |
| loan | 0.0021 |
| housing, pdays, education | ≤ 0.0004 |
| default, previous, poutcome, previously\_contacted | 0.0000 |
| contact | −0.0010 |
| job | −0.0024 |
| day | −0.0155 |

- `month` is the most important column, but 56% of validation rows come from months absent from training, so part of this importance may reflect the forest separating familiar from unseen months rather than a real seasonal effect (not tested).
- `marital` has a large spread across repeats (standard deviation 0.0068) and should be treated with caution.
- The previous-campaign columns (`poutcome`, `previous`, `previously_contacted`, `pdays`) contribute almost nothing, although the share of previously contacted customers grows strongly over time. A possible explanation is that they are rare in the training segment and the leaves contain at least 400 rows; this is a hypothesis, not a tested result.
- Shuffling `day` increases validation ROC-AUC, so the forest learned day-of-month patterns that do not hold in later periods.

This is a first look. The full explanation of predictions (Feature Importance or SHAP) belongs to the customer prioritization and explainability component.

## 11. Model Selection

**Selection rule (fixed before looking at any test result):** the model with the higher validation ROC-AUC is selected, because the business use is ranking customers under a call budget.

| Metric (validation) | Logistic Regression (Balanced + Sigmoid) | Random Forest (tuned + Sigmoid) |
| --- | --: | --: |
| ROC-AUC | 0.6548 | 0.5933 |
| PR-AUC | 0.2290 | 0.1773 |
| Top-10% Capture | 0.2024 | 0.1585 |
| Top-20% Capture | 0.3592 | 0.2681 |
| Lift at 20% | 1.80x | 1.34x |
| Brier Score | 0.1134 | 0.1143 |
| Forward-Chaining Mean ROC-AUC | 0.5619 | 0.5604 |

**Logistic Regression is selected.** Brier score and forward-chaining stability are practically tied, so Random Forest shows no advantage in probability quality or stability either. A possible reason is that a forest can only reproduce patterns it has seen, whereas a linear model can extend simple trends; part of the gap may also come from the unseen-month encoding. Neither explanation was tested. The selection was made on validation and does not change after the test evaluation.

## 12. Call Budget and Operating Policies

`CALL_BUDGET = 0.20` is the same assumption as in notebook 05 (20% of customers per campaign) and must be confirmed with the bank. Two operating policies are reported, with the same definitions as notebook 05:

- **Policy A, fixed threshold:** call everyone whose calibrated probability is at least the threshold chosen on validation (0.1175 for a 20% budget). The number of calls depends on the period and can exceed the budget.
- **Policy B, Top-B% ranking:** call exactly the top B% of customers by predicted probability. It never exceeds the budget and is the primary policy for comparing models.

After Sigmoid calibration there are 4,514 distinct probability values among the 4,521 validation customers, so the ranking has almost no ties.

## 13. Final Test Results

The test set was used once. The Logistic Regression rows reproduce notebook 05.

| Metric | Logistic Regression | Random Forest |
| --- | --: | --: |
| ROC-AUC | 0.6474 | 0.6324 |
| PR-AUC | 0.4219 | 0.4195 |
| Test Base Rate | 0.3158 | 0.3158 |
| Top-10% Capture | 0.1418 | 0.1541 |
| Top-20% Capture | 0.2945 | 0.2896 |
| Brier Score (Sigmoid) | 0.2569 | 0.2586 |
| Brier Score (Raw) | 0.2366 | 0.2766 |
| Mean Predicted Probability (Sigmoid) | 0.1033 | 0.0965 |

### 13.1 Policy B (Top-B% Ranking), Test Set

Random Forest:

| Call Budget | Precision | Recall | Lift | Random Recall |
| --: | --: | --: | --: | --: |
| 5% | 0.4779 | 0.0756 | 1.51x | 0.05 |
| 10% | 0.4867 | 0.1541 | 1.54x | 0.10 |
| 20% | 0.4574 | 0.2896 | 1.45x | 0.20 |
| 30% | 0.4196 | 0.3985 | 1.33x | 0.30 |
| 50% | 0.4015 | 0.6355 | 1.27x | 0.50 |

Logistic Regression (from notebook 05, reproduced): Recall 0.0644 / 0.1418 / 0.2945 / 0.4419 / 0.6642 and Lift 1.29x / 1.42x / 1.47x / 1.47x / 1.33x at the same budgets.

At the 20% budget the two models are practically tied (Recall 0.290 vs 0.295, a gap of about 14 subscribers out of 2,856), and both beat random calling (Recall 0.20, Lift 1.00x). Random Forest is ahead at the very top of the list (5% and 10% budgets) and Logistic Regression from a 30% budget upward. The gain curves almost overlap.

### 13.2 Confusion Matrix (Random Forest, Top-20% Ranking)

|  | Predicted No | Predicted Yes |
| --- | --: | --: |
| Actual No | 5,206 | 981 |
| Actual Yes | 2,029 | 827 |

### 13.3 Policy A (Fixed Threshold, Random Forest)

The validation threshold 0.1175 selected **27.2%** of test customers (Precision 0.4226, Recall 0.3634), exceeding the 20% budget. Logistic Regression showed the same effect (26.3%). Policy A is not comparable to Policy B at equal cost, which is why Top-B% ranking is the primary policy.

### 13.4 Random vs. Temporal Evaluation

| Setting | ROC-AUC | PR-AUC | Top-10% Capture |
| --- | --: | --: | --: |
| Logistic Regression, random split | 0.7720 | 0.4095 | 0.4149 |
| Logistic Regression, temporal test | 0.6474 | 0.4219 | 0.1418 |
| Random Forest, random split | 0.7732 | 0.4016 | 0.3989 |
| Random Forest, temporal test | 0.6324 | 0.4195 | 0.1541 |

On the random split the two models are tied, and both lose about 0.12–0.14 ROC-AUC on the temporal test. The random split mixes all periods into training, so it overstates future performance. Precision, Recall and PR-AUC should not be compared across the two test sets because their yes-rates differ (11.7% vs 31.6%).

### 13.5 Calibration on the Final Test

Both models predict far too low in the later period (Random Forest mean 0.097 vs actual rate 0.316), but the observed rate rises with the predicted probability (about 0.12 in the lowest bin to about 0.48 in the highest), so the ranking carries real signal. Sigmoid calibration improved the Random Forest Brier score (0.2766 to 0.2586) but worsened the Logistic Regression one (0.2366 to 0.2569). The raw Logistic Regression scores are inflated by class weighting (mean 0.43) and happened to sit closer to the high test rate, so its raw Brier score should not be read as better probabilities. All versions are only slightly better than the constant baseline (0.2865). Absolute probabilities should not be trusted across periods; periodic recalibration on recent labelled campaigns would be needed.

## 14. Limitations

1. The dataset does not contain an explicit date column. Chronological row order is assumed from the dataset documentation.
2. The subscription rate changes substantially across segments (5.0% to 31.6%), which affects both ranking and calibration.
3. Six months are absent from the training segment; `month` is retained for consistency with the baseline.
4. The 20% call budget is an assumption requiring confirmation from the bank.
5. There is one test period only and no significance test, so small differences between the models are not conclusive.
6. The Random Forest settings were tuned on the first 60% of the data; the forward-chaining comparison with the baseline (section 8) overlaps with those rows and slightly favours Random Forest.
7. The tuning landscape is flat (the best candidates are within the fold-to-fold noise), so the selected settings are the best of a tied group.
8. Permutation importance is measured on shifted validation data and correlated columns can share importance.
9. Predicted probabilities are far below the actual test rate for both models; a fixed probability threshold does not guarantee a fixed calling capacity.
10. The model requires further evaluation across customer groups (age and job) and additional campaign periods; this is part of the explainability component.

## 15. Handoff

- **Selected model for the project:** Logistic Regression (section 11). The Random Forest is the advanced-model comparison. Customer ranking and explainability can load either file in the same way.
- **Ranking policy:** use the Top-20% ranking rule (Policy B) for the primary comparison, as in notebook 05.
- **Ranking performance:** the two models are practically tied on test at the 20% budget (Lift 1.47x vs 1.45x), so any ranking-based figure for the dashboard is similar for both.
- **Probabilities:** use the ranking, not the absolute probability, when comparing periods (sections 9 and 13.5).
- A third model (Gradient Boosting, notebook 07) was added later and ranks best on the final test; see docs/Gradient Boosting Log.md

## 16. Saved Model Files

| File | Purpose |
| --- | --- |
| `models/random_forest/rf_temporal_calibrated.joblib` | Final temporal Random Forest and its calibration artifact |
| `models/random_forest/rf_random_split_reference.joblib` | Random-split reference model (reference only, not for the dashboard) |

`rf_temporal_calibrated.joblib` stores a dictionary with the same keys as the baseline file: `base_model`, `base_name`, `calibration`, `calibrator`, `threshold`, `call_budget`, `operating_policy`, `dropped_features`, `protocol`. The `base_model` is a full Scikit-learn Pipeline (preprocessing and forest); it must be given a DataFrame with the 16 input columns (without `y`). The calibration step must be applied separately:

- **Sigmoid (selected):** clip the raw probability `s` to `[1e-6, 1 - 1e-6]`, compute `logit = log(s / (1 - s))` as a single column, then call `calibrator.predict_proba(logit)[:, 1]`.
- **Isotonic:** call `calibrator.predict(s)`.
- **Raw:** `calibrator` is `None`; use `s` directly.

A reload check in the notebook confirmed that the saved file reproduces the test probabilities.

Figures and metric tables are saved in `models/random_forest/` and `models/random_forest/metrics/`.

## 17. Final Conclusion

The tuned Random Forest improved substantially over the untuned forest (validation ROC-AUC 0.5241 to 0.5933) but did not beat the Logistic Regression baseline on validation, so Logistic Regression was selected by the rule fixed in advance. On the final test, the two models are practically tied at the 20% call budget: both identify about 29% of subscribers by calling 20% of customers, roughly 1.45–1.47 times better than random calling. Random Forest is slightly better at the very top of the ranked list and Logistic Regression from a 30% budget upward.

Both models are strongly affected by the shift in subscription rate over time: performance drops from a random split to a temporal test, and predicted probabilities are far below the later actual rate. The practical recommendation is to use the models to rank customers under a call budget, not to rely on the absolute probabilities, and to recalibrate periodically with recent labelled data.