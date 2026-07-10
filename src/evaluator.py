"""
Evaluator  Model evaluation with metrics, confusion matrix, ROC curves, and Grad-CAM.

Provides comprehensive evaluation tools for the trained DenseNet121 model
including classification reports, interactive confusion matrices, and
attention visualization via Grad-CAM.
"""
import os
import sys
import numpy as np

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import tensorflow as tf
from tensorflow import keras
import cv2
import plotly.graph_objects as go
import plotly.express as px
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_curve,
    auc,
)
from sklearn.preprocessing import label_binarize

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def evaluate_model(model, val_gen) -> dict:
    """
    Evaluate the model on validation data.

    Returns
    -------
    dict with keys: loss, accuracy, y_true, y_pred, y_pred_proba
    """
    print(" Evaluating model...")

    # Get predictions
    y_pred_proba = model.predict(val_gen, verbose=1)
    y_pred = np.argmax(y_pred_proba, axis=1)
    y_true = val_gen.classes

    # Overall metrics
    loss, accuracy = model.evaluate(val_gen, verbose=0)

    results = {
        "loss": loss,
        "accuracy": accuracy,
        "y_true": y_true,
        "y_pred": y_pred,
        "y_pred_proba": y_pred_proba,
    }

    print(f"   Loss:     {loss:.4f}")
    print(f"   Accuracy: {accuracy:.4f}")
    return results


def get_classification_report(y_true, y_pred, as_dict: bool = False):
    """
    Generate classification report.

    Parameters
    ----------
    y_true : array-like
        True labels (integer indices).
    y_pred : array-like
        Predicted labels (integer indices).
    as_dict : bool
        If True, return as dict; otherwise return formatted string.

    Returns
    -------
    str or dict
    """
    report = classification_report(
        y_true,
        y_pred,
        target_names=config.CLASS_NAMES,
        output_dict=as_dict,
        zero_division=0,
    )
    return report


def get_confusion_matrix(y_true, y_pred) -> np.ndarray:
    """Compute confusion matrix."""
    return confusion_matrix(y_true, y_pred)


def plot_confusion_matrix(cm: np.ndarray) -> go.Figure:
    """
    Create an interactive Plotly confusion matrix heatmap.

    Parameters
    ----------
    cm : np.ndarray
        Confusion matrix (num_classes  num_classes).

    Returns
    -------
    plotly.graph_objects.Figure
    """
    # Normalize
    cm_normalized = cm.astype("float") / cm.sum(axis=1, keepdims=True)
    cm_normalized = np.nan_to_num(cm_normalized)

    # Create annotations with both count and percentage
    annotations = []
    for i in range(len(config.CLASS_NAMES)):
        for j in range(len(config.CLASS_NAMES)):
            annotations.append(f"{cm[i][j]}<br>({cm_normalized[i][j]:.1%})")

    annotations = np.array(annotations).reshape(cm.shape)

    fig = go.Figure(
        data=go.Heatmap(
            z=cm_normalized,
            x=config.CLASS_NAMES,
            y=config.CLASS_NAMES,
            text=annotations,
            texttemplate="%{text}",
            textfont={"size": 11},
            colorscale="RdYlBu_r",
            showscale=True,
            colorbar=dict(title="Rate"),
        )
    )

    fig.update_layout(
        title="Confusion Matrix",
        xaxis_title="Predicted Label",
        yaxis_title="True Label",
        width=700,
        height=600,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
    )

    return fig


