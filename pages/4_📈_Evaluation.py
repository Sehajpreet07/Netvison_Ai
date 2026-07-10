"""
Page 4: Model Evaluation — Comprehensive evaluation metrics and visualizations.

Features:
  - Interactive confusion matrix
  - Classification report table
  - ROC curves with AUC scores
  - Per-class performance comparison
  - Grad-CAM attention visualizations
"""
import streamlit as st
import os
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

# ─── Page Config ─────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Evaluation | NetVision", page_icon="📈", layout="wide")

from src.ui_theme import load_custom_css
load_custom_css()

st.markdown("""
<div class="page-header">
    <h2>📈 Model Evaluation</h2>
    <p>Comprehensive performance analysis of the trained DenseNet121 classifier</p>
</div>
""", unsafe_allow_html=True)


# ─── Check Prerequisites ────────────────────────────────────────────────────────
model_exists = os.path.exists(config.MODEL_SAVE_PATH)

if not model_exists:
    st.warning(
        "⚠️ **No trained model found!** Please train the model first.\n\n"
        "Go to **🧠 Model Training** to train DenseNet121."
    )
    st.stop()


# ─── Load Model & Evaluate ──────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_model_cached():
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
    import tensorflow as tf
    return tf.keras.models.load_model(config.MODEL_SAVE_PATH)


@st.cache_data(show_spinner=False)
def run_evaluation():
    """Run full evaluation and cache results."""
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
    from src.trainer import create_data_generators
    from src.evaluator import evaluate_model, get_classification_report, get_confusion_matrix

    model = load_model_cached()
    _, val_gen = create_data_generators()
    results = evaluate_model(model, val_gen)

    # Get classification report as dict
    report = get_classification_report(results["y_true"], results["y_pred"], as_dict=True)
    cm = get_confusion_matrix(results["y_true"], results["y_pred"])

    return results, report, cm


# Evaluate
with st.spinner("🔄 Evaluating model on test data..."):
    try:
        results, report, cm = run_evaluation()
    except Exception as e:
        st.error(f"❌ Evaluation failed: {e}")
        st.exception(e)
        st.stop()


# ─── Overall Metrics ─────────────────────────────────────────────────────────────
st.markdown("### 📊 Overall Performance")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Test Accuracy", f"{results['accuracy']:.4f}")
with col2:
    st.metric("Test Loss", f"{results['loss']:.4f}")
with col3:
    st.metric("Macro F1-Score", f"{report['macro avg']['f1-score']:.4f}")
with col4:
    st.metric("Weighted F1-Score", f"{report['weighted avg']['f1-score']:.4f}")

st.markdown("<br>", unsafe_allow_html=True)

