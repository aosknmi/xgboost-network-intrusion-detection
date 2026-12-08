import streamlit as st
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="XGBoost NIDS Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# ==========================================
# 2. LOAD TRAINED MODEL
# ==========================================

MODEL_PATH = Path("models/xgboost_intrusion_model.pkl")


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


st.title("🛡️ Network Intrusion Detection System")
st.write(
    "An XGBoost-powered application for detecting "
    "normal and anomalous network traffic."
)

if not MODEL_PATH.exists():
    st.error(
        "Model file not found. Check that "
        "xgboost_intrusion_model.pkl is inside the models folder."
    )
    st.stop()

try:
    model = load_model()
except Exception as error:
    st.error(f"Unable to load the model: {error}")
    st.stop()

# Get the exact feature names expected by the model
feature_names = getattr(model, "feature_names_in_", None)


feature_names = getattr(model, "feature_names_in_", None)

if feature_names is None:
    feature_names = model.get_booster().feature_names

if feature_names is None or len(feature_names) == 0:
    st.error("Could not retrieve the model's expected feature names.")
    st.stop()

feature_names = list(feature_names)

# ==========================================
# 3. MODEL INFORMATION
# ==========================================

st.subheader("Model Information")

col1, col2 = st.columns(2)

with col1:
    st.metric("Model Algorithm", "XGBoost")

with col2:
    st.metric("Expected Features", len(feature_names))

st.divider()

# ==========================================
# 4. UPLOAD PREPARED DATASET
# ==========================================

st.subheader("Upload Network Traffic Dataset")

st.info(
    "Upload a prepared CSV file containing the same features "
    "used during model training. The application will remove "
    "a column named 'label' if it is present."
)

uploaded_file = st.file_uploader(
    "Choose a prepared CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        data = pd.read_csv(uploaded_file)

        st.subheader("Dataset Preview")
        st.dataframe(data.head(), use_container_width=True)

        # Remove target column if present
        data = data.drop(columns=["label"], errors="ignore")

        # Check for missing expected features
        missing_features = [
            feature for feature in feature_names
            if feature not in data.columns
        ]

        if missing_features:
            st.error(
                "Your CSV is missing required model features: "
                + ", ".join(missing_features)
            )
            st.stop()

        # Select features in the exact training order
        X = data[feature_names].copy()

        # Ensure all model inputs are numeric
        X = X.apply(pd.to_numeric, errors="coerce")

        if X.isnull().any().any():
            st.error(
                "Some required features contain missing or "
                "non-numeric values. Please check your CSV."
            )
            st.stop()

        if X.empty:
            st.error("The uploaded CSV contains no records.")
            st.stop()

        # ==========================================
        # 5. MAKE PREDICTIONS
        # ==========================================

        predictions = model.predict(X)

        results = data.copy()

        results["Predicted_Class"] = predictions
        results["Prediction"] = [
            "Anomaly" if prediction == 1 else "Normal"
            for prediction in predictions
        ]

        # Calculate probabilities when supported
        if hasattr(model, "predict_proba"):

            probabilities = model.predict_proba(X)
            classes = list(model.classes_)

            if 1 in classes:
                anomaly_index = classes.index(1)

                results["Anomaly_Probability"] = (
                    probabilities[:, anomaly_index] * 100
                ).round(2)

            results["Confidence_Score"] = (
                np.max(probabilities, axis=1) * 100
            ).round(2)

        # ==========================================
        # 6. DASHBOARD SUMMARY
        # ==========================================

        st.divider()
        st.subheader("Prediction Summary")

        total_records = len(predictions)
        normal_count = int(np.sum(predictions == 0))
        anomaly_count = int(np.sum(predictions == 1))

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Records", f"{total_records:,}")
        col2.metric("Normal Traffic", f"{normal_count:,}")
        col3.metric("Anomalies Detected", f"{anomaly_count:,}")

        # ==========================================
        # 7. VISUALIZATION
        # ==========================================

        st.subheader("Traffic Classification")

        chart_data = pd.DataFrame({
            "Traffic Category": ["Normal", "Anomaly"],
            "Number of Records": [normal_count, anomaly_count]
        })

        st.bar_chart(
            chart_data.set_index("Traffic Category")
        )

        # ==========================================
        # 8. PREDICTION RESULTS
        # ==========================================

        st.divider()
        st.subheader("Detailed Prediction Results")

        st.dataframe(
            results,
            use_container_width=True
        )

        # ==========================================
        # 9. DOWNLOAD RESULTS
        # ==========================================

        csv_output = results.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Prediction Results",
            data=csv_output,
            file_name="nids_prediction_results.csv",
            mime="text/csv"
        )

        st.success("Prediction completed successfully!")

    except Exception as error:
        st.error(f"An error occurred while processing the CSV: {error}")

else:
    st.info("Upload a prepared CSV file to begin network traffic analysis.")

# ==========================================
# 10. FEATURE IMPORTANCE
# ==========================================

st.divider()
st.subheader("Model Feature Importance")

IMPORTANCE_PATH = Path(
    "outputs/xgboost_feature_importance.csv"
)

if IMPORTANCE_PATH.exists():

    importance_df = pd.read_csv(IMPORTANCE_PATH)

    importance_df.columns = ["Feature", "Importance"]

    importance_df = importance_df.sort_values(
        by="Importance",
        ascending=False
    )

    st.write("Top 10 features influencing the model:")

    top_features = importance_df.head(10)

    st.bar_chart(
        top_features.set_index("Feature")["Importance"]
    )

    with st.expander("View all 37 features"):
        st.dataframe(
            importance_df,
            use_container_width=True
        )

else:
    st.warning("Feature importance file not found.")

# ==========================================
# 11. MODEL PERFORMANCE METRICS
# ==========================================

st.divider()
st.subheader("Model Performance Evaluation")

METRICS_PATH = Path(
    "outputs/xgboost_evaluation_metrics.csv"
)

if METRICS_PATH.exists():

    metrics_df = pd.read_csv(METRICS_PATH)

    cols = st.columns(len(metrics_df))

    for col, (_, row) in zip(cols, metrics_df.iterrows()):

        score = float(row["Score"])

        with col:
            st.metric(
                label=row["Metric"],
                value=f"{score * 100:.2f}%"
            )

else:
    st.warning("Evaluation metrics file not found.")

# ==========================================
# 13. CONFUSION MATRIX
# ==========================================

st.divider()
st.subheader("Confusion Matrix")

CONFUSION_PATH = Path(
    "outputs/xgboost_confusion_matrix.csv"
)

if CONFUSION_PATH.exists():

    cm_df = pd.read_csv(CONFUSION_PATH, index_col=0)

    cm_df.index.name = "Actual Class"

    st.write("Actual versus predicted classifications:")

    st.dataframe(
        cm_df,
        use_container_width=True
    )

    st.write("Confusion Matrix Visualization")

    st.bar_chart(cm_df)

else:
    st.warning("Confusion matrix file not found.")

# ==========================================
# 14. FOOTER
# ==========================================

st.divider()

st.caption(
    "XGBoost Network Intrusion Detection System"
)