"""
Train NetVision on real CIC-IDS2017 flows.

Pipeline (same idea as the original project, made fast enough for a laptop CPU):
  1. Load data/raw/training_sample.csv (balanced sample of the real dataset,
     made by scripts/make_training_sample.py).
  2. Clean (inf / NaN rows removed), split 80/20 stratified.
  3. Min-max scale the 77 features to 0..255 (scaler fitted on train only).
  4. Turn every flow into a 9x9x3 image, resized to 224x224 (src/image_converter.py).
  5. DenseNet121 (ImageNet weights, frozen) turns every image into a 1024-value
     feature vector. Because the base is frozen, this is done once and cached.
  6. Train the classification head (BN, Dense 256, Dropout 0.5, Dense 128,
     Dropout 0.3, Dense 8 softmax) with early stopping and class weights.
  7. Join base + head into one model, evaluate on the test split and save:
       models/densenet121_cicids.h5        full model used by the website
       models/training_history.pkl         epoch-wise accuracy / loss
       models/evaluation.json              test metrics, confusion matrix
       models/demo_flows.json              real test flows for the demo
       models/replay_flows.json            random test flows for the live dashboard
       data/processed/scaler.pkl, feature_list.pkl
       assets/samples/<class>.png          one flow image per class
Usage:  python scripts/train_real.py [path/to/densenet121_notop_weights.h5]
"""
import os
import sys
import json
import time
import pickle

import numpy as np
import pandas as pd

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import config  # noqa: E402
from src.image_converter import flow_to_image  # noqa: E402

import cv2  # noqa: E402
import joblib  # noqa: E402
import tensorflow as tf  # noqa: E402
from tensorflow import keras  # noqa: E402
from tensorflow.keras import layers  # noqa: E402
from tensorflow.keras.applications import DenseNet121  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.preprocessing import MinMaxScaler  # noqa: E402
from sklearn.utils.class_weight import compute_class_weight  # noqa: E402
from sklearn.metrics import (accuracy_score, classification_report,  # noqa: E402
                             confusion_matrix, f1_score)

SAMPLE_CSV = os.path.join(BASE, "data", "raw", "training_sample.csv")
CACHE = os.path.join(BASE, "data", "processed", "densenet_features.npz")
WEIGHTS = sys.argv[1] if len(sys.argv) > 1 else "imagenet"
CLASSES = config.CLASS_NAMES
np.random.seed(42)
tf.random.set_seed(42)


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


# 1-2. load, clean, split
features = joblib.load(config.FEATURE_LIST_PATH)
df = pd.read_csv(SAMPLE_CSV, low_memory=False)
df.columns = [c.strip() for c in df.columns]
df = df[features + ["Label"]]
df[features] = df[features].apply(pd.to_numeric, errors="coerce")
df = df.replace([np.inf, -np.inf], np.nan).dropna()
df = df[df["Label"].isin(CLASSES)].reset_index(drop=True)
log(f"clean rows: {len(df)}")
log(df["Label"].value_counts().to_dict())

train_df, test_df = train_test_split(df, test_size=0.2, stratify=df["Label"], random_state=42)
train_df, val_df = train_test_split(train_df, test_size=0.15, stratify=train_df["Label"], random_state=42)

# 3. scale to 0..255
scaler = MinMaxScaler(feature_range=(0, 255))
scaler.fit(train_df[features].values)


def to_uint8(frame):
    x = scaler.transform(frame[features].values)
    return np.clip(x, 0, 255).astype(np.uint8)


def labels(frame):
    return np.array([CLASSES.index(c) for c in frame["Label"]])


# 4-5. images -> DenseNet121 features (cached)
base = DenseNet121(weights=WEIGHTS, include_top=False, input_shape=(224, 224, 3), pooling="avg")
base.trainable = False


def embed(u8):
    out = []
    for i in range(0, len(u8), 64):
        batch = np.stack([flow_to_image(v) for v in u8[i:i + 64]]).astype(np.float32) / 255.0
        out.append(base.predict(batch, verbose=0))
        if (i // 64) % 20 == 0:
            log(f"  embedded {i + len(batch)}/{len(u8)}")
    return np.concatenate(out)


splits = {"train": train_df, "val": val_df, "test": test_df}
if os.path.exists(CACHE):
    z = np.load(CACHE)
    feats = {k: z[k] for k in splits}
    log("loaded cached DenseNet features")
else:
    feats = {}
    for name, frame in splits.items():
        log(f"embedding {name} ({len(frame)} flows)")
        feats[name] = embed(to_uint8(frame))
    np.savez_compressed(CACHE, **feats)

y = {k: labels(v) for k, v in splits.items()}

# 6. classification head
head = keras.Sequential([
    keras.Input(shape=(1024,)),
    layers.BatchNormalization(),
    layers.Dense(config.DENSE_UNITS_1, activation="relu"),
    layers.Dropout(config.DROPOUT_RATE_1),
    layers.Dense(config.DENSE_UNITS_2, activation="relu"),
    layers.Dropout(config.DROPOUT_RATE_2),
    layers.Dense(len(CLASSES), activation="softmax"),
], name="classifier_head")
head.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])

