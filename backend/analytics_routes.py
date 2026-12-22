"""
Analytics API: serves real project artefacts (generated flow images,
training history, model configuration) for the Analytics page.

These endpoints read files from the project folder; they do not use the
mock data generator.
"""
import json
import os
import pickle

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE_DIR = os.path.join(BASE_DIR, "data", "images")
HISTORY_PATH = os.path.join(BASE_DIR, "models", "training_history.pkl")
FEATURE_LIST_PATH = os.path.join(BASE_DIR, "data", "processed", "feature_list.pkl")
EVAL_PATH = os.path.join(BASE_DIR, "models", "evaluation.json")
SAMPLE_DIR = os.path.join(BASE_DIR, "assets", "samples")

CLASS_NAMES = ["Benign", "DoS", "DDoS", "PortScan", "Brute Force", "Web Attack", "Botnet", "Infiltration"]



def _eval() -> dict:
    if not os.path.exists(EVAL_PATH):
        return {}
    with open(EVAL_PATH, encoding="utf-8") as f:
        return json.load(f)


def _data_note(ev: dict) -> str:
    if ev:
        return (f"Trained on {ev['rows_after_cleaning']:,} real flows sampled from the CIC-IDS2017 dataset "
                f"(data/raw/combinenew.csv). Scores are measured on {ev['split']['test']:,} test flows the model never saw.")
    return "No trained model found. Run make_training_sample.bat, then scripts/train_real.py."


def _count_images(split: str) -> dict:
    counts = {}
    for name in CLASS_NAMES:
        folder = os.path.join(IMAGE_DIR, split, name)
        counts[name] = len([f for f in os.listdir(folder) if f.endswith(".png")]) if os.path.isdir(folder) else 0
    return counts


def _history() -> dict:
    if not os.path.exists(HISTORY_PATH):
        return {}
    with open(HISTORY_PATH, "rb") as f:
        return pickle.load(f)


@router.get("/class-distribution")
async def class_distribution():
    """Number of flows (images) per class in the train and test splits."""
    ev = _eval()
    if ev:
        c = ev["per_class_counts"]
        return [{"name": n, "train": c[n]["train"] + c[n]["val"], "test": c[n]["test"]} for n in CLASS_NAMES]
    train, test = _count_images("train"), _count_images("test")
    return [{"name": n, "train": train[n], "test": test[n]} for n in CLASS_NAMES]


@router.get("/training-history")
async def training_history():
    """Epoch-wise accuracy and loss saved by the trainer (models/training_history.pkl)."""
    h = _history()
    epochs = len(h.get("accuracy", []))
    return [
        {
            "epoch": i + 1,
            "accuracy": round(h["accuracy"][i] * 100, 2),
            "val_accuracy": round(h["val_accuracy"][i] * 100, 2),
            "loss": round(h["loss"][i], 4),
            "val_loss": round(h["val_loss"][i], 4),
        }
        for i in range(epochs)
    ]


@router.get("/overview")
async def overview():
    """Headline numbers for the analytics page."""
    ev = _eval()
    if ev:
        c = ev["per_class_counts"]
        train = {n: c[n]["train"] + c[n]["val"] for n in CLASS_NAMES}
        test = {n: c[n]["test"] for n in CLASS_NAMES}
    else:
        train, test = _count_images("train"), _count_images("test")
    h = _history()
    features = 78
    if os.path.exists(FEATURE_LIST_PATH):
        with open(FEATURE_LIST_PATH, "rb") as f:
            features = len(pickle.load(f))
    return {
        "images_total": sum(train.values()) + sum(test.values()),
        "images_train": sum(train.values()),
        "images_test": sum(test.values()),
        "classes_total": len(CLASS_NAMES),
        "classes_with_data": sum(1 for n in CLASS_NAMES if train[n] + test[n] > 0),
        "features": features,
        "epochs_trained": len(h.get("accuracy", [])),
        "best_val_accuracy": round(max(h.get("val_accuracy", [0])) * 100, 2),
        "chance_level": round(100 / len(CLASS_NAMES), 2),
        "test_accuracy": ev.get("test_accuracy"),
        "macro_f1": ev.get("macro_f1"),
        "weighted_f1": ev.get("weighted_f1"),
        "trained_on": ev.get("trained_on"),
        "data_source_note": _data_note(ev),
    }


@router.get("/evaluation")
async def evaluation():
    """Test-set metrics: per-class precision / recall / F1 and the confusion matrix."""
    return _eval()


@router.get("/samples")
async def samples():
    """One generated flow image per class (classes without images are skipped)."""
    out = []
    for name in CLASS_NAMES:
        folder = os.path.join(IMAGE_DIR, "train", name)
        if os.path.exists(os.path.join(SAMPLE_DIR, f"{name}.png")) or (
                os.path.isdir(folder) and any(f.endswith(".png") for f in os.listdir(folder))):
            out.append({"name": name, "url": f"/api/analytics/sample/{name}"})
    return out


@router.get("/sample/{name}")
async def sample_image(name: str):
    if name not in CLASS_NAMES:
        raise HTTPException(status_code=404, detail="Unknown class")
    real = os.path.join(SAMPLE_DIR, f"{name}.png")
    if os.path.exists(real):
        return FileResponse(real, media_type="image/png")
    folder = os.path.join(IMAGE_DIR, "train", name)
    files = sorted(f for f in os.listdir(folder) if f.endswith(".png")) if os.path.isdir(folder) else []
    if not files:
        raise HTTPException(status_code=404, detail="No images for this class")
    return FileResponse(os.path.join(folder, files[0]), media_type="image/png")


@router.get("/model")
async def model_summary():
    """DenseNet121 classifier layers with output shapes and parameter counts."""
    layers = [
        {"layer": "Input", "output": "224 × 224 × 3", "params": 0, "trainable": False},
        {"layer": "DenseNet121 (ImageNet, frozen)", "output": "7 × 7 × 1024", "params": 7037504, "trainable": False},
        {"layer": "GlobalAveragePooling2D", "output": "1024", "params": 0, "trainable": False},
        {"layer": "BatchNormalization", "output": "1024", "params": 4096, "trainable": True},
        {"layer": "Dense 256, ReLU", "output": "256", "params": 262400, "trainable": True},
        {"layer": "Dropout 0.5", "output": "256", "params": 0, "trainable": False},
        {"layer": "Dense 128, ReLU", "output": "128", "params": 32896, "trainable": True},
        {"layer": "Dropout 0.3", "output": "128", "params": 0, "trainable": False},
        {"layer": "Dense 8, Softmax", "output": "8", "params": 1032, "trainable": True},
    ]
    ev = _eval()
    return {
        "layers": layers,
        "total_params": sum(l["params"] for l in layers),
        "hyperparameters": {
            "optimizer": "Adam", "learning_rate": 0.001 if ev else 0.0001, "batch_size": 64 if ev else 32,
            "max_epochs": 30, "loss": "sparse_categorical_crossentropy" if ev else "categorical_crossentropy",
            "early_stopping_patience": 7, "class_weights": "balanced" if ev else "none",
        },
    }
