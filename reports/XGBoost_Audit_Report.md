# XGBoost Network Intrusion Detection Model: Performance and Leakage Audit Report

## 1. Introduction
This report documents the audit checks conducted on Group B's XGBoost model developed to classify network traffic as normal or anomalous. The audit was initiated because the original model achieved 100% performance on the test set, which warranted additional investigation.

The purpose of the audit was to investigate the unusually high performance, check for several common forms of leakage or data overlap, assess the consistency of the results, and examine whether the model depended heavily on a small number of engineered features.

The audit was conducted as diagnostic work alongside the original model development. The audit checks were not intended to artificially reduce performance or replace the original model.

## 2. Dataset and original evaluation overview
- Dataset: `network_intrusion_dataset.csv`
- Number of records: 10,000
- Number of columns: 83
- Target variable: `label`
- Class distribution: 5,000 normal records and 5,000 anomaly records
- Selected input features: 37
- Train/test split: 80/20, stratified, random state 42
- Training records: 8,000
- Test records: 2,000

The original baseline XGBoost model achieved 99.95% accuracy, with 100% precision, 99.90% recall, 99.95% F1-score, and 100% ROC-AUC. The tuned model subsequently achieved 100% on the reported test metrics, with a confusion matrix of [[1000, 0], [0, 1000]].

## 3. Audit methodology and findings

### 3.1 Feature-name screening
A screening exercise searched the selected feature names for terms commonly associated with target or outcome leakage, including label, attack, anomaly, threat, suspicious, malicious, synthetic, target, and class.

**Result:** No selected feature names matched the screening keywords.

**Interpretation:** This preliminary screening did not identify a suspiciously named feature. However, feature names alone cannot establish whether leakage is present; the meaning and construction of the features still need to be assessed.

### 3.2 Exact train/test feature-row overlap
Hash-based comparison was used to check whether identical feature rows occurred in both the training and test sets.

**Result:**
- Exact overlapping feature rows detected: 0
- Training rows: 8,000
- Test rows: 2,000

**Interpretation:** No exact matching feature rows were detected across the train/test split using this check. This does not rule out near-duplicates, related records from the same source session, temporal leakage, or other forms of dependence.

### 3.3 Five-fold cross-validation
The model was assessed with five-fold cross-validation on the training data.

| Metric | Mean | Standard deviation |
|---|---:|---:|
| Accuracy | 0.9989 | 0.0014 |
| Precision | 1.0000 | 0.0000 |
| Recall | 0.9978 | 0.0028 |
| F1-score | 0.9989 | 0.0014 |
| ROC-AUC | 1.0000 | 0.0001 |

**Interpretation:** The model showed consistently very high performance across the five folds. Cross-validation supports the stability of the results within this dataset, but it is not independent validation on a separate dataset or deployment environment.

### 3.4 Mutual information screening
Mutual information was calculated to explore the relationship between selected features and the target variable.

| Feature | Mutual information |
|---|---:|
| fwd_bwd_packet_ratio | 0.491810 |
| fwd_bwd_byte_ratio | 0.450317 |
| inter_arrival_mean | 0.344481 |
| idle_mean | 0.324488 |
| bwd_byte_rate | 0.324392 |
| ttl | 0.310898 |
| dst_port | 0.304966 |
| bwd_bytes | 0.303803 |
| packet_rate | 0.264701 |
| bwd_packet_rate | 0.259636 |
| fwd_packet_rate | 0.259633 |
| packet_size_mean | 0.252377 |
| fwd_packets | 0.236368 |
| bwd_packets | 0.235940 |
| total_bytes | 0.231503 |

**Interpretation:** Several traffic-flow features had relatively strong associations with the target. High mutual information can indicate predictive features, but it is not by itself evidence of leakage. The feature-generation process and dataset provenance remain important.

### 3.5 Feature statistics by class
Four features were examined by target class: `fwd_bwd_packet_ratio`, `fwd_bwd_byte_ratio`, `inter_arrival_mean`, and `idle_mean`.

| Feature | Label 0 mean | Label 0 median | Label 1 mean | Label 1 median |
|---|---:|---:|---:|---:|
| fwd_bwd_packet_ratio | 0.987084 | 0.989750 | 5140.694470 | 317.040300 |
| fwd_bwd_byte_ratio | 1.116490 | 0.990200 | 29,017,740 (approx.) | 689.370250 |
| inter_arrival_mean | 0.965849 | 0.176978 | 9.209750 | 2.958327 |
| idle_mean | 4.995848 | 5.043133 | 15.174852 | 15.023720 |

For the anomaly class, the forward/backward packet and byte ratios displayed particularly extreme values and large variation. The byte-ratio anomaly-class mean was approximately 2.90 × 10^7.

**Interpretation:** The distributions show substantial separation between the classes for these features, particularly the ratio features. This could reflect meaningful traffic characteristics, dataset-generation patterns, zero or very small denominators in ratio calculations, or other construction-related effects. The results warrant scrutiny of feature definitions and data provenance but do not establish leakage.

