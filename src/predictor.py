"""
Predictor  Single-sample and batch prediction for network attack classification.

Loads a trained DenseNet121 model, preprocesses raw feature inputs,
converts them to images, and returns class predictions with confidence scores.
"""
import os
import sys
import numpy as np
import cv2
import pandas as pd
import joblib

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import tensorflow as tf

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from src.image_converter import flow_to_image


class AttackPredictor:
    """
    Predictor class for network attack classification.

    Loads the saved model, scaler, and feature list to make predictions
    on raw network flow data.
    """

    def __init__(self, model_path: str = None):
        """
        Initialize the predictor.

        Parameters
        ----------
        model_path : str, optional
            Path to saved model. Defaults to config.MODEL_SAVE_PATH.
        """
        self.model = None
        self.scaler = None
        self.feature_cols = None
        self.model_path = model_path or config.MODEL_SAVE_PATH
        self._load()

    def _load(self):
        """Load model and preprocessing artifacts."""
        # Load model
        if os.path.exists(self.model_path):
            self.model = tf.keras.models.load_model(self.model_path)
            print(f"* Model loaded from {self.model_path}")
        else:
            print(f"[WARNING] No model found at {self.model_path}")

        # Load scaler
        if os.path.exists(config.SCALER_SAVE_PATH):
            self.scaler = joblib.load(config.SCALER_SAVE_PATH)
            print(f"* Scaler loaded from {config.SCALER_SAVE_PATH}")

        # Load feature list
        if os.path.exists(config.FEATURE_LIST_PATH):
            self.feature_cols = joblib.load(config.FEATURE_LIST_PATH)
            print(f"* Feature list loaded ({len(self.feature_cols)} features)")

    def is_ready(self) -> bool:
        """Check if the predictor is ready for inference."""
        return all([self.model is not None, self.scaler is not None, self.feature_cols is not None])

    def preprocess_features(self, features: np.ndarray) -> np.ndarray:
        """
        Normalize raw features using the saved scaler.

        Parameters
        ----------
        features : np.ndarray
            Raw feature values (1, F) or (F,).

        Returns
        -------
        np.ndarray
            Normalized features (uint8, 0255).
        """
        if features.ndim == 1:
            features = features.reshape(1, -1)

        normalized = self.scaler.transform(features)
        normalized = np.clip(normalized, 0, 255).astype(np.uint8)
        return normalized

    def predict_single(self, features: np.ndarray) -> dict:
        """
        Predict attack class for a single flow.

        Parameters
        ----------
        features : np.ndarray
            Raw feature vector (F,) or normalized uint8 vector.

        Returns
        -------
        dict with keys:
            - predicted_class: str
            - confidence: float
            - probabilities: dict {class_name: probability}
            - image: np.ndarray (224, 224, 3)
        """
        if not self.is_ready():
            raise RuntimeError("Predictor not ready. Ensure model, scaler, and feature list are available.")

        # Normalize if needed
        if features.max() > 255 or features.dtype != np.uint8:
            features_norm = self.preprocess_features(features)[0]
        else:
            features_norm = features

        # Convert to image
        img = flow_to_image(features_norm)

        # Prepare for model input (add batch dim, normalize to [0, 1])
        img_input = img.astype(np.float32) / 255.0
        img_input = np.expand_dims(img_input, axis=0)

        # Predict
        proba = self.model.predict(img_input, verbose=0)[0]
        pred_idx = int(np.argmax(proba))
        pred_class = config.CLASS_NAMES[pred_idx]
        confidence = float(proba[pred_idx])

        # All probabilities
        probabilities = {
            config.CLASS_NAMES[i]: float(proba[i])
            for i in range(len(config.CLASS_NAMES))
        }

        return {
            "predicted_class": pred_class,
            "confidence": confidence,
            "probabilities": probabilities,
            "image": img,
        }

    def predict_batch(self, features_df: pd.DataFrame) -> pd.DataFrame:
        """
        Predict attack classes for a batch of flows.

        Parameters
        ----------
        features_df : pd.DataFrame
            DataFrame with feature columns matching the training features.

        Returns
        -------
        pd.DataFrame
            Original DataFrame with added columns: Predicted_Class, Confidence.
        """
        if not self.is_ready():
            raise RuntimeError("Predictor not ready.")

        # Align columns
        missing_cols = set(self.feature_cols) - set(features_df.columns)
        if missing_cols:
            print(f" Missing columns (filling with 0): {missing_cols}")
            for col in missing_cols:
                features_df[col] = 0

        features_array = features_df[self.feature_cols].values.astype(np.float64)

        # Normalize
        features_norm = self.scaler.transform(features_array)
        features_norm = np.clip(features_norm, 0, 255).astype(np.uint8)

        # Convert to images and predict
        predictions = []
        confidences = []

        for i in range(len(features_norm)):
            img = flow_to_image(features_norm[i])
            img_input = img.astype(np.float32) / 255.0
            img_input = np.expand_dims(img_input, axis=0)

            proba = self.model.predict(img_input, verbose=0)[0]
            pred_idx = int(np.argmax(proba))
            predictions.append(config.CLASS_NAMES[pred_idx])
            confidences.append(float(proba[pred_idx]))

        result_df = features_df.copy()
        result_df["Predicted_Class"] = predictions
        result_df["Confidence"] = confidences

        return result_df

    def predict_from_csv(self, csv_path: str) -> pd.DataFrame:
        """Predict from a CSV file."""
        df = pd.read_csv(csv_path)
        df.columns = df.columns.str.strip()
        return self.predict_batch(df)
