# Network Intrusion Detection System Using XGBoost

## Project Overview

This project focuses on developing a Network Intrusion Detection System (NIDS) using the XGBoost machine learning algorithm.

A Network Intrusion Detection System monitors network traffic to identify suspicious activities, potential attacks, and abnormal network behaviour.

Our team developed a machine learning classification model to distinguish between normal network traffic and anomalous traffic.

## Project Objectives

- Develop a machine learning model using XGBoost.
- Identify normal and anomalous network traffic.
- Prepare and process network intrusion data.
- Train and evaluate the classification model.
- Build an interactive web application for making predictions.
- Demonstrate how machine learning can support network security monitoring.

## Algorithm Used

**XGBoost (Extreme Gradient Boosting)**

XGBoost is an ensemble machine learning algorithm based on gradient-boosted decision trees. It combines multiple decision trees to improve classification performance.

## Dataset Information

- **Dataset:** `network_intrusion_dataset.csv`
- **Total records:** 10,000
- **Total columns:** 83
- **Target variable:** `label`
- **Selected model features:** 37
- **Classification type:** Binary classification

The two classes are:

- Normal
- Anomaly

## Model Development

The project involved data preparation, feature selection, model training, hyperparameter tuning, and model evaluation.

The dataset was divided into training and testing sets using an 80:20 stratified split.

| Dataset | Records |
|---|---:|
| Training set | 8,000 |
| Testing set | 2,000 |

### Best Model Parameters

```python
{
    "subsample": 1.0,
    "n_estimators": 300,
    "min_child_weight": 1,
    "max_depth": 6,
    "learning_rate": 0.03,
    "gamma": 0.3,
    "colsample_bytree": 0.8
}
```

## Model Evaluation

The tuned XGBoost model achieved the following results on the held-out test set:

| Metric | Score |
|---|---:|
| Accuracy | 100% |
| Precision | 100% |
| Recall | 100% |
| F1-score | 100% |
| ROC-AUC | 100% |

### Confusion Matrix

| Actual / Predicted | Normal | Anomaly |
|---|---:|---:|
| Normal | 1,000 | 0 |
| Anomaly | 0 | 1,000 |

### Five-Fold Cross-Validation Results

| Metric | Mean Score |
|---|---:|
| Accuracy | 99.89% |
| Precision | 100% |
| Recall | 99.78% |
| F1-score | 99.89% |
| ROC-AUC | 100% (rounded) |

**Note:** These results describe performance on the dataset and validation procedures used in this project. Independent external validation is necessary before concluding that the model will perform equally well on real-world network traffic.

## Technologies Used

- Python
- XGBoost
- Pandas
- NumPy
- Scikit-learn
- Streamlit
- Matplotlib
- Joblib
- Git and GitHub

## Project Structure

```text
xgboost-network-intrusion-detection/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── models/
│   └── xgboost_intrusion_model.pkl
│
├── data/
│   ├── network_intrusion_dataset.csv
│   └── prepared_network_intrusion_features.csv
│
├── reports/
│   ├── XGBoost_Report.md
│   └── XGBoost_Audit_Report.md
│
├── notebooks/
│   └── XGBoost_Intrusion_Detection.ipynb
│
└── outputs/
    ├── xgboost_feature_importance.csv
    ├── xgboost_evaluation_metrics.csv
    ├── xgboost_confusion_matrix.csv
    └── xgboost_classification_report.txt
```

## Running the Application Locally

### 1. Clone the Repository

```bash
git clone https://github.com/aosknmi/xgboost-network-intrusion-detection.git
```

### 2. Navigate to the Project Directory

```bash
cd xgboost-network-intrusion-detection
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Application

```bash
streamlit run app.py
```

## Application Features

The Streamlit application provides the following functionalities:

- Upload prepared network intrusion data in CSV format.
- Classify network records as normal or anomalous.
- Display the total number of predictions.
- Summarise normal and anomalous traffic.
- Display prediction confidence scores.
- Visualise model feature importance.
- Display saved model evaluation metrics.
- Display the confusion matrix.
- Download prediction results as a CSV file.

**Input requirement:** The application currently expects prepared numerical data containing the 37 features used during model training. It does not directly process raw packet captures.

## Live Application

[Open the deployed Streamlit application](https://xgboost-network-intrusion-detection.streamlit.app/)

## GitHub Repository

[View the project repository](https://github.com/aosknmi/xgboost-network-intrusion-detection)

## Project Team

This project was collaboratively developed as part of a team-based machine learning project.

The team worked together on dataset preparation, exploratory data analysis, XGBoost model development, model evaluation, and application deployment.

## Conclusion

This project demonstrates how the XGBoost machine learning algorithm can be applied to network intrusion detection.

By classifying network traffic into normal and anomalous categories, the developed system provides a practical demonstration of machine learning in cybersecurity.

The project also demonstrates the use of Streamlit to build an interactive application for presenting machine learning predictions.