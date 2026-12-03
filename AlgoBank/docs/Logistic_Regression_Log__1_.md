# AlgoBank – Logistic Regression Technical Log

**Notebook:** `05_Logistic_Regression_Baseline.ipynb`

## 1. Overview

The purpose of this component is to develop a Logistic Regression baseline model that predicts the likelihood of bank customers subscribing to a term deposit.

The model serves as a reference for evaluating the performance of the Random Forest model and supports customer prioritization in phone marketing campaigns.

The workflow includes data preparation, model training, temporal evaluation, probability calibration, threshold selection, and customer ranking.

## 2. Dataset and Preparation

The project uses the UCI Bank Marketing dataset (original file `bank-full.csv`). The notebook reads the cleaned version produced in earlier notebooks, `data/processed/bank_clean.csv`, which contains 45,211 records and 16 input features, with the target variable `y`. The cleaned file includes the derived binary feature `previously_contacted`.

The target variable represents whether a customer subscribed to a term deposit:

- `yes`: Customer subscribed.
- `no`: Customer did not subscribe.

The target distribution is imbalanced, with approximately 11.7% positive cases and 88.3% negative cases.

### 2.1 Feature Preparation

The input features (`X`) were separated from the target (`y`).

Features were grouped into three categories:

- **Numerical:** age, balance, day, campaign, pdays, previous.
- **Binary:** previously\_contacted.
- **Categorical:** job, marital, education, default, housing, loan, contact, month, poutcome.

### 2.2 Preprocessing Pipeline

A Scikit-learn Pipeline was used to combine preprocessing and model training.

- `StandardScaler`: Scales numerical features.
- `OneHotEncoder`: Encodes categorical features.
- `passthrough`: Preserves the binary feature without additional transformation.
- `LogisticRegression`: Performs binary classification.

The preprocessing steps are fitted on training data to avoid data leakage.

The `duration` feature was excluded because it is only known after a phone call ends and would introduce data leakage. This exclusion was applied in the earlier data-cleaning step; `duration` is not present in the file used by this notebook.

## 3. Model Development

Three models were evaluated using a stratified random split:

1. **Dummy Classifier:** Predicts the majority class and serves as a reference baseline.
2. **Default Logistic Regression:** Uses the default class weighting.
3. **Balanced Logistic Regression:** Uses `class_weight="balanced"` to account for class imbalance.

In the random-split reference, Balanced Logistic Regression achieved substantially higher Recall than the default model (0.6238 vs. 0.1767), which is relevant to identifying potential subscribers. Its lower Precision was considered in the context of customer prioritization.

The final choice of the temporal baseline was made later, in Section 8, using the validation Brier Score after calibration. There, Balanced + Sigmoid (0.1134) outperformed Default + Sigmoid (0.1136) by a negligible margin, and the two have nearly identical validation ROC-AUC (0.6548 vs. 0.6540). The selection of the Balanced model should therefore not be read as a strong preference over the default weighting on the temporal data.

## 4. Random Split Evaluation

An initial stratified random split was performed:

- 80% Training.
- 20% Testing.
- `random_state=42`.
- Stratification preserved the target class proportions.

### Results

| Metric | Default Logistic Regression | Balanced Logistic Regression |
| --- | --: | --: |
| Precision | 0.6655 | 0.2668 |
| Recall | 0.1767 | 0.6238 |
| F1-score | 0.2793 | 0.3737 |
| ROC-AUC | 0.7713 | 0.7720 |
| PR-AUC | 0.4106 | 0.4095 |
| Top-10% Capture | 0.4197 | 0.4149 |

Balanced Logistic Regression achieved substantially higher Recall, while Default Logistic Regression achieved higher Precision.

The random split was retained as a reference only because it does not fully simulate prediction on future campaign records.

## 5. Temporal Evaluation Protocol

To simulate future deployment, the original record order was preserved.

According to the dataset documentation, records are arranged chronologically from May 2008 to November 2010.

