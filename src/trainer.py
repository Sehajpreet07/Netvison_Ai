"""
Trainer  Training loop with data augmentation, callbacks, and history logging.

Uses ImageDataGenerator for loading images from class-labeled directories
with real-time augmentation, and trains the DenseNet121 model with
callbacks for early stopping, checkpointing, and LR scheduling.
"""
import os
import sys
import pickle
import numpy as np

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau,
)
from sklearn.utils.class_weight import compute_class_weight

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def create_data_generators(
    train_dir: str = None,
    test_dir: str = None,
    batch_size: int = None,
    target_size: tuple = None,
) -> tuple:
    """
    Create training and validation data generators with augmentation.

    Returns
    -------
    tuple of (train_gen, val_gen)
        Keras DirectoryIterators.
    """
    if train_dir is None:
        train_dir = config.TRAIN_IMAGE_DIR
    if test_dir is None:
        test_dir = config.TEST_IMAGE_DIR
    if batch_size is None:
        batch_size = config.BATCH_SIZE
    if target_size is None:
        target_size = config.IMAGE_TARGET_SIZE

    # Training generator with augmentation
    train_datagen = ImageDataGenerator(
        rescale=1.0 / 255.0,
        rotation_range=15,
        zoom_range=0.1,
        horizontal_flip=True,
        width_shift_range=0.1,
        height_shift_range=0.1,
        fill_mode="nearest",
    )

    # Validation generator (no augmentation, only rescale)
    val_datagen = ImageDataGenerator(rescale=1.0 / 255.0)

    train_gen = train_datagen.flow_from_directory(
        train_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode="categorical",
        classes=config.CLASS_NAMES,
        shuffle=True,
        seed=config.RANDOM_STATE,
    )

    val_gen = val_datagen.flow_from_directory(
        test_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode="categorical",
        classes=config.CLASS_NAMES,
        shuffle=False,
    )

    print(f" Training samples: {train_gen.samples:,}")
    print(f" Validation samples: {val_gen.samples:,}")
    print(f" Classes: {train_gen.class_indices}")

    return train_gen, val_gen


def compute_weights(train_gen) -> dict:
    """
    Compute class weights to handle class imbalance.

    Parameters
    ----------
    train_gen : DirectoryIterator
        Training data generator.

    Returns
    -------
    dict
        {class_index: weight}
    """
    labels = train_gen.classes
    unique_classes = np.unique(labels)

    weights = compute_class_weight(
        class_weight="balanced",
        classes=unique_classes,
        y=labels,
    )

    class_weights = dict(zip(unique_classes, weights))
    print(f"  Class weights: {class_weights}")
    return class_weights


def get_callbacks(
    model_path: str = None,
    patience: int = 7,
) -> list:
    """
    Create training callbacks.

    Returns
    -------
    list of keras Callbacks.
    """
    if model_path is None:
        model_path = config.MODEL_SAVE_PATH

    callbacks = [
        EarlyStopping(
            monitor="val_loss",
            patience=patience,
            restore_best_weights=True,
            verbose=1,
        ),
        ModelCheckpoint(
            filepath=model_path,
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1,
        ),
        ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1,
        ),
    ]

    return callbacks


def train_model(
    model,
    train_gen,
    val_gen,
    epochs: int = None,
    class_weights: dict = None,
    callbacks: list = None,
) -> dict:
    """
    Train the model and return training history.

    Parameters
    ----------
    model : keras.Model
        Compiled model.
    train_gen : DirectoryIterator
        Training data generator.
    val_gen : DirectoryIterator
        Validation data generator.
    epochs : int
        Number of training epochs.
    class_weights : dict
        Class weight dictionary.
    callbacks : list
        List of callbacks.

    Returns
    -------
    dict
        Training history (loss, accuracy per epoch).
    """
    if epochs is None:
        epochs = config.EPOCHS
    if callbacks is None:
        callbacks = get_callbacks()

    print(f"\n Starting training for {epochs} epochs...")
    print(f"   Batch size: {config.BATCH_SIZE}")
    print(f"   Steps per epoch: {train_gen.samples // config.BATCH_SIZE}")

    history = model.fit(
        train_gen,
        epochs=epochs,
        validation_data=val_gen,
        class_weight=class_weights,
        callbacks=callbacks,
        verbose=1,
    )

    # Save history
    history_dict = {
        "accuracy": history.history.get("accuracy", []),
        "val_accuracy": history.history.get("val_accuracy", []),
        "loss": history.history.get("loss", []),
        "val_loss": history.history.get("val_loss", []),
    }

    with open(config.HISTORY_SAVE_PATH, "wb") as f:
        pickle.dump(history_dict, f)
    print(f" Training history saved to {config.HISTORY_SAVE_PATH}")

    return history_dict


def load_training_history(path: str = None) -> dict:
    """Load saved training history."""
    if path is None:
        path = config.HISTORY_SAVE_PATH
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return pickle.load(f)


def run_training_pipeline(model) -> dict:
    """
    Full training pipeline: create generators  compute weights  train.

    Parameters
    ----------
    model : keras.Model
        Compiled model.

    Returns
    -------
    dict
        Training history.
    """
    train_gen, val_gen = create_data_generators()
    class_weights = compute_weights(train_gen)
    callbacks = get_callbacks()
    history = train_model(model, train_gen, val_gen, class_weights=class_weights, callbacks=callbacks)
    return history
