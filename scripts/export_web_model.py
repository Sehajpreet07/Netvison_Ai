"""Export the trained model and scaler for the browser version of the dashboard."""
import json
import os
import subprocess
import sys
import tempfile

import joblib
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import tensorflow as tf

import config

OUT_DIR = os.path.join(config.BASE_DIR, "frontend", "public", "model")


def export_model():
    model = tf.keras.models.load_model(config.MODEL_SAVE_PATH, compile=False)
    with tempfile.TemporaryDirectory() as tmp:
        model.export(tmp, verbose=False)
        subprocess.run(
            [sys.executable, "-m", "tf2onnx.convert", "--saved-model", tmp,
             "--output", os.path.join(OUT_DIR, "model.onnx"), "--opset", "17"],
            check=True,
        )


def export_scaler():
    quantile, minmax = [step for _, step in joblib.load(config.SCALER_SAVE_PATH).steps]
    data = {
        "features": list(joblib.load(config.FEATURE_LIST_PATH)),
        "classes": config.CLASS_NAMES,
        "references": quantile.references_.round(8).tolist(),
        "quantiles": quantile.quantiles_.T.tolist(),
        "scale": minmax.scale_.tolist(),
        "min": minmax.min_.tolist(),
    }
    with open(os.path.join(OUT_DIR, "scaler.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))


def export_samples():
    flows = pd.read_csv(config.SAMPLE_FLOWS_PATH)
    flows = flows.groupby(config.LABEL_COLUMN).head(10)
    flows.to_json(os.path.join(OUT_DIR, "samples.json"), orient="records")
    with open(os.path.join(config.MODEL_DIR, "test_metrics.json")) as f:
        metrics = json.load(f)
    with open(os.path.join(OUT_DIR, "metrics.json"), "w") as f:
        json.dump({"accuracy": metrics["accuracy"]}, f)


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    export_model()
    export_scaler()
    export_samples()