The dataset was divided into four consecutive segments:

| Segment | Proportion | Rows | Purpose |
| --- | --: | --: | --- |
| Training | 60% | 27,126 | Model fitting |
| Calibration | 10% | 4,521 | Probability calibration |
| Validation | 10% | 4,521 | Model and threshold selection |
| Test | 20% | 9,043 | Final evaluation |

The test segment was kept separate from model selection and calibration decisions.

### 5.1 Target Distribution Across Segments

| Segment | Subscription Rate |
| --- | --: |
| Training | 5.0% |
| Calibration | 10.5% |
| Validation | 13.1% |
| Test | 31.6% |

The subscription rate increases substantially across the data segments, indicating a considerable difference in target distribution.

This distribution shift is an important limitation when evaluating generalization to later records.

## 6. Unseen Categories and Feature Selection

The categorical feature `month` presented the main unseen-category issue.

The training segment contained six observed months. Several months present in later segments were absent from training.

With `OneHotEncoder(handle_unknown="ignore", drop="first")`, unseen categories are encoded as all zeros.

Since August was the dropped reference category, unseen months receive the same encoded representation as August. This is an encoding consequence, not evidence that these months behave like August.

The unseen months accounted for approximately:

- 87% of calibration records.
- 56% of validation records.
- 20% of test records.

The `poutcome="unknown"` category appeared in only five test records.

### 6.1 Feature Selection Experiment

Three feature configurations were compared using validation data:

| Feature Set | Validation ROC-AUC | Validation PR-AUC |
| --- | --: | --: |
| All features | 0.6548 | 0.2290 |
| Without month | 0.6190 | 0.2112 |
| Without month and day | 0.6362 | 0.2290 |

All features were retained because this configuration achieved the highest validation ROC-AUC.

Although `month` introduces an unseen-category limitation, removing it reduced validation performance.

The selected feature set was therefore retained and documented as a limitation.

A separate experiment also showed that removing `pdays` reduced validation ROC-AUC from 0.6548 to 0.6243, supporting its retention.

## 7. Forward-Chaining Validation

TimeSeriesSplit with three expanding folds was used on the first 80% of the dataset.

Each fold trained on earlier records and validated on subsequent records.

### Results

| Fold | ROC-AUC | PR-AUC |
| --- | --: | --: |
| Fold 1 | 0.5692 | 0.0710 |
| Fold 2 | 0.5064 | 0.0648 |
| Fold 3 | 0.6101 | 0.1555 |
| **Mean** | **0.5619** | **0.0971** |
| **Standard Deviation** | **0.0523** | **0.0507** |

The results indicate variation in ranking performance across successive temporal periods.

Forward-chaining validation provides additional evidence that performance may change when the model is applied to later records.

## 8. Probability Calibration

Probability calibration was investigated to improve the reliability of predicted subscription probabilities.

Sigmoid and Isotonic calibration were evaluated using the calibration segment. Model and calibration selection was based on validation Brier Scores.

Sigmoid calibration is implemented as Platt scaling: a Logistic Regression fitted on the logit of the raw model score (see Section 13 for the required transformation at scoring time).

### 8.1 Validation Brier Scores

| Model | Calibration | Validation Brier Score |
| --- | --- | --: |
| Default Logistic Regression | Raw | 0.1198 |
| Default Logistic Regression | Sigmoid | 0.1136 |
| Default Logistic Regression | Isotonic | 0.1142 |
| Balanced Logistic Regression | Raw | 0.1909 |
| Balanced Logistic Regression | Sigmoid | 0.1134 |
| Balanced Logistic Regression | Isotonic | 0.1137 |
| Constant Baseline | — | 0.1205 |

Balanced Logistic Regression with Sigmoid Calibration was selected based on the lowest validation Brier Score (0.1134). This selection was made using validation data, not the final test set.

### 8.2 Final Test Brier Scores

