"""
Page 6 — SQL KPI Dashboard
Business KPIs computed live using DuckDB SQL
directly on the master dataset.
"""

import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import os, sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.ui import apply_page_theme, page_header, render_chart, section_heading

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'Master_Data', 'master_dataset_final.csv')

st.set_page_config(page_title="SQL KPI Dashboard", page_icon="🗄️", layout="wide")

apply_page_theme()
page_header("Data workspace", "SQL KPI dashboard", "Explore live portfolio KPIs through governed, read-only DuckDB queries.", "🗄️")

with st.expander("ℹ️ Why DuckDB SQL?"):
    st.markdown("""
    Instead of computing KPIs with pandas, this page runs **real SQL queries**
    using DuckDB directly on the CSV file. This demonstrates:
    - SQL skill alongside Python/ML skills
    - Separation of analytics logic from ML logic
    - Ability to answer business questions with structured queries
    """)

if not os.path.exists(DATA_PATH):
    st.error(f"Master dataset not found at: {DATA_PATH}")
    st.stop()

con = duckdb.connect()
con.execute(f"CREATE VIEW master AS SELECT * FROM read_csv_auto('{DATA_PATH}')")

# ── KPI Query 1: Overall Summary ─────────────────────────────────
section_heading("Portfolio summary")

summary = con.execute("""
    SELECT
        COUNT(*)                                            AS total_applications,
        SUM(TARGET)                                         AS total_defaults,
        ROUND(AVG(TARGET) * 100, 2)                        AS default_rate_pct,
        ROUND(AVG(AMT_CREDIT), 0)                          AS avg_loan_amount,
        ROUND(AVG(AMT_INCOME_TOTAL), 0)                    AS avg_income,
        ROUND(AVG(AMT_ANNUITY), 0)                         AS avg_annuity,
        ROUND(SUM(AMT_CREDIT) / 1e7, 2)                    AS total_portfolio_cr
    FROM master
""").df()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Applications",  f"{int(summary['total_applications'].iloc[0]):,}")
c2.metric("Default Rate",        f"{summary['default_rate_pct'].iloc[0]:.2f}%")
c3.metric("Avg Loan Amount",     f"₹{int(summary['avg_loan_amount'].iloc[0]):,}")
c4.metric("Total Portfolio",     f"₹{summary['total_portfolio_cr'].iloc[0]:.1f} Cr")

st.markdown("---")

# ── KPI Query 2: Default Rate by Income Group ─────────────────────
section_heading("Default rate by income group")

income_q = con.execute("""
    SELECT
        CASE
            WHEN AMT_INCOME_TOTAL < 100000  THEN '< 1 Lakh'
            WHEN AMT_INCOME_TOTAL < 200000  THEN '1-2 Lakhs'
            WHEN AMT_INCOME_TOTAL < 400000  THEN '2-4 Lakhs'
            ELSE '> 4 Lakhs'
        END                                AS income_group,
        COUNT(*)                           AS applications,
        SUM(TARGET)                        AS defaults,
        ROUND(AVG(TARGET) * 100, 2)       AS default_rate,
        ROUND(AVG(AMT_CREDIT), 0)         AS avg_loan
    FROM master
    GROUP BY income_group
    ORDER BY default_rate DESC
""").df()

col1, col2 = st.columns(2)
with col1:
    fig = px.bar(
        income_q, x='income_group', y='default_rate',
        color='default_rate', color_continuous_scale='RdYlGn_r',
        text='default_rate', title='Default Rate by Income Group'
    )
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(height=350)
    render_chart(fig)

with col2:
    st.dataframe(
        income_q.rename(columns={
            'income_group' : 'Income Group',
            'applications' : 'Applications',
            'defaults'     : 'Defaults',
            'default_rate' : 'Default Rate (%)',
            'avg_loan'     : 'Avg Loan (₹)'
        }),
        hide_index=True, use_container_width=True
    )

st.markdown("---")

# ── KPI Query 3: Loan Amount Buckets ─────────────────────────────
section_heading("Default rate by loan amount")

