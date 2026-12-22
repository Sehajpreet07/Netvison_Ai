"""
Page 3: Model Training — Train DenseNet121 with transfer learning.

Features:
  - Model architecture display
  - Hyperparameter configuration
  - Training execution with progress
  - Live loss/accuracy curves
  - GPU/CPU status
"""
import streamlit as st
import os
import sys
import time
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

# ─── Page Config ─────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Model Training | NetVision", page_icon="🧠", layout="wide")

from src.ui_theme import load_custom_css
load_custom_css()

st.markdown("""
<div class="page-header">
    <h2>🧠 DenseNet121 Model Training</h2>
    <p>Train the DenseNet121 classifier using transfer learning on flow images</p>
</div>
""", unsafe_allow_html=True)


# ─── Check Prerequisites ────────────────────────────────────────────────────────
images_exist = (
    os.path.exists(config.TRAIN_IMAGE_DIR)
    and os.listdir(config.TRAIN_IMAGE_DIR)
    and any(
        os.path.isdir(os.path.join(config.TRAIN_IMAGE_DIR, d))
        and os.listdir(os.path.join(config.TRAIN_IMAGE_DIR, d))
        for d in os.listdir(config.TRAIN_IMAGE_DIR)
    )
)

if not images_exist:
    st.warning(
        "⚠️ **Training images not found!** Please generate flow images first.\n\n"
        "Go to **🖼️ Visualization** → **Generate New Images**, or run:\n\n"
        "```\npython scripts/prepare_images.py\n```"
    )
    st.stop()


# ─── System Info ─────────────────────────────────────────────────────────────────
st.markdown("### 💻 System Information")

col1, col2, col3, col4 = st.columns(4)

# Check GPU
try:
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
    import tensorflow as tf
    gpus = tf.config.list_physical_devices("GPU")
    gpu_available = len(gpus) > 0
    gpu_name = gpus[0].name if gpu_available else "None"
    tf_version = tf.__version__
except Exception:
    gpu_available = False
    gpu_name = "N/A"
    tf_version = "N/A"

# Count images
train_count = sum(
    len(os.listdir(os.path.join(config.TRAIN_IMAGE_DIR, d)))
    for d in os.listdir(config.TRAIN_IMAGE_DIR)
    if os.path.isdir(os.path.join(config.TRAIN_IMAGE_DIR, d))
)
test_count = sum(
    len(os.listdir(os.path.join(config.TEST_IMAGE_DIR, d)))
    for d in os.listdir(config.TEST_IMAGE_DIR)
    if os.path.isdir(os.path.join(config.TEST_IMAGE_DIR, d))
) if os.path.exists(config.TEST_IMAGE_DIR) else 0

with col1:
    st.metric("TensorFlow", tf_version)
with col2:
    st.metric("GPU", "✅ Available" if gpu_available else "❌ CPU Only")
with col3:
    st.metric("Training Images", f"{train_count:,}")
with col4:
    st.metric("Test Images", f"{test_count:,}")

st.markdown("---")

# ─── Model Architecture ─────────────────────────────────────────────────────────
st.markdown("### 🏗️ DenseNet121 Architecture")

with st.expander("View Model Architecture Details", expanded=True):
    st.markdown("""
    | Layer | Type | Output Shape | Details |
    |-------|------|-------------|---------|
    | Input | Image | (224, 224, 3) | RGB flow images |
    | Base | DenseNet121 | (7, 7, 1024) | Pre-trained on ImageNet, frozen for transfer learning |
    | Pool | GlobalAvgPool2D | (1024,) | Reduces spatial dimensions |
    | BN | BatchNorm | (1024,) | Normalizes activations |
    | FC1 | Dense + ReLU | (256,) | First fully-connected layer |
    | Drop1 | Dropout(0.5) | (256,) | Regularization |
    | FC2 | Dense + ReLU | (128,) | Second fully-connected layer |
    | Drop2 | Dropout(0.3) | (128,) | Regularization |
    | Output | Dense + Softmax | (7,) | 7-class probability distribution |

    **Total Parameters:** ~7.1M (6.9M frozen + ~300K trainable)

    **Key DenseNet Features:**
    - Dense connectivity: Each layer receives inputs from ALL preceding layers
    - Feature reuse: Dramatically reduces parameters vs. ResNet
    - Gradient flow: Direct connections help gradients flow during training
    """)

st.markdown("---")

# ─── Training Configuration ─────────────────────────────────────────────────────
st.markdown("### ⚙️ Training Configuration")

col1, col2, col3 = st.columns(3)

with col1:
    epochs = st.number_input("Epochs", min_value=1, max_value=100, value=config.EPOCHS)
    batch_size = st.selectbox("Batch Size", [8, 16, 32, 64], index=2)

