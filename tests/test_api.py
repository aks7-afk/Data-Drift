import os
import sys
import json
import tempfile
import shutil
import pytest
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from api import app, load_model

client = TestClient(app)

@pytest.fixture(scope="session", autouse=True)
def setup_model():
    if not os.path.exists("artifacts/model.joblib"):
        pytest.skip("Model not found. Run train.py first.")

    load_model()
    yield

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "model_version" in data
    assert "accuracy" in data
    assert "f1_score" in data
    assert "total_predictions" in data
    assert "status" in data
    assert data["status"] in ["healthy", "drift_detected"]

def test_predict_endpoint():
    features = {
        "income": 50000,
        "debt_ratio": 0.3,
        "credit_score": 700,
        "loan_amount": 100000,
        "account_age": 10,
    }

    response = client.post("/predict", json={"features": features})
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "probability" in data
    assert "timestamp" in data
    assert data["prediction"] in [0, 1]
    assert len(data["probability"]) == 2
    assert abs(sum(data["probability"]) - 1.0) < 0.01

def test_multiple_predictions():
    for _ in range(10):
        features = {
            "income": np.random.uniform(20000, 150000),
            "debt_ratio": np.random.uniform(0.1, 0.9),
            "credit_score": np.random.uniform(300, 850),
            "loan_amount": np.random.uniform(5000, 500000),
            "account_age": np.random.uniform(0, 50),
        }
        response = client.post("/predict", json={"features": features})
        assert response.status_code == 200

def test_drift_status_endpoint():
    response = client.get("/drift-status")
    assert response.status_code == 200
    data = response.json()
    assert "drift_detected" in data
    assert isinstance(data["drift_detected"], bool)
    assert "p_values" in data
    assert isinstance(data["p_values"], dict)

def test_history_endpoint():
    response = client.get("/history")
    assert response.status_code == 200
    data = response.json()
    assert "model_version" in data
    assert "recent_predictions" in data
    assert isinstance(data["recent_predictions"], list)

def test_retrain_endpoint():
    response = client.post("/retrain")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "retrained"
    assert "new_version" in data
    assert "new_accuracy" in data
    assert "new_f1" in data

def test_drift_detection_with_shifted_data():
    for _ in range(30):
        features = {
            "income": np.random.uniform(150000, 300000),
            "debt_ratio": np.random.uniform(0.7, 0.99),
            "credit_score": np.random.uniform(600, 850),
            "loan_amount": np.random.uniform(400000, 1000000),
            "account_age": np.random.uniform(30, 50),
        }
        client.post("/predict", json={"features": features})

    response = client.get("/drift-status")
    assert response.status_code == 200
    data = response.json()
    assert "p_values" in data
    low_p_count = sum(1 for p in data["p_values"].values() if p < 0.05)
    assert low_p_count > 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