loan_q = con.execute("""
    SELECT
        CASE
            WHEN AMT_CREDIT < 200000   THEN '< 2 Lakhs'
            WHEN AMT_CREDIT < 500000   THEN '2-5 Lakhs'
            WHEN AMT_CREDIT < 1000000  THEN '5-10 Lakhs'
            ELSE '> 10 Lakhs'
        END                            AS loan_bucket,
        COUNT(*)                       AS applications,
        ROUND(AVG(TARGET)*100, 2)      AS default_rate,
        ROUND(SUM(AMT_CREDIT)/1e7, 2) AS portfolio_cr
    FROM master
    GROUP BY loan_bucket
    ORDER BY default_rate DESC
""").df()

col3, col4 = st.columns(2)
with col3:
    fig2 = px.bar(
        loan_q, x='loan_bucket', y='default_rate',
        color='default_rate', color_continuous_scale='Reds',
        text='default_rate', title='Default Rate by Loan Amount Bucket'
    )
    fig2.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig2.update_layout(height=350)
    render_chart(fig2)

with col4:
    st.dataframe(
        loan_q.rename(columns={
            'loan_bucket'   : 'Loan Bucket',
            'applications'  : 'Applications',
            'default_rate'  : 'Default Rate (%)',
            'portfolio_cr'  : 'Portfolio (₹ Cr)'
        }),
        hide_index=True, use_container_width=True
    )

st.markdown("---")

# ── KPI Query 4: Expected Loss ────────────────────────────────────
section_heading("Expected loss estimation")
st.caption("Formula: Expected Loss = PD × LGD × EAD | Assuming LGD = 100%, EAD = Loan Amount")

el_q = con.execute("""
    SELECT
        CASE
            WHEN AMT_CREDIT < 200000   THEN 'Small (< 2L)'
            WHEN AMT_CREDIT < 500000   THEN 'Medium (2-5L)'
            WHEN AMT_CREDIT < 1000000  THEN 'Large (5-10L)'
            ELSE 'Very Large (> 10L)'
        END                                     AS loan_tier,
        COUNT(*)                                AS count,
        ROUND(AVG(TARGET), 4)                   AS pd_estimate,
        ROUND(SUM(AMT_CREDIT * TARGET) / 1e7, 2) AS expected_loss_cr
    FROM master
    GROUP BY loan_tier
    ORDER BY expected_loss_cr DESC
""").df()

fig3 = px.bar(
    el_q, x='loan_tier', y='expected_loss_cr',
    color='expected_loss_cr', color_continuous_scale='Reds',
    text='expected_loss_cr',
    title='Expected Loss by Loan Tier (₹ Crores)',
    labels={'expected_loss_cr': 'Expected Loss (₹ Cr)', 'loan_tier': 'Loan Tier'}
)
fig3.update_traces(texttemplate='₹%{text:.1f} Cr', textposition='outside')
fig3.update_layout(height=380)
render_chart(fig3)

st.dataframe(
    el_q.rename(columns={
        'loan_tier'         : 'Loan Tier',
        'count'             : 'Applications',
        'pd_estimate'       : 'PD Estimate',
        'expected_loss_cr'  : 'Expected Loss (₹ Cr)'
    }),
    hide_index=True, use_container_width=True
)

# ── Live SQL Editor ───────────────────────────────────────────────
st.markdown("---")
section_heading("Live SQL query editor")
st.caption("Run custom SQL queries on the master dataset (read-only)")

default_query = """SELECT
    COUNT(*) AS total,
    ROUND(AVG(TARGET)*100, 2) AS default_rate_pct,
    ROUND(AVG(AMT_CREDIT), 0) AS avg_credit
FROM master
WHERE AMT_INCOME_TOTAL > 200000"""

user_sql = st.text_area("Enter SQL query (table name: `master`)", value=default_query, height=120)

if st.button("▶️ Run Query"):
    try:
        result = con.execute(user_sql).df()
        st.success(f"Query returned {len(result):,} rows")
        st.dataframe(result, use_container_width=True)
    except Exception as e:
        st.error(f"SQL Error: {e}")

con.close()