def plot_roc_curves(y_true, y_pred_proba) -> go.Figure:
    """
    Plot ROC curves (one-vs-rest) with AUC scores.

    Parameters
    ----------
    y_true : array-like
        True labels (integer indices).
    y_pred_proba : np.ndarray
        Predicted probabilities (N, num_classes).

    Returns
    -------
    plotly.graph_objects.Figure
    """
    # Binarize labels
    y_true_bin = label_binarize(y_true, classes=list(range(config.NUM_CLASSES)))

    fig = go.Figure()
    colors = list(config.CLASS_COLORS.values())

    for i, class_name in enumerate(config.CLASS_NAMES):
        if y_true_bin.shape[1] <= i:
            continue

        fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_pred_proba[:, i])
        roc_auc = auc(fpr, tpr)

        fig.add_trace(
            go.Scatter(
                x=fpr,
                y=tpr,
                mode="lines",
                name=f"{class_name} (AUC={roc_auc:.3f})",
                line=dict(color=colors[i % len(colors)], width=2),
            )
        )

    # Diagonal
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Random",
            line=dict(color="gray", width=1, dash="dash"),
        )
    )

    fig.update_layout(
        title="ROC Curves (One-vs-Rest)",
        xaxis_title="False Positive Rate",
        yaxis_title="True Positive Rate",
        width=700,
        height=500,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        legend=dict(x=0.55, y=0.05),
    )

    return fig


def plot_per_class_metrics(report_dict: dict) -> go.Figure:
    """
    Create a grouped bar chart of per-class precision, recall, F1.
    """
    classes = []
    precision = []
    recall = []
    f1 = []

    for cls in config.CLASS_NAMES:
        if cls in report_dict:
            classes.append(cls)
            precision.append(report_dict[cls]["precision"])
            recall.append(report_dict[cls]["recall"])
            f1.append(report_dict[cls]["f1-score"])

    fig = go.Figure()

    fig.add_trace(go.Bar(name="Precision", x=classes, y=precision, marker_color="#60A5FA"))
    fig.add_trace(go.Bar(name="Recall", x=classes, y=recall, marker_color="#34D399"))
    fig.add_trace(go.Bar(name="F1-Score", x=classes, y=f1, marker_color="#FBBF24"))

    fig.update_layout(
        title="Per-Class Performance Metrics",
        xaxis_title="Attack Category",
        yaxis_title="Score",
        barmode="group",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        width=700,
        height=450,
    )

    return fig


def generate_gradcam(model, img_array: np.ndarray, class_idx: int = None) -> np.ndarray:
    """
    Generate Grad-CAM heatmap for a given image.

    Parameters
    ----------
    model : keras.Model
        Trained model.
    img_array : np.ndarray
        Preprocessed image (1, 224, 224, 3), float32 [0, 1].
    class_idx : int, optional
        Target class index. If None, uses predicted class.

    Returns
    -------
    np.ndarray
        Grad-CAM heatmap overlaid on the original image (224, 224, 3), uint8.
    """
    try:
        # Get the base DenseNet model (first layer in Sequential)
        base_model = model.layers[0]

        # Find the last convolutional layer
        last_conv_layer = None
        for layer in reversed(base_model.layers):
            if isinstance(layer, tf.keras.layers.Conv2D):
                last_conv_layer = layer
                break

        if last_conv_layer is None:
            return (img_array[0] * 255).astype(np.uint8)

        # Create gradient model
        grad_model = tf.keras.Model(
            inputs=model.input,
            outputs=[last_conv_layer.output, model.output],
        )

        # Compute gradients
        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            if class_idx is None:
                class_idx = tf.argmax(predictions[0])
            loss = predictions[:, class_idx]

        grads = tape.gradient(loss, conv_outputs)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

        # Weight feature maps
        conv_outputs = conv_outputs[0]
        heatmap = tf.reduce_sum(conv_outputs * pooled_grads, axis=-1)
        heatmap = tf.nn.relu(heatmap)
        heatmap = heatmap / (tf.reduce_max(heatmap) + 1e-8)
        heatmap = heatmap.numpy()

        # Resize heatmap
        heatmap = cv2.resize(heatmap, (224, 224))
        heatmap = np.uint8(255 * heatmap)
        heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

        # Overlay on original image
        original = (img_array[0] * 255).astype(np.uint8)
        original_bgr = cv2.cvtColor(original, cv2.COLOR_RGB2BGR)
        overlay = cv2.addWeighted(original_bgr, 0.6, heatmap_colored, 0.4, 0)
        overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB)

        return overlay

    except Exception as e:
        print(f" Grad-CAM failed: {e}")
        return (img_array[0] * 255).astype(np.uint8)
