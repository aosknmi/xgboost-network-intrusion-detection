# Group B: XGBoost Model Development for Network Intrusion Detection

## 1. Introduction

This project focuses on developing a Machine Learning classification model using **Extreme Gradient Boosting (XGBoost)** to detect anomalous network traffic. The model learns from network-flow features and predicts whether a traffic record represents normal activity or an anomaly.

The task is a binary classification problem. The target variable is `label`, where **0 represents normal traffic** and **1 represents anomalous traffic**. The project covers dataset exploration, preprocessing, feature selection, model training, hyperparameter tuning, evaluation, feature importance analysis and model saving.

## 2. Project Objectives

The objectives of the project were to:

- Examine and understand the network intrusion dataset.
- Explore the dataset structure, features and target distribution.
- Prepare the data for Machine Learning.
- Exclude identifiers and potentially label-revealing features.
- Train an XGBoost classification model.
- Tune model hyperparameters using cross-validation.
- Evaluate the model using accuracy, precision, recall, F1-score, ROC-AUC and a confusion matrix.
- Examine feature importance.
- Save the trained model and project outputs for future use.

## 3. Dataset Description

The dataset used was `network_intrusion_dataset.csv`. It contains **10,000 observations and 83 columns**. The columns include network-flow measurements, packet statistics, byte counts, port information, protocol information, engineered features and labels.

The target variable is `label`:

- **0 — Normal traffic**
- **1 — Anomalous traffic**

The dataset contained **5,000 records for normal traffic and 5,000 records for anomalous traffic**, representing an evenly balanced target distribution.

The `anomaly_type` field contained the following categories:

| Category | Records |
|---|---:|
| none | 5,000 |
| icmp_flood | 642 |
| c2_beacon | 642 |
| data_exfiltration | 641 |
| ddos | 640 |
| dns_tunneling | 632 |
| syn_flood | 629 |
| brute_force | 614 |
| port_scan | 560 |

The `anomaly_type` column was used during exploratory analysis to understand the represented traffic categories, but it was excluded from the model input because it directly describes the attack category and could reveal the target.

## 4. Exploratory Data Analysis

The dataset was examined using Pandas methods such as `info()` and `describe()`. These were used to inspect data types, non-null counts, numerical distributions and basic statistics.

The target distribution was examined using value counts and visualized using a count plot. The distribution showed that the dataset was balanced, with 50% normal and 50% anomalous traffic.

The anomaly categories were also examined and visualized to understand the different types of anomalous traffic represented in the dataset.

## 5. Data Preprocessing

The preprocessing steps included:

### 5.1 Missing values

The dataset and selected features were checked for missing values. The checks returned **0 missing values** in the dataset and selected feature matrix, so missing-value imputation was not required for this run.

### 5.2 Duplicate records

The dataset was checked for duplicate rows. The check returned **0 duplicate records**.

### 5.3 Feature selection and exclusion

The target variable `label` was separated from the predictors. The following types of columns were excluded from the model inputs:

- The target variable (`label`).
- Identifiers such as `flow_id`.
- Source and destination IP addresses (`src_ip` and `dst_ip`).
- The attack-category field (`anomaly_type`).
- Dataset metadata such as `is_synthetic`.
- Attack-specific indicator features, including flags for several attack categories.
- Potentially label-derived scores, including `network_threat_score` and `suspicious_behavior_score`.
- Selected threshold-based or rule-based engineered indicators.

These exclusions were intended to reduce direct target leakage, identifier-based memorization and reliance on attack-specific classification flags.

After exclusions, the feature matrix contained **35 columns before categorical encoding**.

### 5.4 Categorical encoding

The `protocol` feature was categorical. One-Hot Encoding was applied using `pandas.get_dummies()` to convert protocol categories into numerical columns.

After encoding, the feature matrix contained **37 columns**.

### 5.5 Target and feature separation

The target variable `label` was stored separately as `y`, while the selected predictors were stored as `X`. This separation ensured that the model was trained to predict the target using the selected features.

## 6. Training and Testing Split

The data was divided into training and testing subsets using `train_test_split()`.

The configuration was:

| Setting | Value |
|---|---|
| Training proportion | 80% |
| Testing proportion | 20% |
| Random state | 42 |
| Stratification | `stratify=y` |

The resulting data sizes were:

- **Training set:** 8,000 records (4,000 normal and 4,000 anomalous).
- **Testing set:** 2,000 records (1,000 normal and 1,000 anomalous).

