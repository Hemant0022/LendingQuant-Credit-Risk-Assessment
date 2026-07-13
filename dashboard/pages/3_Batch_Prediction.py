"""
Page 3 — Batch Prediction
Upload CSV of applicants, get risk scores for all,
download results with decisions.
"""

import streamlit as st
import pandas as pd
import numpy as np
import re
import io
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.loader import (
    load_model, load_feature_names, load_metadata,
    get_decision, get_risk_score
)
from src.ui import apply_page_theme, page_header, section_heading, workflow_steps

st.set_page_config(page_title="Batch Prediction", page_icon="📁", layout="wide")

apply_page_theme()
page_header("Portfolio scoring", "Batch prediction", "Score an applicant file, validate inputs, and export a decision-ready results set.", "📁")
workflow_steps("Download template", "Upload file", "Validate", "Score", "Export", active=0)

model    = load_model()
features = load_feature_names()
meta     = load_metadata()
THRESHOLD = meta.get('production_threshold', 0.67)


def validate_upload(df: pd.DataFrame) -> list:
    """Returns list of validation error strings. Empty list = valid."""
    errors = []
    if df.empty:
        errors.append("Uploaded file is empty.")
        return errors
    if len(df) > 50000:
        errors.append(f"File too large: {len(df):,} rows. Max allowed: 50,000.")
    if df.duplicated().sum() > 0:
        errors.append(f"Found {df.duplicated().sum()} duplicate rows.")
    if 'SK_ID_CURR' in df.columns and df['SK_ID_CURR'].duplicated().sum() > 0:
        errors.append(f"Found {df['SK_ID_CURR'].duplicated().sum()} duplicate Customer IDs.")
    neg_income = (df.get('AMT_INCOME_TOTAL', pd.Series([0])) < 0).sum()
    if neg_income > 0:
        errors.append(f"{neg_income} rows have negative income.")
    neg_credit = (df.get('AMT_CREDIT', pd.Series([0])) < 0).sum()
    if neg_credit > 0:
        errors.append(f"{neg_credit} rows have negative loan amount.")
    return errors


# ── Template Download ─────────────────────────────────────────────
section_heading("1. Download template")
st.info("Download the template CSV, fill it with applicant data, then upload below.")

template_cols = ['SK_ID_CURR'] + features[:20]
template_df   = pd.DataFrame(columns=template_cols)
template_df.loc[0] = ['CUST_001'] + [0.0] * 20

csv_template = template_df.to_csv(index=False).encode('utf-8')
st.download_button(
    "⬇️ Download Template CSV",
    data=csv_template,
    file_name="lendingquant_template.csv",
    mime="text/csv"
)

# ── File Upload ───────────────────────────────────────────────────
section_heading("2. Upload applicant file")
uploaded = st.file_uploader(
    "Upload CSV file",
    type=['csv'],
    help="Must contain feature columns matching the template above"
)

if uploaded is not None:
    raw_df = pd.read_csv(uploaded)
    st.success(f"File uploaded: **{uploaded.name}** — {len(raw_df):,} rows, {raw_df.shape[1]} columns")

    # Validation
    workflow_steps("Download template", "Upload file", "Validate", "Score", "Export", active=2)
    section_heading("3. Validation")
    errors = validate_upload(raw_df)

    if errors:
        for e in errors:
            st.error(f"❌ {e}")
        st.stop()
    else:
        st.success("✅ All validation checks passed")

    # ── Prepare features ─────────────────────────────────────────
    id_col = raw_df['SK_ID_CURR'].astype(str) if 'SK_ID_CURR' in raw_df.columns else pd.Series(range(len(raw_df))).astype(str)

    input_df = pd.DataFrame(0.0, index=range(len(raw_df)), columns=features)
    raw_clean = raw_df.copy()
    raw_clean.columns = (
        raw_clean.columns.astype(str)
                         .str.replace(r'[^A-Za-z0-9_]', '_', regex=True)
                         .str.replace(r'_+', '_', regex=True)
                         .str.strip('_')
    )
    for col in features:
        if col in raw_clean.columns:
            input_df[col] = raw_clean[col].fillna(0).values


    # ── Predict ──────────────────────────────────────────────────
    workflow_steps("Download template", "Upload file", "Validate", "Score", "Export", active=3)
    section_heading("4. Scoring portfolio")
    with st.spinner(f"Scoring {len(raw_df):,} applicants..."):
        probs       = model.predict_proba(input_df)[:, 1]
        risk_scores = [(1 - p) * 100 for p in probs]
        decisions   = [get_decision(p, THRESHOLD)['label'] for p in probs]

    results_df = pd.DataFrame({
        'Customer_ID'          : id_col.values,
        'Default_Probability'  : probs.round(4),
        'Risk_Score'           : [round(r, 1) for r in risk_scores],
        'Decision'             : decisions,
    })

    # ── Summary ──────────────────────────────────────────────────
    section_heading("5. Results summary")

    approve = (results_df['Decision'] == 'APPROVE').sum()
    review  = (results_df['Decision'] == 'MANUAL REVIEW').sum()
    reject  = (results_df['Decision'] == 'REJECT').sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Scored",   f"{len(results_df):,}")
    c2.metric("✅ Approve",     f"{approve:,}",  f"{approve/len(results_df)*100:.1f}%")
    c3.metric("⚠️ Review",      f"{review:,}",   f"{review/len(results_df)*100:.1f}%")
    c4.metric("❌ Reject",      f"{reject:,}",   f"{reject/len(results_df)*100:.1f}%")

    st.markdown("#### Preview (first 20 rows)")
    st.dataframe(
        results_df.head(20).style.map(
            lambda v: 'background-color:#E8F5E9' if v=='APPROVE'
                 else 'background-color:#FFF3E0' if v=='MANUAL REVIEW'
                 else 'background-color:#FFEBEE' if v=='REJECT'
                 else '',
            subset=['Decision']
        ),
        use_container_width=True
    )

    # ── Download Results ─────────────────────────────────────────
    workflow_steps("Download template", "Upload file", "Validate", "Score", "Export", active=4)
    section_heading("6. Export scored results")
    csv_out = results_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "⬇️ Download Scored Results CSV",
        data=csv_out,
        file_name="lendingquant_predictions.csv",
        mime="text/csv",
        use_container_width=True
    )
