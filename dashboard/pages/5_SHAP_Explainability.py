"""
Page 5 — SHAP Explainability
Global beeswarm, waterfall plots for high/low risk applicants,
feature importance bar chart.
"""

import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.loader import load_shap_importance
import plotly.graph_objects as go
from src.ui import apply_page_theme, page_header, section_heading

MODELS_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'Models')

st.set_page_config(page_title="SHAP Explainability", page_icon="🧠", layout="wide")

apply_page_theme()
page_header("Explainable lending", "SHAP explainability", "Translate model signals into clear, traceable reasons for each credit decision.", "🧠")

shap_imp = load_shap_importance()

# ── What is SHAP ──────────────────────────────────────────────────
with st.expander("ℹ️ What is SHAP and why does it matter?"):
    st.markdown("""
    **SHAP (SHapley Additive exPlanations)** assigns each feature a contribution
    value for a specific prediction.

    - **Positive SHAP value** → feature pushed prediction toward DEFAULT
    - **Negative SHAP value** → feature pushed prediction toward REPAY
    - **|SHAP value|** → how much the feature mattered, regardless of direction

    In credit risk, regulators require lenders to explain *why* a loan was rejected.
    SHAP makes this possible — every REJECT comes with traceable reasons.
    """)

st.markdown("---")

# ── Global Plots ──────────────────────────────────────────────────
section_heading("Global feature importance")

tab1, tab2, tab3 = st.tabs(["Bar Chart", "Beeswarm", "Dependence Plots"])

with tab1:
    bar_path = os.path.join(MODELS_PATH, 'shap_global_bar.png')
    if os.path.exists(bar_path):
        st.image(Image.open(bar_path), caption="Mean |SHAP Value| per Feature", use_column_width=True)
    else:
        st.warning("shap_global_bar.png not found. Run shap_explainability notebook first.")

with tab2:
    bee_path = os.path.join(MODELS_PATH, 'shap_beeswarm.png')
    if os.path.exists(bee_path):
        st.image(Image.open(bee_path), caption="Direction & Magnitude — Red=High Value, Blue=Low Value", use_column_width=True)
        st.info("""
        **How to read the beeswarm:**
        - Each dot = one applicant from the test set
        - Position on x-axis = how much this feature affected their default probability
        - Red dots = applicants with high values of this feature
        - Blue dots = applicants with low values

        **Example:** EXT_SOURCE_AVG blue dots on the right → low external credit score → higher default risk
        """)
    else:
        st.warning("shap_beeswarm.png not found.")

with tab3:
    dep_path = os.path.join(MODELS_PATH, 'shap_dependence.png')
    if os.path.exists(dep_path):
        st.image(Image.open(dep_path), caption="How top 3 features affect predictions", use_column_width=True)
    else:
        st.warning("shap_dependence.png not found.")

st.markdown("---")

# ── Local Explanations ────────────────────────────────────────────
section_heading("Individual applicant explanations")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### ❌ High Risk — Why REJECTED")
    high_path = os.path.join(MODELS_PATH, 'shap_local_high_risk.png')
    if os.path.exists(high_path):
        st.image(Image.open(high_path), use_column_width=True)
    else:
        st.warning("shap_local_high_risk.png not found.")

with col2:
    st.markdown("#### ✅ Low Risk — Why APPROVED")
    low_path = os.path.join(MODELS_PATH, 'shap_local_low_risk.png')
    if os.path.exists(low_path):
        st.image(Image.open(low_path), use_column_width=True)
    else:
        st.warning("shap_local_low_risk.png not found.")

st.info("""
**How to read the waterfall:**
Starting from E[f(x)] (average prediction), each bar shows how much one feature
pushed the prediction higher (red) or lower (blue).
The final f(x) value is the model's actual predicted default probability.
""")

st.markdown("---")

# ── Interactive Feature Importance Table ─────────────────────────
section_heading("Feature importance explorer")

search = st.text_input("🔍 Search feature name", "")
filtered = shap_imp[shap_imp['feature'].str.contains(search, case=False)] if search else shap_imp

st.dataframe(
    filtered[['rank', 'feature', 'mean_shap', 'mean_shap_signed']]
    .rename(columns={
        'rank'            : 'Rank',
        'feature'         : 'Feature',
        'mean_shap'       : 'Mean |SHAP|',
        'mean_shap_signed': 'Mean SHAP (signed)'
    })
    .style.background_gradient(subset=['Mean |SHAP|'], cmap='Blues'),
    use_container_width=True, height=400
)

st.caption(f"Showing {len(filtered)} of {len(shap_imp)} features. "
           f"Top feature: **{shap_imp.iloc[0]['feature']}** "
           f"(mean |SHAP| = {shap_imp.iloc[0]['mean_shap']:.4f})")