cw = compute_class_weight("balanced", classes=np.unique(y["train"]), y=y["train"])
cw = {int(c): float(min(w, 10.0)) for c, w in zip(np.unique(y["train"]), cw)}
hist = head.fit(
    feats["train"], y["train"],
    validation_data=(feats["val"], y["val"]),
    epochs=config.EPOCHS, batch_size=64, class_weight=cw, verbose=2,
    callbacks=[
        keras.callbacks.EarlyStopping(monitor="val_loss", patience=7, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3),
    ],
)

# 7. full model = DenseNet121 base + head
inp = keras.Input(shape=(224, 224, 3))
out = head(base(inp))
model = keras.Model(inp, out, name="DenseNet121_AttackClassifier")
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
os.makedirs(config.MODEL_DIR, exist_ok=True)
model.save(config.MODEL_SAVE_PATH)
joblib.dump(scaler, config.SCALER_SAVE_PATH)
joblib.dump(features, config.FEATURE_LIST_PATH)
with open(config.HISTORY_SAVE_PATH, "wb") as f:
    pickle.dump({k: [float(v) for v in vals] for k, vals in hist.history.items() if k != "learning_rate"}, f)

# evaluation on the untouched test split
pred = head.predict(feats["test"], verbose=0).argmax(1)
rep = classification_report(y["test"], pred, labels=list(range(len(CLASSES))), target_names=CLASSES,
                            output_dict=True, zero_division=0)
cm = confusion_matrix(y["test"], pred, labels=list(range(len(CLASSES))))
evaluation = {
    "dataset": "CIC-IDS2017 (data/raw/combinenew.csv, 2,830,744 flows), balanced sample",
    "rows_after_cleaning": int(len(df)),
    "split": {k: int(len(v)) for k, v in splits.items()},
    "per_class_counts": {c: {k: int((v["Label"] == c).sum()) for k, v in splits.items()} for c in CLASSES},
    "test_accuracy": round(float(accuracy_score(y["test"], pred)) * 100, 2),
    "macro_f1": round(float(f1_score(y["test"], pred, average="macro")) * 100, 2),
    "weighted_f1": round(float(f1_score(y["test"], pred, average="weighted")) * 100, 2),
    "per_class": {c: {"precision": round(rep[c]["precision"] * 100, 1), "recall": round(rep[c]["recall"] * 100, 1),
                      "f1": round(rep[c]["f1-score"] * 100, 1), "support": int(rep[c]["support"])} for c in CLASSES},
    "confusion_matrix": cm.tolist(),
    "classes": CLASSES,
    "epochs_trained": len(hist.history["loss"]),
    "trained_on": time.strftime("%d %b %Y"),
}
with open(os.path.join(config.MODEL_DIR, "evaluation.json"), "w") as f:
    json.dump(evaluation, f, indent=2)
log(f"TEST accuracy {evaluation['test_accuracy']}%  macro F1 {evaluation['macro_f1']}%")
print(classification_report(y["test"], pred, labels=list(range(len(CLASSES))), target_names=CLASSES, zero_division=0))

# demo flows: real test flows the model classifies correctly (up to 6 per class)
demo = []
test_u8 = None
for c_idx, c in enumerate(CLASSES):
    idx = np.where((y["test"] == c_idx) & (pred == c_idx))[0][:6]
    for i in idx:
        row = test_df.iloc[i]
        demo.append({"label": c, "features": {f: float(row[f]) for f in features}})
with open(os.path.join(config.MODEL_DIR, "demo_flows.json"), "w") as f:
    json.dump(demo, f)

# replay set for the live dashboard: 400 random test flows (right and wrong ones)
ridx = np.random.default_rng(7).choice(len(test_df), size=min(400, len(test_df)), replace=False)
replay = [{"label": test_df.iloc[i]["Label"], "features": {f: float(test_df.iloc[i][f]) for f in features}} for i in ridx]
with open(os.path.join(config.MODEL_DIR, "replay_flows.json"), "w") as f:
    json.dump(replay, f)

# sample image per class
sdir = os.path.join(BASE, "assets", "samples")
os.makedirs(sdir, exist_ok=True)
for c in CLASSES:
    rows = test_df[test_df["Label"] == c]
    if len(rows):
        img = flow_to_image(to_uint8(rows.iloc[[0]])[0])
        cv2.imwrite(os.path.join(sdir, f"{c}.png"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
log("all files saved")
