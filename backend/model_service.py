"""
Real model inference for the website.

Loads the trained DenseNet121 model (models/densenet121_cicids.h5), the
MinMax scaler and the feature list once, then turns raw flow features into
a 9x9x3 image and classifies it. Used by /api/predict, /api/predict/upload
and /api/explain.

If TensorFlow or the model file is missing, `status()` says why and the
routes return that message instead of made-up results.
"""
import base64
import json
import os
import sys
import threading

import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

import config  # noqa: E402
from src.image_converter import flow_to_image  # noqa: E402

DEMO_PATH = os.path.join(config.MODEL_DIR, "demo_flows.json")
EVAL_PATH = os.path.join(config.MODEL_DIR, "evaluation.json")
REPLAY_PATH = os.path.join(config.MODEL_DIR, "replay_flows.json")
CLASSES = config.CLASS_NAMES

_lock = threading.Lock()
_state = {"model": None, "scaler": None, "features": None, "error": None, "loaded": False}


def _load():
    if _state["loaded"]:
        return
    with _lock:
        if _state["loaded"]:
            return
        try:
            import joblib
            os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
            import tensorflow as tf
            if not os.path.exists(config.MODEL_SAVE_PATH):
                raise FileNotFoundError(f"Model file not found: {config.MODEL_SAVE_PATH}")
            _state["model"] = tf.keras.models.load_model(config.MODEL_SAVE_PATH, compile=False)
            _state["scaler"] = joblib.load(config.SCALER_SAVE_PATH)
            _state["features"] = list(joblib.load(config.FEATURE_LIST_PATH))
        except Exception as e:  # noqa: BLE001
            _state["error"] = f"{type(e).__name__}: {e}"
        _state["loaded"] = True


def status() -> dict:
    _load()
    return {"ready": _state["model"] is not None, "error": _state["error"],
            "features": len(_state["features"] or []), "classes": CLASSES}


def feature_names() -> list:
    # Does not wait for TensorFlow: the feature list is a small file.
    if _state["features"]:
        return _state["features"]
    import joblib
    return list(joblib.load(config.FEATURE_LIST_PATH))


def _matrix(rows: list) -> np.ndarray:
    """rows: list of {feature: value}. Missing / bad values become 0."""
    names = _state["features"]
    x = np.zeros((len(rows), len(names)), dtype=np.float64)
    for r, row in enumerate(rows):
        for c, name in enumerate(names):
            try:
                v = float(row.get(name, 0) or 0)
                x[r, c] = v if np.isfinite(v) else 0.0
            except (TypeError, ValueError):
                x[r, c] = 0.0
    return x


def _scale(x: np.ndarray) -> np.ndarray:
    return np.clip(_state["scaler"].transform(x), 0, 255).astype(np.uint8)


def _png_b64(img: np.ndarray, size: int = 270) -> str:
    big = cv2.resize(img, (size, size), interpolation=cv2.INTER_NEAREST)
    ok, buf = cv2.imencode(".png", cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


def _raw_grid(u8: np.ndarray) -> np.ndarray:
    """The 9x9x3 image before resizing (same layout as flow_to_image)."""
    padded = np.zeros(81, dtype=np.uint8)
    padded[: min(81, len(u8))] = u8[:81]
    per = 27
    grid = np.zeros((9, 9, 3), dtype=np.uint8)
    for ch in range(3):
        vals = padded[ch * per:(ch + 1) * per]
        flat = np.zeros(81, dtype=np.uint8)
        flat[:per] = vals
        grid[:, :, ch] = flat.reshape(9, 9)
    return grid


def predict_rows(rows: list, with_images: bool = False, batch_size: int = 32) -> list:
    _load()
    if _state["model"] is None:
        raise RuntimeError(_state["error"] or "Model not loaded")
    u8 = _scale(_matrix(rows))
    out = []
    for i in range(0, len(u8), batch_size):
        chunk = u8[i:i + batch_size]
        imgs = np.stack([flow_to_image(v) for v in chunk]).astype(np.float32) / 255.0
        probs = _state["model"].predict(imgs, verbose=0)
        for j, p in enumerate(probs):
            k = int(np.argmax(p))
            item = {
                "predicted_class": CLASSES[k],
                "confidence": float(p[k]),
                "probabilities": {c: float(p[n]) for n, c in enumerate(CLASSES)},
            }
            if with_images:
                item["image"] = _png_b64(flow_to_image(chunk[j]))
                item["grid"] = _raw_grid(chunk[j]).tolist()
                item["scaled"] = chunk[j].astype(int).tolist()
            out.append(item)
    return out


def demo_flows() -> list:
    if not os.path.exists(DEMO_PATH):
        return []
    with open(DEMO_PATH, encoding="utf-8") as f:
        return json.load(f)


def evaluation() -> dict:
    if not os.path.exists(EVAL_PATH):
        return {}
    with open(EVAL_PATH, encoding="utf-8") as f:
        return json.load(f)


_replay_cache = {}


def replay_flows() -> list:
    """Random real test flows (correct and incorrect ones) for the live dashboard replay."""
    if "rows" not in _replay_cache:
        rows = []
        if os.path.exists(REPLAY_PATH):
            with open(REPLAY_PATH, encoding="utf-8") as f:
                rows = json.load(f)
        _replay_cache["rows"] = rows
    return _replay_cache["rows"]