| Model | Brier Score |
| --- | --: |
| Balanced Logistic Regression – Raw | 0.2366 |
| Balanced Logistic Regression – Sigmoid | 0.2569 |
| Constant Baseline | 0.2865 |

On the final test period, calibrated probabilities performed worse than raw probabilities according to the Brier Score.

The mean predicted probability after Sigmoid Calibration was 0.103, while the actual subscription rate was 0.316.

This indicates that calibration learned from earlier data did not generalize well to the later period.

Periodic recalibration using recent labeled campaign data may be necessary.

## 9. Threshold Selection and Customer Prioritization

A validation-based threshold selection process was implemented to support campaign planning.

The assumed call budget was:

`CALL_BUDGET = 0.20`

This represents an assumed business constraint and must be confirmed with the bank.

The selected fixed threshold was:

`THRESHOLD = 0.1105`

This value is the probability that selects the top 20% of customers on the validation segment.

The fixed threshold and the Top-20% ranking policy are two separate operating approaches:

- **Fixed Threshold:** Selects customers whose predicted probability is at least 0.1105. It does not guarantee a fixed number of calls.
- **Top-20% Ranking:** Ranks customers by predicted probability and selects the highest-ranked 20%, subject to rounding.

The fixed threshold selected 26.3% of customers on the test set, exceeding the assumed 20% budget.

On the validation segment, the F1-optimal threshold of approximately 0.09 would have selected 44.7% of customers, also far exceeding the assumed budget.

### 9.1 Operating Policy Comparison

Two operating policies were evaluated on the test set:

| Metric | Fixed Threshold | Top-20% Ranking |
| --- | --: | --: |
| Selection Rule | 0.1105 | Highest-ranked 20% |
| Customers Selected | 26.3% | 20.0% |
| Precision | 47.1% | 46.5% |
| Recall | 39.3% | 29.4% |
| Lift (Precision / Base Rate) | ≈1.49x | 1.47x |

The Fixed Threshold policy shows a higher Recall and Lift only because it contacts 26.3% of customers instead of 20%. The two policies are therefore not comparable at equal cost, and the ranking-based policy was preferred because it respects the assumed call budget.

### 9.2 Comparison Against Random Calling

Under the same 20% call budget:

- Model Recall: 29.4%.
- Random Selection Recall: 20%.
- Model Lift: 1.47x.
- Random Selection Lift: 1.00x.

The model therefore identifies a higher proportion of actual subscribers than random selection under the same assumed calling capacity.

### 9.3 Test Confusion Matrix

For the Top-20% operating policy:

|  | Predicted No | Predicted Yes |
| --- | --: | --: |
| Actual No | 5,220 | 967 |
| Actual Yes | 2,015 | 841 |

These results illustrate the trade-off between identifying subscribers and contacting customers who ultimately do not subscribe.

## 10. Final Test Results

The selected baseline is Balanced Logistic Regression with all features retained and Sigmoid Calibration.

| Metric | Result |
| --- | --: |
| ROC-AUC | 0.6474 |
| PR-AUC | 0.4219 |
| Test Base Rate | 0.3158 |
| Top-10% Capture | 0.1418 |
| Top-20% Capture | 0.2945 |
| Brier Score (Sigmoid) | 0.2569 |
| Brier Score (Raw) | 0.2366 |
| Mean Predicted Probability (Sigmoid) | 0.1033 |

Top-10% and Top-20% Capture are ranking-based evaluation metrics. They are calculated by selecting the highest-scoring customers, independently of the fixed threshold of 0.1105.

### Random vs. Temporal Evaluation

| Metric | Random Split | Temporal Test |
| --- | --: | --: |
| ROC-AUC | 0.7720 | 0.6474 |
| Top-10% Capture | 0.4149 | 0.1418 |

The random split produced more optimistic performance estimates than temporal evaluation.

Precision, Recall, F1-score, and PR-AUC should not be directly compared across the two test sets without considering their different subscription rates (11.7% vs. 31.6%).