with col2:
    learning_rate = st.select_slider(
        "Learning Rate",
        options=[0.00001, 0.00005, 0.0001, 0.0005, 0.001],
        value=config.LEARNING_RATE,
        format_func=lambda x: f"{x:.5f}",
    )
    fine_tune = st.checkbox("Enable Fine-Tuning", value=False,
                           help="Unfreeze the last layers of DenseNet for fine-tuning")

with col3:
    early_stopping_patience = st.number_input("Early Stopping Patience", 3, 20, 7)
    use_augmentation = st.checkbox("Data Augmentation", value=True)

st.markdown("---")

# ─── Training Execution ─────────────────────────────────────────────────────────
st.markdown("### 🚀 Training")

col1, col2 = st.columns([1, 3])

with col1:
    start_training = st.button("▶️ Start Training", type="primary", use_container_width=True)

    if os.path.exists(config.MODEL_SAVE_PATH):
        st.success("✅ Saved model exists")
        if st.button("🗑️ Delete Saved Model", use_container_width=True):
            os.remove(config.MODEL_SAVE_PATH)
            st.rerun()

with col2:
    if start_training:
        try:
            import tensorflow as tf
            from src.model import build_densenet_model, unfreeze_model
            from src.trainer import (
                create_data_generators,
                compute_weights,
                get_callbacks,
                train_model,
            )

            status_text = st.empty()
            progress_bar = st.progress(0)
            metrics_placeholder = st.empty()
            chart_placeholder = st.empty()

            # Step 1: Build model
            status_text.info("🔧 Building DenseNet121 model...")
            progress_bar.progress(10)

            model = build_densenet_model(
                num_classes=config.NUM_CLASSES,
                learning_rate=learning_rate,
                freeze_base=not fine_tune,
            )

            if fine_tune:
                model = unfreeze_model(model)

            # Step 2: Create generators
            status_text.info("📂 Creating data generators...")
            progress_bar.progress(20)

            train_gen, val_gen = create_data_generators(
                batch_size=batch_size,
            )

            # Step 3: Compute weights
            status_text.info("⚖️ Computing class weights...")
            progress_bar.progress(30)
            class_weights = compute_weights(train_gen)

            # Step 4: Get callbacks
            callbacks = get_callbacks(patience=early_stopping_patience)

            # Step 5: Train
            status_text.info(f"🚀 Training for {epochs} epochs...")
            progress_bar.progress(35)

            history = train_model(
                model, train_gen, val_gen,
                epochs=epochs,
                class_weights=class_weights,
                callbacks=callbacks,
            )

            progress_bar.progress(100)
            status_text.success(
                f"✅ Training complete! "
                f"Best Val Accuracy: **{max(history.get('val_accuracy', [0])):.4f}**"
            )

            # Plot training curves
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=("Loss", "Accuracy"),
            )

            epochs_range = list(range(1, len(history["loss"]) + 1))

            fig.add_trace(
                go.Scatter(x=epochs_range, y=history["loss"], name="Train Loss",
                          line=dict(color="#FF6B6B", width=2)),
                row=1, col=1,
            )
            fig.add_trace(
                go.Scatter(x=epochs_range, y=history["val_loss"], name="Val Loss",
                          line=dict(color="#60A5FA", width=2, dash="dash")),
                row=1, col=1,
            )
            fig.add_trace(
                go.Scatter(x=epochs_range, y=history["accuracy"], name="Train Acc",
                          line=dict(color="#00D4AA", width=2)),
                row=1, col=2,
            )
            fig.add_trace(
                go.Scatter(x=epochs_range, y=history["val_accuracy"], name="Val Acc",
                          line=dict(color="#FBBF24", width=2, dash="dash")),
                row=1, col=2,
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e0e0e0"),
                height=400,
            )
            chart_placeholder.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"❌ Training failed: {e}")
            st.exception(e)

    else:
        # Show existing training history if available
        from src.trainer import load_training_history
        history = load_training_history()

        if history:
            st.markdown("#### 📊 Previous Training Results")

            col_a, col_b, col_c, col_d = st.columns(4)
            with col_a:
                st.metric("Final Train Loss", f"{history['loss'][-1]:.4f}")
            with col_b:
                st.metric("Final Val Loss", f"{history['val_loss'][-1]:.4f}")
            with col_c:
                st.metric("Final Train Acc", f"{history['accuracy'][-1]:.4f}")
            with col_d:
                best_val = max(history['val_accuracy'])
                st.metric("Best Val Acc", f"{best_val:.4f}")

            # Plot
            fig = make_subplots(rows=1, cols=2, subplot_titles=("Loss", "Accuracy"))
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
            st.info("No training history found. Click **Start Training** to begin.")
