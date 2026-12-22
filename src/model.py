"""
Model  DenseNet121 architecture for network attack classification.

Uses transfer learning from ImageNet pre-trained weights with a custom
classification head for 7-class network attack classification.
"""
import os
import sys
import numpy as np

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import DenseNet121

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def build_densenet_model(
    num_classes: int = None,
    input_shape: tuple = (224, 224, 3),
    learning_rate: float = None,
    freeze_base: bool = True,
) -> keras.Model:
    """
    Build DenseNet121 with transfer learning for attack classification.

    Parameters
    ----------
    num_classes : int
        Number of output classes.
    input_shape : tuple
        Input image shape (H, W, C).
    learning_rate : float
        Adam optimizer learning rate.
    freeze_base : bool
        If True, freeze all base DenseNet layers for transfer learning.

    Returns
    -------
    keras.Model
        Compiled DenseNet121 model.
    """
    if num_classes is None:
        num_classes = config.NUM_CLASSES
    if learning_rate is None:
        learning_rate = config.LEARNING_RATE

    # Load pre-trained DenseNet121 (without top classification layer)
    base_model = DenseNet121(
        weights="imagenet",
        include_top=False,
        input_shape=input_shape,
    )

    # Freeze/unfreeze base layers
    base_model.trainable = not freeze_base

    # Build classification head
    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.BatchNormalization(),
        layers.Dense(config.DENSE_UNITS_1, activation="relu"),
        layers.Dropout(config.DROPOUT_RATE_1),
        layers.Dense(config.DENSE_UNITS_2, activation="relu"),
        layers.Dropout(config.DROPOUT_RATE_2),
        layers.Dense(num_classes, activation="softmax"),
    ], name="DenseNet121_AttackClassifier")

    # Compile
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    return model


def unfreeze_model(model: keras.Model, num_layers: int = None):
    """
    Unfreeze the last N layers of the base model for fine-tuning.

    Parameters
    ----------
    model : keras.Model
        The compiled model.
    num_layers : int
        Number of layers to unfreeze from the end.
    """
    if num_layers is None:
        num_layers = config.FINE_TUNE_LAYERS

    # The base DenseNet is the first layer in the Sequential model
    base = model.layers[0]
    base.trainable = True

    # Freeze all but the last N layers
    for layer in base.layers[:-num_layers]:
        layer.trainable = False

    # Recompile with lower learning rate for fine-tuning
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config.LEARNING_RATE / 10),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    trainable_count = sum(1 for l in base.layers if l.trainable)
    print(f" Unfroze {trainable_count} layers for fine-tuning")
    return model


def get_model_summary(model: keras.Model) -> str:
    """Return model summary as a string."""
    summary_lines = []
    model.summary(print_fn=lambda x: summary_lines.append(x))
    return "\n".join(summary_lines)


def load_saved_model(path: str = None) -> keras.Model:
    """Load a saved model from disk."""
    if path is None:
        path = config.MODEL_SAVE_PATH
    if not os.path.exists(path):
        raise FileNotFoundError(f"No saved model found at {path}")
    model = keras.models.load_model(path)
    print(f"* Loaded model from {path}")
    return model
