"""
Page 7 — System Monitor
Model version, training date, artifact status,
prediction count, and drift monitoring placeholder.
"""

import streamlit as st
import pandas as pd
import numpy as np
import os, sys, json
from datetime import datetime
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.loader import load_metadata, load_shap_importance
from src.ui import apply_page_theme, page_header, section_heading

MODELS_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'Models')

st.set_page_config(page_title="System Monitor", page_icon="⚙️", layout="wide")

apply_page_theme()
page_header("Operational confidence", "System monitor", "Track model health, deployed artifacts, and the production decision policy.", "⚙️")

meta     = load_metadata()
shap_imp = load_shap_importance()

# ── Model Info ────────────────────────────────────────────────────
section_heading("Model information")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Model",             meta.get('model', 'LightGBM Optuna Tuned'))
c2.metric("ROC-AUC",           f"{meta.get('roc_auc', 0.7855):.4f}")
c3.metric("Production Threshold", f"{meta.get('production_threshold', 0.67):.2f}")
c4.metric("Training Rows",     f"{meta.get('train_rows', 246008):,}")

st.markdown("---")

# ── Best Params ───────────────────────────────────────────────────
section_heading("Tuned model configuration")

best_params = meta.get('best_params', {})
if best_params:
    params_df = pd.DataFrame(
        list(best_params.items()),
        columns=['Parameter', 'Value']
    )
    params_df['Value'] = params_df['Value'].apply(lambda x: round(x, 6) if isinstance(x, float) else x)
    st.dataframe(params_df, hide_index=True, use_container_width=True)
else:
    st.info("No best_params found in model_metadata.json")

st.markdown("---")

# ── Full Metrics ──────────────────────────────────────────────────
section_heading("Full model metrics")

metrics = {
    'ROC-AUC'              : meta.get('roc_auc', 'N/A'),
    'Gini Coefficient'     : meta.get('gini', 'N/A'),
    'KS Statistic'         : meta.get('ks_statistic', 'N/A'),
    'PR-AUC'               : meta.get('pr_auc', 'N/A'),
    'F2 Score'             : meta.get('f2_score', 'N/A'),
    'Default Capture Rate' : meta.get('default_capture_rate', 'N/A'),
    'False Alarm Rate'     : meta.get('false_alarm_rate', 'N/A'),
    'Feature Count'        : meta.get('feature_count', 'N/A'),
    'Train Rows'           : meta.get('train_rows', 'N/A'),
    'Test Rows'            : meta.get('test_rows', 'N/A'),
    'Scale Pos Weight'     : meta.get('scale_pos_weight', 'N/A'),
    'Production Threshold' : meta.get('production_threshold', 'N/A'),
    'F2 Threshold'         : meta.get('f2_threshold', 'N/A'),
}

metrics_df = pd.DataFrame(list(metrics.items()), columns=['Metric', 'Value'])
st.dataframe(metrics_df, hide_index=True, use_container_width=True)

st.markdown("---")

# ── Artifact Health Check ─────────────────────────────────────────
section_heading("Artifact health check")

required_files = [
    ('lgbm_best_model.joblib', 'Core LightGBM model'),
    ('scaler.joblib',          'StandardScaler for Logistic Regression'),
    ('logistic_model.joblib',  'Logistic Regression baseline'),
    ('feature_names.joblib',   'Feature name list'),
    ('model_metadata.json',    'Model metrics and params'),
    ('shap_explainer.joblib',  'SHAP TreeExplainer'),
    ('shap_values.npy',        'Pre-computed SHAP values'),
    ('shap_importance.csv',    'SHAP feature importance'),
    ('shap_base_value.joblib', 'SHAP base value'),
    ('shap_utils.py',          'SHAP utility functions'),
    ('shap_global_bar.png',    'SHAP bar chart'),
    ('shap_beeswarm.png',      'SHAP beeswarm plot'),
    ('shap_dependence.png',    'SHAP dependence plots'),
    ('shap_local_high_risk.png', 'High risk waterfall'),
    ('shap_local_low_risk.png',  'Low risk waterfall'),
    ('evaluation_dashboard.png', 'Evaluation dashboard'),
    ('feature_importance.png',   'Feature importance chart'),
]

health_data = []
for fname, description in required_files:
    path   = os.path.join(MODELS_PATH, fname)
    exists = os.path.exists(path)
    size   = f"{os.path.getsize(path)/1024:.1f} KB" if exists else "—"
    health_data.append({
        'Status'      : '✅ OK' if exists else '❌ MISSING',
        'File'        : fname,
        'Description' : description,
        'Size'        : size,
    })

health_df = pd.DataFrame(health_data)
missing   = health_df[health_df['Status'] == '❌ MISSING']

if len(missing) == 0:
    st.success(f"✅ All {len(required_files)} artifacts present and accounted for")
else:
    st.error(f"❌ {len(missing)} artifacts missing — some pages may not work correctly")

st.dataframe(
    health_df.style.map(
        lambda v: 'color:green; font-weight:bold' if '✅' in str(v)
             else 'color:red; font-weight:bold'   if '❌' in str(v)
             else '',
        subset=['Status']
    ),
    hide_index=True, use_container_width=True
)

st.markdown("---")

# ── Top Features Summary ──────────────────────────────────────────
section_heading("Top predictive features")

top5 = shap_imp.head(5)[['rank', 'feature', 'mean_shap']].copy()
top5.columns = ['Rank', 'Feature', 'Mean |SHAP|']
st.dataframe(top5, hide_index=True, use_container_width=True)

st.markdown("---")

# ── Decision Thresholds ───────────────────────────────────────────
section_heading("Decision configuration")

thresh_df = pd.DataFrame({
    'Band'              : ['Low Risk', 'Medium Risk', 'High Risk'],
    'Probability Range' : ['0.00 – 0.30', '0.30 – 0.67', '0.67 – 1.00'],
    'Decision'          : ['APPROVE', 'MANUAL REVIEW', 'REJECT'],
    'Rationale'         : [
        'Default probability < 30% — safe to auto-approve',
        'Uncertain zone — human underwriter reviews',
        f'Above production threshold ({meta.get("production_threshold", 0.67)}) — auto-decline'
    ]
})
st.dataframe(thresh_df, hide_index=True, use_container_width=True)

st.markdown("---")
st.markdown("### 🔮 Future Enhancements")
enhancements = [
    "📡 Credit Bureau API Integration — live bureau data at inference time",
    "🔐 Role-Based Authentication — separate loan officer / manager / admin views",
    "🐳 Docker Deployment — containerized for production serving",
    "☁️ Cloud Deployment — AWS/Azure/GCP hosting",
    "📉 Model Drift Detection — PSI monitoring on score distributions",
    "🔄 CI/CD Pipeline — automated retraining triggers",
    "📋 Audit Logs — per-decision trail for regulatory compliance",
]
for e in enhancements:
    st.markdown(f"- {e}")