## 11. Limitations

The following limitations were identified:

1. The dataset does not contain an explicit date column. Chronological row order is assumed based on the dataset documentation.
2. The subscription rate changes substantially across the data segments.
3. Several month categories are absent from the training segment.
4. The 20% call budget is an assumption requiring confirmation from the bank.
5. Sigmoid Calibration improved validation results but did not improve the final test Brier Score.
6. Forward-chaining results show variation across temporal folds.
7. The fixed probability threshold does not guarantee a fixed calling capacity across different campaign periods. A ranking-based policy is more suitable when the call budget is defined as a fixed percentage.
8. The model requires further evaluation across customer groups and additional campaign periods.
9. The advantage of Balanced over Default weighting on the temporal data is negligible (validation Brier 0.1134 vs. 0.1136).

## 12. Handoff to Random Forest

The Logistic Regression model serves as the baseline for comparison with Random Forest.

For a fair comparison, Notebook 06 should follow the same:

- Chronological 60/10/10/20 split.
- Feature preparation and encoding rules.
- Training, calibration, validation, and test separation.
- Top-20% customer selection policy.
- Evaluation metrics.
- Forward-chaining validation approach.

The Random Forest model should use the same Top-20% ranking rule for the primary campaign comparison. Any differences in calibration or threshold selection should be documented separately.

The baseline comparison targets are:

| Metric | Logistic Regression Baseline |
| --- | --: |
| Test ROC-AUC | 0.6474 |
| Top-10% Capture | 0.1418 |
| Top-20% Capture | 0.2945 |
| Lift at 20% Budget | 1.4728x |
| Top-20% Precision | 0.4652 |
| Forward-Chaining Mean ROC-AUC | 0.5619 |

These values are comparison benchmarks, not guaranteed Random Forest outcomes.

## 13. Saved Model Files

| File | Purpose |
| --- | --- |
| `models/logreg_temporal_calibrated.joblib` | Final temporal Logistic Regression model and calibration artifact |
| `models/logreg_random_split_reference.joblib` | Random-split reference model |

The `logreg_temporal_calibrated.joblib` file stores a dictionary rather than a standalone Scikit-learn estimator. It contains the following keys:

- `base_model`
- `base_name`
- `calibration`
- `calibrator`
- `threshold`
- `call_budget`
- `operating_policy`
- `dropped_features`
- `protocol`

Downstream integration must load the dictionary and access the appropriate components. The `base_model` alone should not be treated as the complete calibrated prediction pipeline; the calibration component must also be applied when calibrated probabilities are required.

### 13.1 Applying the Calibrator

The calibrator is not applied directly to the raw probability in the Sigmoid case. The notebook's helper function `logit` is not stored in the file, so downstream code must reproduce it:

- **Raw (`calibration == "Raw"`):** `calibrator` is `None`; use the raw probability from `base_model.predict_proba(X)[:, 1]`.
- **Sigmoid (selected):** clip the raw probability `s` to `[1e-6, 1 - 1e-6]`, compute `logit = log(s / (1 - s))` reshaped to a single column, then call `calibrator.predict_proba(logit)[:, 1]`.
- **Isotonic:** call `calibrator.predict(s)` on the raw probability.

Passing the raw probability directly to a Sigmoid calibrator, or skipping the clipping and logit steps, produces incorrect probabilities.

## 14. Final Conclusion

The Logistic Regression baseline established a complete modeling and evaluation workflow for AlgoBank.

Temporal evaluation revealed substantial differences between earlier and later data, resulting in lower performance than random evaluation.

The model demonstrated value as a customer-ranking baseline under an assumed 20% calling budget, achieving a Lift of 1.47x compared with random selection.

However, the results also highlighted limitations in temporal generalization and probability calibration.

These findings provide a documented reference for evaluating the Random Forest model and guiding future improvements to the AlgoBank customer prioritization system.
