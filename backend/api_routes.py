import io
import random
from functools import lru_cache

import numpy as np
import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile

import config
from backend.mock_data import mock_generator

router = APIRouter()

PRESETS = {
    "benign": "Benign",
    "dos": "DoS",
    "portscan": "PortScan",
    "bruteforce": "Brute Force",
}
MAX_UPLOAD_ROWS = 500


@lru_cache(maxsize=1)
def get_predictor():
    """Load the trained model once, on the first request."""
    from src.predictor import AttackPredictor

    return AttackPredictor()

@router.get("/stats")
async def get_stats():
    """Returns overall system statistics."""
    return mock_generator.get_system_stats()

@router.get("/traffic-live")
async def get_live_traffic():
    """Returns a time series of simulated live network traffic."""
    return mock_generator.get_live_traffic()

@router.get("/attack-distribution")
async def get_attack_distribution():
    """Returns the current simulated distribution of attack types."""
    return mock_generator.get_attack_distribution()

@router.get("/attacks-live")
async def get_live_attacks():
    """Returns a stream of live simulated attacks with GeoIP."""
    return mock_generator.get_live_attacks(count=random.randint(1, 3))

@router.post("/predict")
def predict_flow(data: dict):
    """Classify one flow. A preset name uses a held-out CICIDS2017 flow."""
    predictor = get_predictor()
    preset = PRESETS.get(data.get("preset"))
    if preset:
        flows = pd.read_csv(config.SAMPLE_FLOWS_PATH)
        row = flows[flows[config.LABEL_COLUMN] == preset].sample(1).iloc[0]
        vector = row[predictor.feature_cols].to_numpy(dtype=float)
    else:
        given = data.get("features") or {}
        try:
            vector = np.array([float(given.get(c) or 0) for c in predictor.feature_cols])
        except (TypeError, ValueError):
            raise HTTPException(422, "Feature values must be numbers")

    result = predictor.predict_single(vector)
    return {
        "predicted_class": result["predicted_class"],
        "confidence": result["confidence"],
        "probabilities": result["probabilities"],
        "status": "success",
    }


@router.post("/predict/upload")
def predict_upload(file: UploadFile = File(...)):
    """Classify the first rows of an uploaded CSV and summarise the result."""
    try:
        df = pd.read_csv(io.BytesIO(file.file.read()), nrows=MAX_UPLOAD_ROWS)
    except Exception as e:
        raise HTTPException(400, f"Could not read the CSV: {e}")
    df.columns = df.columns.str.strip()
    counts = get_predictor().predict_batch(df)["Predicted_Class"].value_counts()
    benign = int(counts.get("Benign", 0))
    return {
        "status": "success",
        "filename": file.filename,
        "total_flows": len(df),
        "benign_flows": benign,
        "malicious_flows": len(df) - benign,
        "threat_distribution": {k: int(v) for k, v in counts.items() if k != "Benign"},
    }