### 3.6 Ratio-feature distribution review
The distributions of the two ratio features were examined further.

**Forward/backward packet ratio:**
- Normal class: median 0.98975; 99th percentile 1.50; maximum 1.50.
- Anomaly class: median 317.04030; 90th percentile 23,258.9; maximum 79,748.
- Training rows with ratio above 100: 2,075.
- Training rows with ratio above 1,000: 1,542.

**Forward/backward byte ratio:**
- Normal class: median 0.99020; 99th percentile approximately 2.2903; maximum 2.3333.
- Anomaly class: median 689.37025; 90th percentile approximately 3.672 × 10^6; maximum approximately 7.915 × 10^8.
- Training rows with ratio above 100: 2,433.
- Training rows with ratio above 1,000: 1,900.

**Interpretation:** The unusually large ratios in the anomaly class are a notable property of the dataset. It is important to inspect the ratio formulas, denominator handling, and source-data generation process. Extreme ratios could be valid signals, but they could also encode artifacts that may not generalize to other network environments.

### 3.7 Ratio reconstruction and correlation
The ratio features were compared with ratios reconstructed from the underlying forward and backward counts/bytes.

**Results:**
- Correlation between `fwd_bwd_packet_ratio` and reconstructed packet ratio: 1.0
- Correlation between `fwd_bwd_byte_ratio` and reconstructed byte ratio: 1.0
- Correlation between `fwd_bwd_packet_ratio` and target: 0.3015466620
- Correlation between `fwd_bwd_byte_ratio` and target: 0.1600889958

**Interpretation:** The ratio features are fully correlated with the reconstructed calculations in the checks performed, indicating that they are derived/redundant features based on underlying traffic counts or bytes. Redundancy is not inherently leakage. However, the extreme ratio values and formula behaviour should be reviewed.

### 3.8 Ablation test: removal of the two ratio features
The two ratio features (`fwd_bwd_packet_ratio` and `fwd_bwd_byte_ratio`) were removed for a five-fold cross-validation experiment. The same tuned XGBoost parameter configuration was used for this diagnostic experiment.

| Metric | Mean | Standard deviation |
|---|---:|---:|
| Accuracy | 0.9982 | 0.0006 |
| Precision | 0.9993 | 0.0010 |
| Recall | 0.9972 | 0.0018 |
| F1-score | 0.9982 | 0.0006 |
| ROC-AUC | 1.0000 (rounded) | 0.0000 (rounded) |

**Interpretation:** Performance remained extremely high even after the two ratio features were removed. This suggests that the model's strong performance is not solely dependent on those two features. It does not, however, rule out leakage or dataset artifacts in other features.

## 4. Overall audit assessment
The audit checks found:
- No suspiciously named features in the selected feature list, based on the keyword screen.
- No exact matching feature rows detected across the training and test sets in the hash comparison.
- Very high and stable performance in five-fold cross-validation.
- Strong target associations for several traffic features.
- Extremely large forward/backward ratio values in the anomaly class, which deserve investigation.
- The ratio features were exactly reconstructible from the underlying count/byte variables in the checks.
- Performance remained very high after removing both ratio features.

Taken together, these findings provide evidence that the model's performance is consistent within the dataset and not solely driven by the two ratio features. **The audit does not prove that the model is free from data leakage or that it will achieve the same performance in real-world deployment.**

## 5. Limitations
1. The audit was conducted using the same dataset used for model development and evaluation.
2. Cross-validation does not substitute for an independent dataset collected from a different time period, network, or environment.
3. The exact-overlap test does not identify near-duplicates or related traffic records.
4. The feature-name screening was only a preliminary check.
5. The feature-statistics and ratio analyses identify patterns but cannot determine their cause without more information about the dataset's origin and feature-generation process.
6. A broader ablation test removing all engineered features was proposed but has not yet been conducted.
7. No independent external validation or real-world deployment test was performed as part of this audit.

## 6. Recommended next steps
- Verify the dataset's provenance, label-generation procedure, and feature definitions.
- Check for duplicate or closely related flows grouped by host, session, source, time, or capture file, where such identifiers are available.
- If applicable, perform a group-based or time-based split to reduce the risk of related records appearing in both training and test sets.
- Consider testing on a separately sourced dataset or later capture period.
- Optionally run a broader ablation experiment removing all engineered features to assess performance with more basic traffic attributes.
- Report the current results as dataset-based evaluation rather than guaranteed real-world performance.

## 7. Conclusion
The XGBoost network intrusion detection model demonstrated exceptionally high performance across the original test evaluation and five-fold cross-validation. The audit checks did not identify exact train/test row overlap or suspiciously named selected features, and the model retained very high performance after the two forward/backward ratio features were removed.

Nevertheless, the audit identified unusually large ratio values in the anomaly class and did not include independent external validation. The results therefore support a conclusion of strong performance on the dataset examined, but they are not sufficient to claim that data leakage is definitively absent or that the model is ready for production deployment.

**Audit status:** Preliminary audit completed. Additional validation is recommended before making generalization or deployment claims.