# ─── PDF Report Generation ────────────────────────────────────────────────────────
col_pdf, _ = st.columns([1, 3])
with col_pdf:
    if st.button("📄 Generate Final PDF Report", type="primary", use_container_width=True):
        with st.spinner("Generating PDF..."):
            from src.report_generator import generate_pdf_report
            pdf_path = os.path.join(config.PROCESSED_DATA_DIR, "NetVision_Security_Report.pdf")
            generate_pdf_report(results, report, cm, pdf_path)
            
            with open(pdf_path, "rb") as pdf_file:
                st.download_button(
                    label="📥 Download Security Report (.pdf)",
                    data=pdf_file,
                    file_name="NetVision_Security_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

st.markdown("---")

# ─── Confusion Matrix ───────────────────────────────────────────────────────────
st.markdown("### 🔢 Confusion Matrix")

col1, col2 = st.columns([2, 1])

with col1:
    from src.evaluator import plot_confusion_matrix
    fig_cm = plot_confusion_matrix(cm)
    st.plotly_chart(fig_cm, use_container_width=True)

with col2:
    st.markdown("#### Interpretation")
    st.markdown("""
    - **Diagonal** = Correct predictions (darker = better)
    - **Off-diagonal** = Misclassifications
    - Values show **count** and **(percentage)**
    - Higher diagonal values indicate better per-class performance
    """)

    # Per-class accuracy
    st.markdown("#### Per-Class Accuracy")
    for i, cls in enumerate(config.CLASS_NAMES):
        if i < len(cm):
            total = cm[i].sum()
            correct = cm[i][i] if i < cm.shape[1] else 0
            acc = correct / total if total > 0 else 0
            color = config.CLASS_COLORS.get(cls, "#60A5FA")
            st.markdown(
                f'<span style="color: {color}; font-weight: 600;">{cls}</span>: '
                f'{acc:.1%} ({correct}/{total})',
                unsafe_allow_html=True,
            )

st.markdown("---")

# ─── Classification Report ──────────────────────────────────────────────────────
st.markdown("### 📋 Classification Report")

# Convert to DataFrame
report_data = []
for cls in config.CLASS_NAMES:
    if cls in report:
        report_data.append({
            "Class": cls,
            "Precision": report[cls]["precision"],
            "Recall": report[cls]["recall"],
            "F1-Score": report[cls]["f1-score"],
            "Support": int(report[cls]["support"]),
        })

report_df = pd.DataFrame(report_data)

# Add summary rows
for avg_type in ["macro avg", "weighted avg"]:
    if avg_type in report:
        report_data.append({
            "Class": avg_type.title(),
            "Precision": report[avg_type]["precision"],
            "Recall": report[avg_type]["recall"],
            "F1-Score": report[avg_type]["f1-score"],
            "Support": int(report[avg_type]["support"]),
        })

full_report_df = pd.DataFrame(report_data)

st.dataframe(
    full_report_df.style.format({
        "Precision": "{:.4f}",
        "Recall": "{:.4f}",
        "F1-Score": "{:.4f}",
        "Support": "{:,}",
    }).background_gradient(subset=["Precision", "Recall", "F1-Score"], cmap="RdYlGn"),
    use_container_width=True,
    hide_index=True,
)

st.markdown("---")

# ─── Per-Class Metrics Bar Chart ─────────────────────────────────────────────────
st.markdown("### 📊 Per-Class Performance")

from src.evaluator import plot_per_class_metrics
fig_metrics = plot_per_class_metrics(report)
st.plotly_chart(fig_metrics, use_container_width=True)

st.markdown("---")

# ─── ROC Curves ──────────────────────────────────────────────────────────────────
st.markdown("### 📉 ROC Curves")

from src.evaluator import plot_roc_curves
fig_roc = plot_roc_curves(results["y_true"], results["y_pred_proba"])
st.plotly_chart(fig_roc, use_container_width=True)

st.markdown("---")

# ─── Grad-CAM ───────────────────────────────────────────────────────────────────
st.markdown("### 🔥 Grad-CAM Attention Visualization")

st.info("Grad-CAM highlights the image regions that most influenced the model's prediction.")

if os.path.exists(config.TEST_IMAGE_DIR) and os.listdir(config.TEST_IMAGE_DIR):
    from src.image_converter import load_sample_images
    from src.evaluator import generate_gradcam
    import cv2

    model = load_model_cached()
    samples = load_sample_images(config.TEST_IMAGE_DIR, n_per_class=3)

    if samples:
        selected_class = st.selectbox("Select Attack Class", list(samples.keys()))

        if selected_class in samples:
            cols = st.columns(min(len(samples[selected_class]), 3))

            for idx, (fp, img) in enumerate(samples[selected_class][:3]):
                with cols[idx]:
                    # Prepare for Grad-CAM
                    img_input = img.astype(np.float32) / 255.0
                    img_input = np.expand_dims(img_input, axis=0)

                    gradcam = generate_gradcam(model, img_input)

                    st.markdown(f"**Sample #{idx + 1}**")

                    sub_col1, sub_col2 = st.columns(2)
                    with sub_col1:
                        st.image(img, caption="Original", use_container_width=True)
                    with sub_col2:
                        st.image(gradcam, caption="Grad-CAM", use_container_width=True)
    else:
        st.warning("No test images found for Grad-CAM visualization.")
else:
    st.warning("Test images not available. Generate images first.")

st.markdown("---")

# ─── Training History ────────────────────────────────────────────────────────────
st.markdown("### 📈 Training History")

from src.trainer import load_training_history
from plotly.subplots import make_subplots

history = load_training_history()

if history:
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Loss Over Epochs", "Accuracy Over Epochs"))
    epochs_range = list(range(1, len(history["loss"]) + 1))

    fig.add_trace(
        go.Scatter(x=epochs_range, y=history["loss"], name="Train Loss",
                  line=dict(color="#FF6B6B", width=2)), row=1, col=1)
    fig.add_trace(
        go.Scatter(x=epochs_range, y=history["val_loss"], name="Val Loss",
                  line=dict(color="#60A5FA", width=2, dash="dash")), row=1, col=1)
    fig.add_trace(
        go.Scatter(x=epochs_range, y=history["accuracy"], name="Train Acc",
                  line=dict(color="#00D4AA", width=2)), row=1, col=2)
    fig.add_trace(
        go.Scatter(x=epochs_range, y=history["val_accuracy"], name="Val Acc",
                  line=dict(color="#FBBF24", width=2, dash="dash")), row=1, col=2)

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No training history available.")
