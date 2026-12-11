import os
import requests
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="MLOps Drift Guard", layout="wide")
st.title("🤖 Self-Healing Drift & Auto-Retrain Guard")

@st.cache_data
def get_health():
    try:
        resp = requests.get(f"{API_URL}/health", timeout=5)
        return resp.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

@st.cache_data
def get_drift_status():
    try:
        resp = requests.get(f"{API_URL}/drift-status", timeout=5)
        return resp.json()
    except Exception as e:
        st.warning(f"Drift check failed: {e}")
        return None

@st.cache_data
def get_history():
    try:
        resp = requests.get(f"{API_URL}/history", timeout=5)
        return resp.json()
    except Exception as e:
        st.warning(f"History fetch failed: {e}")
        return None

col1, col2, col3, col4 = st.columns(4)

health = get_health()
if health:
    with col1:
        st.metric("Active Model", health.get("model_version", "N/A"))
    with col2:
        st.metric("Accuracy", f"{health.get('accuracy', 0):.2%}")
    with col3:
        status = health.get("status", "unknown")
        st.metric("System Status", "✅ Healthy" if status == "healthy" else "⚠️ Drift")
    with col4:
        st.metric("Predictions Logged", health.get("total_predictions", 0))

st.markdown("---")

st.subheader("🎯 Traffic Injection Controls")
col_a, col_b, col_c = st.columns(3)

with col_a:
    if st.button("📤 Send Normal Traffic (25 requests)", key="normal_traffic"):
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i in range(25):
            features = {
                "income": np.random.uniform(20000, 150000),
                "debt_ratio": np.random.uniform(0.1, 0.9),
                "credit_score": np.random.uniform(300, 850),
                "loan_amount": np.random.uniform(5000, 500000),
                "account_age": np.random.uniform(0, 50),
            }
            try:
                resp = requests.post(f"{API_URL}/predict", json={"features": features}, timeout=5)
                resp.raise_for_status()
            except Exception as e:
                st.error(f"Prediction error: {e}")

            progress_bar.progress((i + 1) / 25)
            status_text.text(f"Sent {i + 1}/25 normal requests")

        st.success("✅ Normal traffic injection complete!")
        st.cache_data.clear()

with col_b:
    if st.button("🔴 Inject Drift Attack (25 shifted requests)", key="drift_attack"):
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i in range(25):
            features = {
                "income": np.random.uniform(150000, 300000),
                "debt_ratio": np.random.uniform(0.7, 0.99),
                "credit_score": np.random.uniform(600, 850),
                "loan_amount": np.random.uniform(400000, 1000000),
                "account_age": np.random.uniform(30, 50),
            }
            try:
                resp = requests.post(f"{API_URL}/predict", json={"features": features}, timeout=5)
                resp.raise_for_status()
            except Exception as e:
                st.error(f"Prediction error: {e}")

            progress_bar.progress((i + 1) / 25)
            status_text.text(f"Sent {i + 1}/25 drift requests")

        st.warning("🚨 Drift attack injection complete!")
        st.cache_data.clear()

with col_c:
    if st.button("🔧 Trigger Auto-Retrain & Heal", key="retrain"):
        with st.spinner("🔄 Retraining model..."):
            try:
                resp = requests.post(f"{API_URL}/retrain", timeout=30)
                resp.raise_for_status()
                result = resp.json()
                st.success(f"✅ Retraining complete!\nNew Version: {result.get('new_version')}\nNew Accuracy: {result.get('new_accuracy'):.2%}")
                st.cache_data.clear()
            except Exception as e:
                st.error(f"Retrain failed: {e}")

st.markdown("---")

st.subheader("📊 Drift Detection Dashboard")

drift_status = get_drift_status()
if drift_status:
    p_values = drift_status.get("p_values", {})

    if p_values:
        fig = go.Figure()
        features = list(p_values.keys())
        values = [p_values[f] for f in features]

        threshold = 0.05
        colors = ["red" if v < threshold else "green" for v in values]

        fig.add_trace(go.Bar(
            x=features,
            y=values,
            marker=dict(color=colors),
            text=[f"{v:.4f}" for v in values],
            textposition="auto",
        ))

        fig.add_hline(y=threshold, line_dash="dash", line_color="orange",
                     annotation_text="p-value threshold (0.05)")

        fig.update_layout(
            title="KS-Test p-values by Feature (Lower = More Drift)",
            yaxis_title="p-value",
            xaxis_title="Feature",
            height=400,
        )

        st.plotly_chart(fig, use_container_width=True)

        st.write("**Drift Status:**",
                "🚨 **Drift Detected**" if drift_status.get("drift_detected") else "✅ **No Drift**")

st.markdown("---")

st.subheader("📋 Recent Predictions")

history = get_history()
if history and history.get("recent_predictions"):
    logs_df = pd.DataFrame(history["recent_predictions"])
    if not logs_df.empty:
        st.dataframe(logs_df.tail(10), use_container_width=True)
    else:
        st.info("No predictions logged yet.")
else:
    st.info("No predictions logged yet.")

st.markdown("---")

st.subheader("ℹ️ System Info")
st.write(f"**API URL:** {API_URL}")
st.write(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
