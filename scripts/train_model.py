"""
Train the DenseNet121 classifier from the command line.

The frozen DenseNet121 base runs once over every image and only the
classification head is trained, which keeps this practical on a CPU.

Usage:
    python scripts/train_model.py data/raw/CICIDS2017_sample.csv
"""
import os
import sys
import json
import pickle

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from src.data_loader import load_single_csv, clean_data
from src.preprocessor import preprocess_pipeline
from src.image_converter import flow_to_image
from src.model import build_densenet_model

import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight


def extract(base, rows, batch=16):
    """Run the frozen base once and return one pooled vector per flow."""
    pool = tf.keras.layers.GlobalAveragePooling2D()

    @tf.function(input_signature=[tf.TensorSpec((None, 224, 224, 3), tf.float32)])
    def run(x):
        return pool(base(x, training=False))

    out = []
    for i in range(0, len(rows), batch):
        imgs = np.stack([flow_to_image(r) for r in rows[i:i + batch]]).astype("float32") / 255.0
        out.append(run(tf.constant(imgs)).numpy())
        if i % (batch * 40) == 0:
            print(f"  {i}/{len(rows)}", flush=True)
    return np.vstack(out)


def save_samples(data, per_class=40):
    """Write a small set of images and raw test flows for the app pages."""
    from src.image_converter import save_images_batch
    for split, folder in (("train", config.TRAIN_IMAGE_DIR), ("test", config.TEST_IMAGE_DIR)):
        x, y = data[f"X_{split}"], data[f"y_{split}"]
        keep = np.concatenate([np.flatnonzero(y == c)[:per_class] for c in config.CLASS_NAMES])
        save_images_batch(x[keep], y[keep], folder, prefix=f"{split}_")


def main(csv_path):
    tf.keras.utils.set_random_seed(config.RANDOM_STATE)
    df = clean_data(load_single_csv(csv_path))
    rows = df.drop_duplicates().sample(frac=1, random_state=config.RANDOM_STATE)
    rows.groupby(config.LABEL_COLUMN).head(600).to_csv(config.PROCESSED_CSV_PATH, index=False)
    data = preprocess_pipeline(df)
    index = {c: i for i, c in enumerate(config.CLASS_NAMES)}
    y_train = np.array([index[c] for c in data["y_train"]])
    y_test = np.array([index[c] for c in data["y_test"]])

    save_samples(data)
    model = build_densenet_model()
    base = model.layers[0]
    f_train = extract(base, data["X_train"])
    f_test = extract(base, data["X_test"])

    head = tf.keras.Sequential([tf.keras.Input((f_train.shape[1],))] + model.layers[2:])
    head.compile(tf.keras.optimizers.Adam(1e-3), "sparse_categorical_crossentropy", metrics=["accuracy"])
    weights = compute_class_weight("balanced", classes=np.unique(y_train), y=y_train)
    history = head.fit(
        f_train, y_train, validation_split=0.15, epochs=80, batch_size=64, verbose=2,
        class_weight=dict(enumerate(np.minimum(weights, 5))),
        callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=12, restore_best_weights=True)],
    )

    pred = head.predict(f_test, verbose=0).argmax(1)
    print(classification_report(y_test, pred, target_names=config.CLASS_NAMES, digits=3))
    print(confusion_matrix(y_test, pred))
    report = classification_report(y_test, pred, target_names=config.CLASS_NAMES, output_dict=True)
    with open(os.path.join(config.MODEL_DIR, "test_metrics.json"), "w") as f:
        json.dump(report, f, indent=2)
    with open(config.HISTORY_SAVE_PATH, "wb") as f:
        pickle.dump({k: [float(x) for x in v] for k, v in history.history.items()}, f)
    model.save(config.MODEL_SAVE_PATH)


if __name__ == "__main__":
    main(sys.argv[1])
