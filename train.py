import os
import json
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
import joblib
import mlflow

os.makedirs("artifacts", exist_ok=True)
mlflow.set_experiment("credit_risk_model")

np.random.seed(42)
n_samples = 1000

data = {
    "income": np.random.uniform(20000, 150000, n_samples),
    "debt_ratio": np.random.uniform(0.1, 0.9, n_samples),
    "credit_score": np.random.uniform(300, 850, n_samples),
    "loan_amount": np.random.uniform(5000, 500000, n_samples),
    "account_age": np.random.uniform(0, 50, n_samples),
}
default_rate = 0.15
target = np.random.binomial(1, default_rate, n_samples)

df = pd.DataFrame(data)
df["default"] = target

X = df.drop("default", axis=1)
y = df["default"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print(f"Model Accuracy: {accuracy:.4f}")
print(f"Model F1-Score: {f1:.4f}")

joblib.dump(model, "artifacts/model.joblib")
df.to_csv("artifacts/reference_data.csv", index=False)

model_meta = {
    "version": "v1",
    "accuracy": float(accuracy),
    "f1": float(f1),
    "trained_at": datetime.now().isoformat(),
}
with open("artifacts/model_meta.json", "w") as f:
    json.dump(model_meta, f, indent=2)

with mlflow.start_run():
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 10)
    mlflow.log_metric("accuracy", accuracy)
    mlflow.log_metric("f1_score", f1)
    mlflow.log_artifact("artifacts/model.joblib")
    mlflow.log_artifact("artifacts/model_meta.json")

print("Training complete. Model and metadata saved.")
