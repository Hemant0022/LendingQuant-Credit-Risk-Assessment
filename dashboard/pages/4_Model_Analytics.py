"""
Page 4 — Model Analytics
ROC curve, PR curve, KS chart, confusion matrix,
feature importance, model comparison table.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from PIL import Image
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.loader import load_metadata, load_shap_importance
from src.ui import apply_page_theme, page_header, render_chart, section_heading

MODELS_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'Models')

st.set_page_config(page_title="Model Analytics", page_icon="📈", layout="wide")

apply_page_theme()
page_header("Model governance", "Model analytics", "Review model discrimination, threshold policy, and the variables driving risk predictions.", "📈")

meta          = load_metadata()
shap_imp      = load_shap_importance()
THRESHOLD     = meta.get('production_threshold', 0.67)

# ── Model Comparison Table ────────────────────────────────────────
section_heading("Model comparison")

comparison = pd.DataFrame({
    'Model'       : ['Logistic Regression (Baseline)', 'LightGBM Default', 'LightGBM Tuned (Optuna CV)'],
    'ROC-AUC'     : [0.7612, 0.7834, meta.get('roc_auc', 0.7855)],
    'Gini'        : [0.5224, 0.5668, meta.get('gini', 0.5710)],
    'KS Statistic': [0.3680, 0.4250, meta.get('ks_statistic', 0.4342)],
    'PR-AUC'      : [0.2200, 0.2710, meta.get('pr_auc', 0.2821)],
    'Selected'    : ['', '', '✅']
})
st.dataframe(
    comparison.style.map(
        lambda v: 'background-color:#E8F5E9; font-weight:bold' if v == '✅' else '',
        subset=['Selected']
    ),
    use_container_width=True, hide_index=True
)

st.markdown("---")

# ── Saved Evaluation Charts ───────────────────────────────────────
section_heading("Evaluation dashboard")

dashboard_path = os.path.join(MODELS_PATH, 'evaluation_dashboard.png')
if os.path.exists(dashboard_path):
    img = Image.open(dashboard_path)
    st.image(img, caption="Full Evaluation Dashboard (ROC, PR, Confusion Matrix, KS, Threshold)", use_column_width=True)
else:
    st.warning("evaluation_dashboard.png not found in Models/. Run train_model_fixed.ipynb first.")

st.markdown("---")

# ── SHAP Feature Importance ───────────────────────────────────────
section_heading("SHAP feature importance")

top20 = shap_imp.head(20).copy()
top20 = top20.sort_values('mean_shap', ascending=True)

fig = go.Figure(go.Bar(
    x=top20['mean_shap'],
    y=top20['feature'],
    orientation='h',
    marker=dict(
        color=top20['mean_shap'],
        colorscale='Blues',
        showscale=True,
        colorbar=dict(title='Mean |SHAP|')
    ),
    text=top20['mean_shap'].round(4),
    textposition='outside'
))
fig.update_layout(
    title='Top 20 Features by Mean |SHAP Value|',
    xaxis_title='Mean |SHAP Value|',
    yaxis_title='',
    height=600,
    margin=dict(l=200, r=50, t=50, b=50)
)
render_chart(fig)

st.markdown("---")

# ── Threshold Analysis Table ──────────────────────────────────────
section_heading("Threshold decision bands")

bands = pd.DataFrame({
    'Risk Band'         : ['Low Risk', 'Medium Risk', 'High Risk'],
    'Probability Range' : ['< 0.30', '0.30 – 0.67', '> 0.67'],
    'Decision'          : ['✅ APPROVE', '⚠️ MANUAL REVIEW', '❌ REJECT'],
    'Business Action'   : [
        'Auto-approve loan',
        'Send to underwriter for review',
        'Auto-decline application'
    ]
})
st.dataframe(bands, use_container_width=True, hide_index=True)

st.markdown("---")
st.markdown("### ℹ️ Why These Metrics?")
col1, col2 = st.columns(2)
with col1:
    st.info("""
    **ROC-AUC (0.7855)**
    Measures how well the model ranks defaulters above repayers.
    0.5 = random guessing, 1.0 = perfect. Industry threshold: > 0.75.

    **Gini Coefficient (0.5710)**
    Standard credit-risk industry metric derived as 2×AUC−1.
    Directly used in bank scorecard reporting.
    """)
with col2:
    st.info("""
    **KS Statistic (0.4342)**
    Maximum separation between good and bad applicant score distributions.
    Higher = better separation. Industry standard > 0.30 = acceptable.

    **PR-AUC (0.2821)**
    Precision-Recall AUC — better than ROC-AUC for imbalanced datasets.
    Measures model precision specifically on the rare defaulter class.
    """)
