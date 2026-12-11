import os
import json
from datetime import datetime
from typing import List, Dict, Any
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
from scipy.stats import ks_2samp
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
import mlflow

app = FastAPI(title="MLOps Drift Guard", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "artifacts/model.joblib"
META_PATH = "artifacts/model_meta.json"
REFERENCE_PATH = "artifacts/reference_data.csv"
LOGS_PATH = "artifacts/live_logs.csv"

class PredictionRequest(BaseModel):
    features: Dict[str, float]

class PredictionResponse(BaseModel):
    prediction: int
    probability: List[float]
    timestamp: str

model = None
model_meta = None
reference_data = None

def load_model():
    global model, model_meta, reference_data
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        with open(META_PATH) as f:
            model_meta = json.load(f)
        reference_data = pd.read_csv(REFERENCE_PATH)
    else:
        raise RuntimeError("Model not found. Run train.py first.")

@app.on_event("startup")
async def startup():
    load_model()
    mlflow.set_experiment("credit_risk_model")

@app.get("/health")
async def health():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    total_predictions = 0
    if os.path.exists(LOGS_PATH):
        logs = pd.read_csv(LOGS_PATH)
        total_predictions = len(logs)

    drift_detected = False
    if os.path.exists(LOGS_PATH) and len(pd.read_csv(LOGS_PATH)) > 20:
        try:
            drift_response = detect_drift()
            drift_detected = drift_response.get("drift_detected", False)
        except:
            pass

    return {
        "model_version": model_meta["version"],
        "accuracy": model_meta["accuracy"],
        "f1_score": model_meta["f1"],
        "total_predictions": total_predictions,
        "status": "drift_detected" if drift_detected else "healthy",
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    feature_names = ["income", "debt_ratio", "credit_score", "loan_amount", "account_age"]
    X = np.array([[request.features[name] for name in feature_names]])

    prediction = int(model.predict(X)[0])
    probabilities = model.predict_proba(X)[0].tolist()
    timestamp = datetime.now().isoformat()

    log_entry = {**request.features, "prediction": prediction, "timestamp": timestamp}
    log_df = pd.DataFrame([log_entry])

    if os.path.exists(LOGS_PATH):
        existing = pd.read_csv(LOGS_PATH)
        log_df = pd.concat([existing, log_df], ignore_index=True)

    log_df.to_csv(LOGS_PATH, index=False)

    return PredictionResponse(
        prediction=prediction,
        probability=probabilities,
        timestamp=timestamp,
    )

def detect_drift() -> Dict[str, Any]:
    if not os.path.exists(LOGS_PATH):
        return {"drift_detected": False, "p_values": {}}

    recent_logs = pd.read_csv(LOGS_PATH).tail(50)
    if len(recent_logs) < 10:
        return {"drift_detected": False, "p_values": {}}

    feature_names = ["income", "debt_ratio", "credit_score", "loan_amount", "account_age"]
    p_values = {}
    drift_detected = False

    for feature in feature_names:
        ref_data = reference_data[feature].values
        recent_data = recent_logs[feature].values

        _, p_value = ks_2samp(ref_data, recent_data)
        p_values[feature] = float(p_value)

        if p_value < 0.05:
            drift_detected = True

    return {
        "drift_detected": drift_detected,
        "p_values": p_values,
        "n_recent": len(recent_logs),
    }

@app.get("/drift-status")
async def drift_status():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    return detect_drift()

@app.post("/retrain")
async def retrain():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    combined_data = reference_data.copy()

    if os.path.exists(LOGS_PATH):
        recent_logs = pd.read_csv(LOGS_PATH)
        feature_names = ["income", "debt_ratio", "credit_score", "loan_amount", "account_age"]
        if all(col in recent_logs.columns for col in feature_names):
            recent_features = recent_logs[feature_names].copy()
            recent_features["default"] = np.random.binomial(1, 0.15, len(recent_features))
            combined_data = pd.concat([combined_data, recent_features], ignore_index=True)

    X = combined_data.drop("default", axis=1)
    y = combined_data["default"]

    new_model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    new_model.fit(X, y)

    y_pred = new_model.predict(X[:200])
    new_accuracy = accuracy_score(y[:200], y_pred)
    new_f1 = f1_score(y[:200], y_pred, zero_division=0)

    version_num = int(model_meta["version"][1:]) + 1
    new_version = f"v{version_num}"

    new_meta = {
        "version": new_version,
        "accuracy": float(new_accuracy),
        "f1": float(new_f1),
        "trained_at": datetime.now().isoformat(),
    }

    joblib.dump(new_model, MODEL_PATH)
    with open(META_PATH, "w") as f:
        json.dump(new_meta, f, indent=2)

    with mlflow.start_run():
        mlflow.log_param("version", new_version)
        mlflow.log_metric("accuracy", new_accuracy)
        mlflow.log_metric("f1_score", new_f1)
        mlflow.log_artifact(MODEL_PATH)
        mlflow.log_artifact(META_PATH)

    if os.path.exists(LOGS_PATH):
        os.remove(LOGS_PATH)

    load_model()

    return {
        "status": "retrained",
        "new_version": new_version,
        "new_accuracy": float(new_accuracy),
        "new_f1": float(new_f1),
    }

@app.get("/history")
async def history():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    recent_logs = []
    if os.path.exists(LOGS_PATH):
        logs_df = pd.read_csv(LOGS_PATH).tail(20)
        recent_logs = logs_df.to_dict("records")

    return {
        "model_version": model_meta["version"],
        "recent_predictions": recent_logs,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
