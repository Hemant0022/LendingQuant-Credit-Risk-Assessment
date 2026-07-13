"""
Page 1 — Executive Dashboard
Portfolio-level KPIs for the Chief Risk Officer.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.loader import load_master_data, load_model, load_feature_names, load_metadata, get_risk_score, get_decision
from src.ui import apply_page_theme, page_header, render_chart, section_heading

st.set_page_config(page_title="Executive Dashboard", page_icon="📊", layout="wide")

apply_page_theme()
page_header("Portfolio intelligence", "Executive dashboard", "A focused view of portfolio health, default exposure, and model risk segmentation.", "📊")

# ── Load Data ────────────────────────────────────────────────────
df       = load_master_data()
model    = load_model()
meta     = load_metadata()
features = load_feature_names()

THRESHOLD = meta.get('production_threshold', 0.67)

# ── KPI Cards ────────────────────────────────────────────────────
section_heading("Portfolio snapshot")

total_apps    = len(df)
total_defaults = df['TARGET'].sum()
default_rate  = total_defaults / total_apps * 100
avg_loan      = df['AMT_CREDIT'].mean()
avg_income    = df['AMT_INCOME_TOTAL'].mean()
approval_rate = (1 - default_rate / 100) * 100

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Applications",  f"{total_apps:,}")
c2.metric("Default Rate",        f"{default_rate:.2f}%",   delta="-1.5% vs prev quarter", delta_color="inverse")
c3.metric("Approval Rate",       f"{approval_rate:.1f}%")
c4.metric("Avg Loan Amount",     f"₹{avg_loan:,.0f}")
c5.metric("Avg Applicant Income",f"₹{avg_income:,.0f}")

st.markdown("---")

# ── Model KPIs ───────────────────────────────────────────────────
section_heading("Model quality")

m1, m2, m3, m4 = st.columns(4)
m1.metric("ROC-AUC",      f"{meta.get('roc_auc', 0.7855):.4f}")
m2.metric("Gini",         f"{meta.get('gini', 0.5710):.4f}")
m3.metric("KS Statistic", f"{meta.get('ks_statistic', 0.4342):.4f}")
m4.metric("PR-AUC",       f"{meta.get('pr_auc', 0.2821):.4f}")

st.markdown("---")

# ── Risk Distribution ─────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Target Distribution")
    target_counts = df['TARGET'].value_counts().reset_index()
    target_counts.columns = ['Class', 'Count']
    target_counts['Class'] = target_counts['Class'].map({0: 'Repaid', 1: 'Default'})
    fig = px.pie(
        target_counts, values='Count', names='Class',
        color='Class',
        color_discrete_map={'Repaid': '#4CAF50', 'Default': '#F44336'},
        hole=0.4
    )
    fig.update_traces(textposition='outside', textinfo='percent+label')
    fig.update_layout(height=350, showlegend=True, margin=dict(t=20, b=20))
    render_chart(fig)

with col2:
    st.markdown("#### Loan Amount Distribution by Default Status")
    fig2 = go.Figure()
    fig2.add_trace(go.Histogram(
        x=df[df['TARGET']==0]['AMT_CREDIT'],
        name='Repaid', opacity=0.7,
        marker_color='#4CAF50', nbinsx=50
    ))
    fig2.add_trace(go.Histogram(
        x=df[df['TARGET']==1]['AMT_CREDIT'],
        name='Default', opacity=0.7,
        marker_color='#F44336', nbinsx=50
    ))
    fig2.update_layout(
        barmode='overlay',
        xaxis_title='Loan Amount (₹)',
        yaxis_title='Count',
        height=350,
        margin=dict(t=20, b=20)
    )
    render_chart(fig2)

# ── Income Analysis ───────────────────────────────────────────────
st.markdown("---")
col3, col4 = st.columns(2)

with col3:
    st.markdown("#### Default Rate by Income Group")
    df['INCOME_GROUP'] = pd.cut(
        df['AMT_INCOME_TOTAL'],
        bins=[0, 100000, 200000, 400000, float('inf')],
        labels=['< 1L', '1L–2L', '2L–4L', '> 4L']
    )
    income_default = (
        df.groupby('INCOME_GROUP', observed=True)['TARGET']
          .mean() * 100
    ).reset_index()
    income_default.columns = ['Income Group', 'Default Rate (%)']
    fig3 = px.bar(
        income_default, x='Income Group', y='Default Rate (%)',
        color='Default Rate (%)',
        color_continuous_scale='RdYlGn_r',
        text_auto='.1f'
    )
    fig3.update_layout(height=350, margin=dict(t=20, b=20))
    render_chart(fig3)

with col4:
    st.markdown("#### Risk Tier Distribution")
    sample = df.sample(min(5000, len(df)), random_state=42)
    import re
    X_sample = sample.copy()

    if "TARGET" in X_sample.columns:
        X_sample.drop(columns=["TARGET"], inplace=True)
    
    X_sample.columns=(
        X_sample.columns.astype(str)
                        .str.replace(r'[^A-Za-z0-9_]', '_', regex=True)
                        .str.replace(r'_+', '_', regex=True)
                        .str.strip('_')
    )

    for col in features:
        if col not in X_sample.columns:
            X_sample[col] = 0
    
    extra_cols = [c for c in X_sample.columns if col not in features]

    if extra_cols:
        X_sample.drop(columns=extra_cols, inplace=True)
    
    X_sample = X_sample[features]
    probs = model.predict_proba(X_sample) [:, 1]

    print(sample.shape, X_sample.shape, probs.shape,len(features))

    tiers = pd.cut(
        probs,
        bins=[-0.001, 0.30, THRESHOLD, 1.001],
        labels=['Low Risk (Approve)', 'Medium Risk (Review)', 'High Risk (Reject)']
    ).value_counts().reset_index()
    tiers.columns = ['Risk Tier', 'Count']

    fig4 = px.bar(
        tiers, x='Risk Tier', y='Count',
        color='Risk Tier',
        color_discrete_map={
            'Low Risk (Approve)'      : '#4CAF50',
            'Medium Risk (Review)'    : '#FF9800',
            'High Risk (Reject)'      : '#F44336',
        },
        text_auto=True
    )
    fig4.update_layout(height=350, showlegend=False, margin=dict(t=20, b=20))
    render_chart(fig4)
