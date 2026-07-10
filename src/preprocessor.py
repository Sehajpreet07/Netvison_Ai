"""
Preprocessor  Feature engineering, normalization, and train/test splitting.

Handles:
  - MinMax normalization of features to [0, 255]
  - Stratified sampling to balance classes
  - Train/test split with stratification
  - Saving scaler and feature lists for inference
"""
import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
import joblib
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def normalize_features(df: pd.DataFrame) -> tuple:
    """
    Normalize all feature columns to the [0, 255] range for image conversion.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned DataFrame with features and Label column.

    Returns
    -------
    tuple of (np.ndarray, np.ndarray, MinMaxScaler, list)
        - Normalized feature matrix (N, F) with values in [0, 255]
        - Label array (N,)
        - Fitted MinMaxScaler
        - List of feature column names
    """
    feature_cols = [c for c in df.columns if c != config.LABEL_COLUMN]
    labels = df[config.LABEL_COLUMN].values

    scaler = MinMaxScaler(feature_range=(0, 255))
    features_normalized = scaler.fit_transform(df[feature_cols].values.astype(np.float64))

    # Clip to ensure [0, 255]
    features_normalized = np.clip(features_normalized, 0, 255).astype(np.uint8)

    print(f"* Normalized {len(feature_cols)} features to [0, 255]")
    return features_normalized, labels, scaler, feature_cols


def balance_classes(
    features: np.ndarray,
    labels: np.ndarray,
    max_per_class: int = None,
) -> tuple:
    """
    Balance classes by stratified sampling (undersample majority classes).

    Parameters
    ----------
    features : np.ndarray
        Feature matrix (N, F).
    labels : np.ndarray
        Label array (N,).
    max_per_class : int, optional
        Maximum samples per class. Defaults to config.MAX_SAMPLES_PER_CLASS.

    Returns
    -------
    tuple of (np.ndarray, np.ndarray)
        Balanced feature matrix and label array.
    """
    if max_per_class is None:
        max_per_class = config.MAX_SAMPLES_PER_CLASS

    unique_labels = np.unique(labels)
    sampled_features = []
    sampled_labels = []

    print(f"\n  Balancing classes (max {max_per_class:,} per class):")

    for label in unique_labels:
        mask = labels == label
        class_features = features[mask]
        class_count = len(class_features)

        if class_count > max_per_class:
            indices = np.random.RandomState(config.RANDOM_STATE).choice(
                class_count, max_per_class, replace=False
            )
            class_features = class_features[indices]
            sampled_count = max_per_class
        else:
            sampled_count = class_count

        sampled_features.append(class_features)
        sampled_labels.extend([label] * sampled_count)
        print(f"   {label:.<20s} {class_count:>8,}  {sampled_count:>6,}")

    features_balanced = np.vstack(sampled_features)
    labels_balanced = np.array(sampled_labels)

    # Shuffle
    shuffle_idx = np.random.RandomState(config.RANDOM_STATE).permutation(len(labels_balanced))
    features_balanced = features_balanced[shuffle_idx]
    labels_balanced = labels_balanced[shuffle_idx]

    print(f"   Total: {len(labels_balanced):,} samples")
    return features_balanced, labels_balanced


def split_data(
    features: np.ndarray,
    labels: np.ndarray,
    test_size: float = None,
) -> tuple:
    """
    Stratified train/test split.

    Returns
    -------
    tuple of (X_train, X_test, y_train, y_test)
    """
    if test_size is None:
        test_size = config.TEST_SIZE

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=test_size,
        random_state=config.RANDOM_STATE,
        stratify=labels,
    )

    print(f"\n Train/Test split ({1 - test_size:.0%}/{test_size:.0%}):")
    print(f"   Train: {len(X_train):,} samples")
    print(f"   Test:  {len(X_test):,} samples")
    return X_train, X_test, y_train, y_test


def save_preprocessing_artifacts(scaler, feature_cols: list):
    """Save the scaler and feature list for inference."""
    joblib.dump(scaler, config.SCALER_SAVE_PATH)
    joblib.dump(feature_cols, config.FEATURE_LIST_PATH)
    print(f" Saved scaler to {config.SCALER_SAVE_PATH}")
    print(f" Saved feature list to {config.FEATURE_LIST_PATH}")


def load_preprocessing_artifacts():
    """Load saved scaler and feature list."""
    scaler = joblib.load(config.SCALER_SAVE_PATH)
    feature_cols = joblib.load(config.FEATURE_LIST_PATH)
    return scaler, feature_cols


def preprocess_pipeline(df: pd.DataFrame, max_per_class: int = None) -> dict:
    """
    Full preprocessing pipeline.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned DataFrame.
    max_per_class : int, optional
        Max samples per class for balancing.

    Returns
    -------
    dict with keys:
        X_train, X_test, y_train, y_test, scaler, feature_cols
    """
    # Normalize
    features, labels, scaler, feature_cols = normalize_features(df)

    # Balance
    features_bal, labels_bal = balance_classes(features, labels, max_per_class)

    # Split
    X_train, X_test, y_train, y_test = split_data(features_bal, labels_bal)

    # Save artifacts
    save_preprocessing_artifacts(scaler, feature_cols)

    return {
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "scaler": scaler,
        "feature_cols": feature_cols,
    }