Stratified sampling was used to maintain the class distribution in both subsets. The random state was fixed to support reproducibility.

## 7. Baseline XGBoost Model

An XGBoost classifier was trained as the baseline model using the following configuration:

| Parameter | Value |
|---|---:|
| `n_estimators` | 300 |
| `max_depth` | 5 |
| `learning_rate` | 0.05 |
| `subsample` | 0.8 |
| `colsample_bytree` | 0.8 |
| `objective` | `binary:logistic` |
| `eval_metric` | `logloss` |
| `random_state` | 42 |
| `n_jobs` | -1 |

The baseline model was trained on the training set and used to make predictions on the held-out test set.

### 7.1 Baseline evaluation results

| Metric | Result |
|---|---:|
| Accuracy | 0.9995 |
| Precision | 1.0000 |
| Recall | 0.9990 |
| F1-score | 0.9995 |
| ROC-AUC | 1.0000 |

The baseline results indicate very strong classification performance on the selected test set. The baseline confusion matrix and ROC curve were also generated as part of the evaluation.

## 8. Hyperparameter Tuning

Hyperparameter tuning was performed using `RandomizedSearchCV` to explore different combinations of XGBoost parameters. The search was conducted on the training data using **3-fold cross-validation**, with **F1-score** as the selection metric.

The parameter search included:

- `n_estimators`: 200, 300, 400 and 500
- `max_depth`: 3, 4, 5, 6 and 8
- `learning_rate`: 0.01, 0.03, 0.05 and 0.1
- `subsample`: 0.7, 0.8, 0.9 and 1.0
- `colsample_bytree`: 0.7, 0.8, 0.9 and 1.0
- `min_child_weight`: 1, 3 and 5
- `gamma`: 0, 0.1 and 0.3

The search tested 12 parameter combinations, with 3 folds per combination, for a total of 36 fitting runs.

### 8.1 Best hyperparameters obtained

The tuning process selected the following configuration:

| Parameter | Selected value |
|---|---:|
| `subsample` | 1.0 |
| `n_estimators` | 300 |
| `min_child_weight` | 1 |
| `max_depth` | 6 |
| `learning_rate` | 0.03 |
| `gamma` | 0.3 |
| `colsample_bytree` | 0.8 |

The best cross-validation F1-score reported by the search was **0.999123607131105**.

The best estimator from the randomized search was then selected as the tuned model and evaluated on the held-out test set.

## 9. Final Tuned Model Evaluation

The tuned XGBoost model was evaluated using the same held-out test set.

### 9.1 Final performance metrics

| Metric | Score |
|---|---:|
| Accuracy | 1.0000 (100%) |
| Precision | 1.0000 (100%) |
| Recall | 1.0000 (100%) |
| F1-score | 1.0000 (100%) |
| ROC-AUC | 1.0000 (100%) |

### 9.2 Classification report

The classification report showed perfect scores, rounded to two decimal places, for precision, recall and F1-score for both classes.

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Normal Traffic (0) | 1.00 | 1.00 | 1.00 | 1,000 |
| Anomalous Traffic (1) | 1.00 | 1.00 | 1.00 | 1,000 |

The report also showed an accuracy of 1.00 across 2,000 test records, with macro and weighted averages of 1.00.

### 9.3 Confusion matrix

The tuned model's confusion matrix was:

| | Predicted Normal | Predicted Anomaly |
|---|---:|---:|
| Actual Normal | 1,000 | 0 |
| Actual Anomaly | 0 | 1,000 |

The matrix indicates that, on this test split, all 1,000 normal traffic records were classified as normal and all 1,000 anomalous traffic records were classified as anomalous. No false positives or false negatives were observed in this test evaluation.

### 9.4 ROC curve

The ROC curve was plotted for the tuned model. The ROC-AUC score was **1.0000**, indicating perfect separation of the two classes on this test set under the evaluated predictions.

## 10. Feature Importance

Feature importance was extracted from the tuned XGBoost model to examine which features contributed most to its predictions.

The top 20 features were visualized using a horizontal bar chart. The leading features reported by the model were:

| Rank | Feature | Importance |
|---:|---|---:|
| 1 | `fwd_bwd_byte_ratio` | 0.258576 |
| 2 | `fwd_bwd_packet_ratio` | 0.245428 |
| 3 | `idle_mean` | 0.146619 |
| 4 | `active_mean` | 0.073533 |
| 5 | `ttl` | 0.053411 |
| 6 | `inter_arrival_mean` | 0.043519 |
| 7 | `dst_port` | 0.031447 |
| 8 | `bwd_bytes` | 0.012263 |
| 9 | `packet_rate` | 0.012155 |
| 10 | `bwd_packet_rate` | 0.011832 |
| 11 | `bwd_byte_rate` | 0.011727 |
| 12 | `total_bytes` | 0.011258 |
| 13 | `fwd_bytes` | 0.010064 |
| 14 | `bwd_packets` | 0.009729 |
| 15 | `packet_size_mean` | 0.009728 |
| 16 | `duration_s` | 0.009345 |
| 17 | `fwd_packets` | 0.008648 |
| 18 | `log_duration` | 0.006715 |
| 19 | `syn_flag` | 0.006306 |
| 20 | `total_packets` | 0.005717 |

The feature importance results suggest that the forward-to-backward byte and packet ratios, flow idle and active measurements, TTL, inter-arrival measurements and destination port were influential in the trained model.

Feature importance reflects the model's learned predictive use of features and should not be interpreted as proof of causation.

## 11. Saving the Model and Outputs

The project saved the following outputs:

- `xgboost_intrusion_model.pkl` — saved tuned XGBoost model.
- `prepared_network_intrusion_features.csv` — prepared feature dataset.
- `xgboost_evaluation_metrics.csv` — final evaluation metrics.
- `xgboost_confusion_matrix.csv` — final confusion matrix.
- `xgboost_classification_report.txt` — classification report.
- `xgboost_feature_importance.csv` — feature importance values.

These outputs support reuse, reporting and further analysis without necessarily having to repeat the entire training process.

## 12. Discussion

The tuned model achieved perfect test-set results across the reported metrics. Its accuracy, precision, recall, F1-score and ROC-AUC were all 1.0000. The confusion matrix also showed no false positives or false negatives on the 2,000-record test set.

These results are promising for the dataset and experimental setup used. However, perfect scores should be interpreted cautiously. The dataset contains engineered features, including ratios, rates, protocol indicators and other derived measurements. Some retained features may encode patterns closely associated with the target, and the dataset may be synthetic or constructed in a way that makes the classes highly separable.

Therefore, the results alone do not establish that the model will achieve the same performance on real-world network traffic. Additional validation, feature provenance review and evaluation on an independent dataset would be advisable before claiming operational reliability.

## 13. Strengths of the Model

- XGBoost is capable of learning nonlinear relationships and interactions among features.
- The dataset was balanced, supporting straightforward evaluation of both classes.
- The model achieved strong results on the held-out test set.
- Hyperparameter tuning was performed using cross-validation on the training set.
- The project generated multiple evaluation metrics, a confusion matrix, a ROC curve and feature importance analysis.
- The trained model and evaluation outputs were saved for reuse.

## 14. Limitations

- The dataset may not represent the complexity and variability of real-world network traffic.
- Perfect test-set performance can be a sign of unusually separable data or possible leakage and should be investigated.
- Some retained engineered features may encode information that makes classification easier than it would be in a real deployment.
- The experiment evaluates a single train/test split.
- Feature importance does not establish causal relationships.
- Further testing on independent network datasets and real traffic is necessary to assess generalization.

## 15. Recommendations for Further Work

- Review the provenance and construction of all engineered features, especially rates, ratios and protocol indicators, to verify that none directly or indirectly encode the target.
- Test the model on an independent dataset or a time-based split where appropriate.
- Compare the XGBoost model with the Group A Random Forest model using identical data splits, feature sets and evaluation procedures.
- Consider threshold tuning to balance false alarms and missed intrusions in a deployment context.
- Assess model performance across individual attack categories if reliable category labels and an appropriate evaluation setup are available.
- Reassess model performance on real network traffic before operational use.

## 16. Conclusion

This project developed and evaluated an XGBoost classifier for binary network intrusion detection using the `network_intrusion_dataset.csv` dataset. The workflow involved dataset exploration, preprocessing, feature exclusion, categorical encoding, stratified data splitting, baseline training, randomized hyperparameter tuning, final evaluation, feature importance analysis and saving the model outputs.

The tuned XGBoost model achieved **100% accuracy, precision, recall, F1-score and ROC-AUC** on the held-out test set, with a confusion matrix showing 1,000 correctly classified normal records and 1,000 correctly classified anomalous records.

Although these results demonstrate excellent performance on this experiment, further validation on independent and realistic network data, as well as a careful review of engineered features, is necessary before concluding that the model is ready for real-world intrusion detection.
