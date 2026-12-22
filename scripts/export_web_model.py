"""
Prepare the static (GitHub Pages) version of the website.

Writes to frontend/public:
  model/model.onnx    the trained DenseNet121, runs in the browser
  model/scaler.json   feature names, class names and scaler values
  api/...             the JSON the backend would return for fixed endpoints
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import joblib  # noqa: E402
import numpy as np  # noqa: E402
import onnx  # noqa: E402
import pandas as pd  # noqa: E402
import tensorflow as tf  # noqa: E402
from onnx import TensorProto, helper, numpy_helper  # noqa: E402

import config  # noqa: E402
from backend import analytics_routes, model_service  # noqa: E402

PUBLIC = os.path.join(BASE, "frontend", "public")
MODEL_PATH = os.path.join(PUBLIC, "model", "model.onnx")
os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)


def write(path, data):
    path = os.path.join(PUBLIC, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))



def halve(path):
    """Store the weights as float16, so the download is half the size."""
    m = onnx.load(path)
    weights, casts = [], []
    for w in m.graph.initializer:
        values = numpy_helper.to_array(w)
        if values.dtype == np.float32 and values.size > 64:
            weights.append(numpy_helper.from_array(values.astype(np.float16), w.name + "_half"))
            casts.append(helper.make_node("Cast", [w.name + "_half"], [w.name], to=TensorProto.FLOAT))
        else:
            weights.append(w)
    nodes = list(m.graph.node)
    del m.graph.node[:], m.graph.initializer[:]
    m.graph.node.extend(casts + nodes)
    m.graph.initializer.extend(weights)
    onnx.save(m, path)


model = tf.keras.models.load_model(config.MODEL_SAVE_PATH, compile=False)
with tempfile.TemporaryDirectory() as tmp:
    model.export(tmp, verbose=False)
    subprocess.run([sys.executable, "-m", "tf2onnx.convert", "--saved-model", tmp, "--opset", "17",
                    "--output", MODEL_PATH], check=True)
halve(MODEL_PATH)

scaler = joblib.load(config.SCALER_SAVE_PATH)
write("model/scaler.json", {
    "features": model_service.feature_names(),
    "classes": config.CLASS_NAMES,
    "scale": scaler.scale_.tolist(),
    "min": scaler.min_.tolist(),
    "model_bytes": os.path.getsize(MODEL_PATH),
})

write("api/features.json", model_service.feature_names())
write("api/demo-flows.json", model_service.demo_flows())
write("api/replay-flows.json", model_service.replay_flows())
for name, route in {
    "overview": analytics_routes.overview,
    "class-distribution": analytics_routes.class_distribution,
    "training-history": analytics_routes.training_history,
    "evaluation": analytics_routes.evaluation,
    "model": analytics_routes.model_summary,
}.items():
    write(f"api/analytics/{name}.json", asyncio.run(route()))

samples = [n for n in config.CLASS_NAMES if os.path.exists(os.path.join(analytics_routes.SAMPLE_DIR, f"{n}.png"))]
write("api/analytics/samples.json", [{"name": n, "url": f"/samples/{n}.png"} for n in samples])
os.makedirs(os.path.join(PUBLIC, "samples"), exist_ok=True)
for n in samples:
    shutil.copy(os.path.join(analytics_routes.SAMPLE_DIR, f"{n}.png"), os.path.join(PUBLIC, "samples"))

names = model_service.feature_names()
rows = model_service.replay_flows()
pd.DataFrame([{**r["features"], "Label": r["label"]} for r in rows], columns=names + ["Label"]).to_csv(
    os.path.join(PUBLIC, "api", "netvision_test_flows.csv"), index=False)
