# Self-Healing Drift & Auto-Retrain Guard

A production-ready MLOps platform for real-time model drift detection and automated retraining.

## Features

- **Model Training**: Synthetic credit-risk dataset with scikit-learn RandomForestClassifier
- **FastAPI Backend**: RESTful endpoints for predictions, drift detection, and auto-retraining
- **Streamlit Dashboard**: Interactive web UI with KPIs, traffic injection, and drift visualization
- **Drift Detection**: Kolmogorov-Smirnov statistical test for feature distribution shifts
- **Auto-Retrain**: Automatic model retraining when drift is detected
- **MLflow Integration**: Experiment tracking and artifact logging

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Train Initial Model

```bash
python train.py
```

This generates a synthetic dataset, trains a RandomForestClassifier, and saves:
- `artifacts/model.joblib` - Trained model
- `artifacts/reference_data.csv` - Reference distribution
- `artifacts/model_meta.json` - Model metadata (version, accuracy, F1-score)

### 3. Run Tests

```bash
pytest -v
```

### 4. Start the API

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

### 5. Start the Dashboard

In another terminal:

```bash
streamlit run dashboard.py
```

Dashboard available at: http://localhost:8501

## API Endpoints

- `GET /health` - Model health status and metrics
- `POST /predict` - Make predictions on new data
- `GET /drift-status` - Drift detection results (KS-test p-values)
- `POST /retrain` - Trigger automatic model retraining
- `GET /history` - View prediction history and MLflow runs

## Dashboard Features

- **KPIs**: Active model version, accuracy, system health, prediction count
- **Traffic Controls**:
  - Send normal traffic (25 requests)
  - Inject drift attack (25 shifted requests)
  - Trigger auto-retrain & heal
- **Drift Visualization**: KS-test p-values with 0.05 threshold indicator
- **Prediction Logs**: Recent predictions with timestamps

## Deployment on Render

1. Push this repository to GitHub
2. Connect Render to GitHub repository
3. Create two services:
   - **mlops-api**: `uvicorn api:app --host 0.0.0.0 --port $PORT`
   - **mlops-dashboard**: `streamlit run dashboard.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
4. Set environment variables:
   - Dashboard: `API_URL=<mlops-api-url>`

## Model Versioning

- Initial model: `v1`
- After first retrain: `v2`
- After second retrain: `v3`
- etc.

Each version is logged to MLflow with metrics and artifacts.

## Drift Detection

Drift is detected using Kolmogorov-Smirnov test comparing:
- Reference distribution (from training data)
- Recent prediction data (last 50 predictions)

Threshold: p-value < 0.05 for any feature indicates drift.

## Project Structure

```
.
├── train.py           # Model training script
├── api.py             # FastAPI backend
├── dashboard.py       # Streamlit frontend
├── requirements.txt   # Python dependencies
├── render.yaml        # Render deployment config
├── README.md          # This file
├── .gitignore         # Git ignore rules
├── tests/
│   └── test_api.py    # pytest suite
└── artifacts/
    ├── model.joblib           # Trained model
    ├── reference_data.csv     # Reference distribution
    ├── model_meta.json        # Metadata
    └── live_logs.csv          # Prediction logs (auto-generated)
```

## Testing

Run the full test suite:

```bash
pytest tests/test_api.py -v
```

Tests cover:
- `/health` endpoint
- `/predict` endpoint
- `/drift-status` endpoint
- `/retrain` endpoint
- Drift detection with shifted data
- Prediction logging

## Example Usage

### Make a Prediction

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "features": {
      "income": 50000,
      "debt_ratio": 0.3,
      "credit_score": 700,
      "loan_amount": 100000,
      "account_age": 10
    }
  }'
```

### Check Drift Status

```bash
curl http://localhost:8000/drift-status
```

### Trigger Retraining

```bash
curl -X POST http://localhost:8000/retrain
```

## License

MIT
