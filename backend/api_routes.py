from fastapi import APIRouter, UploadFile, File
from backend.mock_data import mock_generator
from backend import model_service
import random
import pandas as pd
import asyncio
router = APIRouter()

@router.get("/stats")
async def get_stats():
    """Overall statistics. Traffic counters are simulated; model accuracy is the real test accuracy."""
    stats = mock_generator.get_system_stats()
    ev = model_service.evaluation()
    stats["model_accuracy"] = ev.get("test_accuracy")
    stats["model_accuracy_note"] = (f"Real test accuracy on {ev['split']['test']:,} unseen flows" if ev else "Model not trained yet")
    return stats

@router.get("/traffic-live")
async def get_live_traffic():
    """Returns a time series of simulated live network traffic."""
    return mock_generator.get_live_traffic()

@router.get("/attack-distribution")
async def get_attack_distribution():
    """Returns the current simulated distribution of attack types."""
    return mock_generator.get_attack_distribution()

SEVERITY = {"Benign": "Allowed", "DoS": "Critical", "DDoS": "Critical", "Infiltration": "Critical",
            "Brute Force": "High", "Web Attack": "High", "Botnet": "Medium", "PortScan": "Medium"}


@router.get("/attacks-live")
async def get_live_attacks():
    """
    Live feed. Country and IP are simulated, but when the trained model is
    available every row is a real CIC-IDS2017 test flow classified by
    DenseNet121 right now ("type" = model output, "actual" = true label).
    """
    attacks = mock_generator.get_live_attacks(count=random.randint(1, 2))
    pool = model_service.replay_flows()
    if not pool:
        return attacks
    picks = random.sample(pool, len(attacks))
    try:
        preds = await asyncio.to_thread(model_service.predict_rows, [p["features"] for p in picks])
    except Exception:  # noqa: BLE001
        return attacks
    for a, p, r in zip(attacks, picks, preds):
        a.update({"type": r["predicted_class"], "actual": p["label"], "confidence": round(r["confidence"] * 100, 1),
                  "correct": r["predicted_class"] == p["label"], "severity": SEVERITY[r["predicted_class"]], "real": True})
    return attacks

def _model_error(e):
    return {"status": "error", "message": f"The trained model could not run: {e}. Start the server with start.bat so it uses the project's venv (TensorFlow)."}


@router.get("/model-status")
async def model_status():
    """Whether the trained DenseNet121 model is loaded, and why not if it is not."""
    return await asyncio.to_thread(model_service.status)


@router.get("/features")
async def features():
    """The 77 CIC-IDS2017 flow features the model expects, in order."""
    return model_service.feature_names()


@router.get("/demo-flows")
async def demo_flows():
    """Real flows from the held-out test split (true label included), for the demo."""
    return model_service.demo_flows()


@router.get("/demo-csv")
async def demo_csv():
    """A CSV of 400 random real test flows (with Label), to try the batch upload."""
    import io
    from fastapi.responses import StreamingResponse
    rows = model_service.replay_flows() or model_service.demo_flows()
    names = model_service.feature_names()
    df = pd.DataFrame([{**r["features"], "Label": r["label"]} for r in rows], columns=names + ["Label"])
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=netvision_test_flows.csv"})


@router.post("/predict")
async def predict_flow(data: dict):
    """
    Classify one network flow with the trained DenseNet121 model.
    Body: {"features": {"Flow Duration": 123, ...}}  (missing features count as 0)
    Returns the class, confidence, all class probabilities and the flow image.
    """
    features = data.get("features", {}) or {}
    try:
        res = (await asyncio.to_thread(model_service.predict_rows, [features], True))[0]
    except Exception as e:  # noqa: BLE001
        return _model_error(e)
    return {**res, "status": "success"}


@router.post("/explain")
async def explain_flow(data: dict):
    """Same as /predict but also returns each step (raw, scaled, 9x9 grid) for the demo page."""
    features = data.get("features", {}) or {}
    try:
        res = (await asyncio.to_thread(model_service.predict_rows, [features], True))[0]
    except Exception as e:  # noqa: BLE001
        return _model_error(e)
    names = model_service.feature_names()
    raw = [float(features.get(n, 0) or 0) for n in names]
    return {**res, "features": names, "raw": raw, "status": "success"}


MAX_BATCH = 1000


@router.post("/predict/upload")
async def predict_upload(file: UploadFile = File(...)):
    """
    Classify every flow in an uploaded CIC-IDS2017-style CSV with the trained model.
    Up to the first 1,000 rows are used. If the CSV has a Label column, the
    model's accuracy on the file is reported too.
    """
    import io
    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content), low_memory=False, encoding="latin-1")
        df.columns = [c.strip() for c in df.columns]
        total_rows = len(df)
        df = df.head(MAX_BATCH)
        names = model_service.feature_names()
        missing = [n for n in names if n not in df.columns]
        if len(missing) == len(names):
            return {"status": "error", "message": "None of the CIC-IDS2017 feature columns were found in this CSV."}
        rows = df.reindex(columns=names).to_dict("records")
        preds = await asyncio.to_thread(model_service.predict_rows, rows)
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "message": str(e)}

    from collections import Counter
    counts = Counter(p["predicted_class"] for p in preds)
    benign = counts.get("Benign", 0)
    result = {
        "status": "success",
        "filename": file.filename,
        "total_rows": total_rows,
        "total_flows": len(preds),
        "benign_flows": benign,
        "malicious_flows": len(preds) - benign,
        "threat_distribution": {k: v for k, v in counts.most_common() if k != "Benign"},
        "missing_features": len(missing),
        "rows": [{"row": i + 1, "predicted": p["predicted_class"], "confidence": round(p["confidence"] * 100, 1)}
                 for i, p in enumerate(preds[:200])],
    }
    if "Label" in df.columns:
        from backend.label_map import to_class
        truth = [to_class(v) for v in df["Label"]]
        pairs = [(t, p["predicted_class"]) for t, p in zip(truth, preds) if t]
        if pairs:
            result["labelled"] = len(pairs)
            result["accuracy"] = round(100 * sum(t == p for t, p in pairs) / len(pairs), 2)
            for r, (t, _) in zip(result["rows"], zip(truth, preds)):
                r["actual"] = t
    return result
