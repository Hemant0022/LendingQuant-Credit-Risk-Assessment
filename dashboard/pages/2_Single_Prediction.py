"""
Page 2 — Single Applicant Prediction
Loan officer enters applicant details and gets
risk score + decision + SHAP explanation.
"""

import streamlit as st
import pandas as pd
import numpy as np
import shap
import matplotlib.pyplot as plt
import sys, os, re
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.loader import (
    load_model, load_feature_names, load_explainer,
    load_metadata, get_decision, get_risk_score, get_top3_reasons
)
from src.ui import apply_page_theme, page_header, section_heading, workflow_steps

st.set_page_config(page_title="Single Prediction", page_icon="🔍", layout="wide")

apply_page_theme()
page_header("Underwriting workspace", "Single applicant assessment", "Enter applicant details, generate a risk decision, and understand the drivers behind it.", "🔍")
workflow_steps("Applicant details", "Risk decision", "Decision drivers", active=0)

model    = load_model()
features = load_feature_names()
explainer= load_explainer()
meta     = load_metadata()
THRESHOLD = meta.get('production_threshold', 0.67)

# ── Input Form ───────────────────────────────────────────────────
section_heading("Applicant information")

with st.form("prediction_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**Financial Details**")
        amt_income     = st.number_input("Annual Income (₹)",   min_value=0.0, value=200000.0, step=10000.0)
        amt_credit     = st.number_input("Loan Amount (₹)",     min_value=0.0, value=500000.0, step=10000.0)
        amt_annuity    = st.number_input("Monthly Annuity (₹)", min_value=0.0, value=25000.0,  step=1000.0)
        amt_goods_price= st.number_input("Goods Price (₹)",     min_value=0.0, value=450000.0, step=10000.0)

    with col2:
        st.markdown("**Personal Details**")
        days_birth     = st.slider("Age (years)", 18, 70, 35)
        days_employed  = st.slider("Years Employed", 0, 40, 5)
        ext_source_avg = st.slider("External Credit Score (0-1)", 0.0, 1.0, 0.5, 0.01)
        code_gender    = st.selectbox("Gender", ["Male", "Female"])

    with col3:
        st.markdown("**Loan Details**")
        cnt_payment_max    = st.slider("Max Loan Term (months)", 6, 60, 24)
        credit_utilization = st.slider("Credit Utilization (0-1)", 0.0, 1.0, 0.3, 0.01)
        payment_delay_max  = st.slider("Max Payment Delay (days)", -30, 90, 0)
        active_loans       = st.number_input("Active Loans Count", min_value=0, value=1)

    submitted = st.form_submit_button("🚀 Predict Credit Risk", use_container_width=True)

# ── Prediction ───────────────────────────────────────────────────
if submitted:
    # Build input vector with all required features filled with defaults
    input_dict = {f: 0.0 for f in features}

    # Fill the fields we collected
    field_map = {
        'AMT_INCOME_TOTAL'          : amt_income,
        'AMT_CREDIT'                : amt_credit,
        'AMT_ANNUITY'               : amt_annuity,
        'AMT_GOODS_PRICE'           : amt_goods_price,
        'DAYS_BIRTH'                : -days_birth * 365,
        'DAYS_EMPLOYED'             : days_employed * 365,
        'EXT_SOURCE_AVG'            : ext_source_avg,
        'CODE_GENDER_M'             : 1.0 if code_gender == 'Male' else 0.0,
        'CNT_PAYMENT_max'           : float(cnt_payment_max),
        'CREDIT_UTILIZATION_max'    : credit_utilization,
        'PAYMENT_DELAY_max'         : float(payment_delay_max),
        'ACTIVE_LOANS'              : float(active_loans),
        'CREDIT_TO_ANNUITY_RATIO'   : amt_credit / max(amt_annuity, 1),
        'DEBT_TO_INCOME_RATIO'      : amt_credit / max(amt_income, 1),
        'ANNUITY_TO_INCOME_RATIO'   : amt_annuity / max(amt_income, 1),
        'YEARS_EMPLOYED'            : float(days_employed),
    }

    for k, v in field_map.items():
        # Match against cleaned column names
        clean_k = re.sub(r'[^A-Za-z0-9_]', '_', k)
        if clean_k in input_dict:
            input_dict[clean_k] = v

    input_df = pd.DataFrame([input_dict])
    input_df.columns = (
        input_df.columns.astype(str)
                        .str.replace(r'[^A-Za-z0-9_]', '_', regex=True)
                        .str.replace(r'_+', '_', regex=True)
                        .str.strip('_')
    )

    # Predict
    probability = model.predict_proba(input_df)[:, 1][0]
    risk_score  = get_risk_score(probability)
    decision    = get_decision(probability, THRESHOLD)

    # ── Result Cards ─────────────────────────────────────────────
    st.markdown("---")
    workflow_steps("Applicant details", "Risk decision", "Decision drivers", active=1)
    section_heading("Risk decision")

    r1, r2, r3 = st.columns(3)

    with r1:
        st.metric("Default Probability", f"{probability:.2%}")
    with r2:
        st.metric("Risk Score (0-100)", f"{risk_score}")
    with r3:
        st.metric("Decision", f"{decision['icon']} {decision['label']}")

    # Decision banner
    st.markdown(
        f"""<div style='background:{decision["bg_color"]};
        border-left:6px solid {decision["color"]};
        padding:16px; border-radius:8px; margin-top:10px;'>
        <h3 style='color:{decision["color"]}; margin:0;'>
        {decision["icon"]} {decision["label"]}
        </h3>
        <p style='margin:4px 0 0 0;'>{decision["description"]}</p>
        </div>""",
        unsafe_allow_html=True
    )

    # ── SHAP Explanation ─────────────────────────────────────────
    st.markdown("---")
    workflow_steps("Applicant details", "Risk decision", "Decision drivers", active=2)
    section_heading("Why this decision?")

    try:
        shap_vals = explainer.shap_values(input_df)
        if isinstance(shap_vals, list):
            sv_row = shap_vals[1][0]
        else:
            sv_row = shap_vals[0]

        base_value = (
            explainer.expected_value[1]
            if isinstance(explainer.expected_value, list)
            else explainer.expected_value
        )

        reasons = get_top3_reasons(
            sv_row,
            input_df.columns.tolist(),
            input_df.iloc[0].values
        )

        st.markdown("**Top factors influencing this decision:**")
        for i, r in enumerate(reasons, 1):
            color = '#FFEBEE' if r['shap'] > 0 else '#E8F5E9'
            border = '#F44336' if r['shap'] > 0 else '#4CAF50'
            st.markdown(
                f"""<div style='background:{color}; border-left:4px solid {border};
                padding:10px; border-radius:6px; margin:6px 0;'>
                {r["icon"]} <b>{r["feature"]}</b> = {r["value"]:.2f}
                &nbsp;|&nbsp; {r["impact"]} impact &nbsp;|&nbsp; {r["direction"]} default risk
                </div>""",
                unsafe_allow_html=True
            )

        # Waterfall plot
        st.markdown("**Detailed SHAP Waterfall:**")
        shap_exp = shap.Explanation(
            values        = sv_row,
            base_values   = base_value,
            data          = input_df.iloc[0].values,
            feature_names = input_df.columns.tolist()
        )
        fig, ax = plt.subplots(figsize=(10, 6))
        shap.waterfall_plot(shap_exp, max_display=12, show=False)
        st.pyplot(fig, use_container_width=True)
        plt.close()

    except Exception as e:
        st.warning(f"SHAP explanation unavailable: {e}")
        st.info("Prediction result above is still valid.")
