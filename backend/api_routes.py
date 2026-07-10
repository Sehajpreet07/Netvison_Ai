from fastapi import APIRouter, UploadFile, File
from backend.mock_data import mock_generator
import random
import pandas as pd
import asyncio
router = APIRouter()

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
async def predict_flow(data: dict):
    """
    Simulates predicting an attack based on provided features.
    In a real scenario, this would call the actual DenseNet model.
    """
    features = data.get("features", {})
    
    # We will simulate a prediction. 
    # If the user clicks one of the "preset" buttons on the frontend,
    # we can pass a 'preset' key to force a specific outcome for demonstration.
    preset = data.get("preset", None)
    
    classes = [
        "Benign", "DoS", "DDoS", "PortScan", 
        "Brute Force", "Web Attack", "Botnet", "Infiltration"
    ]
    
    if preset == "benign":
        predicted_class = "Benign"
    elif preset == "dos":
        predicted_class = "DoS"
    elif preset == "portscan":
        predicted_class = "PortScan"
    elif preset == "bruteforce":
        predicted_class = "Brute Force"
    else:
        # Default random for manual arbitrary inputs
        predicted_class = random.choice(classes)
        
    # Generate random probabilities heavily skewed toward the predicted class
    probabilities = {}
    remaining_prob = 1.0
    
    confidence = random.uniform(0.85, 0.99)
    probabilities[predicted_class] = confidence
    remaining_prob -= confidence
    
    other_classes = [c for c in classes if c != predicted_class]
    for i, c in enumerate(other_classes):
        if i == len(other_classes) - 1:
            probabilities[c] = remaining_prob
        else:
            prob = random.uniform(0, remaining_prob)
            probabilities[c] = prob
            remaining_prob -= prob
            
    return {
        "predicted_class": predicted_class,
        "confidence": confidence,
        "probabilities": probabilities,
        "status": "success"
    }

@router.post("/predict/upload")
async def predict_upload(file: UploadFile = File(...)):
    """
    Accepts a CSV file, parses it via Pandas, and simulates a batch prediction.
    Returns a statistical summary of the detected attacks.
    """
    try:
        content = await file.read()
        import io
        df = pd.read_csv(io.BytesIO(content))
        total_rows = len(df)
        
        # Simulate processing time depending on file size (cap at 3 seconds)
        import time
        await asyncio.sleep(min(3, total_rows / 10000.0))
        
        # Simulate batch prediction results
        # Assuming typical dataset distribution
        benign_count = int(total_rows * random.uniform(0.70, 0.85))
        attack_count = total_rows - benign_count
        
        attack_types = ["DoS", "DDoS", "PortScan", "Brute Force", "Web Attack", "Botnet"]
        distribution = {}
        
        remaining_attacks = attack_count
        for i, atype in enumerate(attack_types):
            if i == len(attack_types) - 1:
                distribution[atype] = remaining_attacks
            else:
                dist = int(remaining_attacks * random.uniform(0.1, 0.4))
                distribution[atype] = dist
                remaining_attacks -= dist
                
        # Remove 0 counts
        distribution = {k: v for k, v in distribution.items() if v > 0}
        
        return {
            "status": "success",
            "filename": file.filename,
            "total_flows": total_rows,
            "benign_flows": benign_count,
            "malicious_flows": attack_count,
            "threat_distribution": distribution
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
