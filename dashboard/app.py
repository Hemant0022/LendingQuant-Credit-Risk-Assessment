"""LendingQuant — Intelligent Credit Risk Assessment Platform.

Main entry point for the Streamlit dashboard.
Run with: streamlit run app.py
"""

import streamlit as st


st.set_page_config(
    page_title="LendingQuant",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
        :root {
            --navy: #0B132B;
            --ink: #17233F;
            --blue: #2563EB;
            --teal: #14B8A6;
            --mist: #F5F8FF;
            --line: #E5EAF4;
            --muted: #65728C;
            --success: #059669;
            --warning: #D97706;
            --danger: #DC2626;
        }

        .stApp { background: var(--mist); }
        #MainMenu, footer { visibility: hidden; }
        .block-container { max-width: 1380px; padding-top: 2rem; padding-bottom: 3rem; }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B132B 0%, #101E42 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }
        [data-testid="stSidebar"] * { color: #F8FAFC !important; }
        [data-testid="stSidebarNav"]::before {
            content: "LENDINGQUANT\\A Credit intelligence";
            white-space: pre-line;
            display: block;
            padding: 1.3rem 1.45rem 1.1rem;
            margin-bottom: .7rem;
            color: #FFFFFF !important;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: .08em;
            line-height: 1.65;
        }
        [data-testid="stSidebarNav"]::after {
            content: "MODEL v1.0  •  HEALTHY";
            display: inline-block;
            margin: .15rem 1.35rem 1.1rem;
            padding: .35rem .55rem;
            border: 1px solid rgba(45, 212, 191, .38);
            border-radius: 999px;
            color: #5EEAD4 !important;
            font-size: .63rem;
            font-weight: 700;
            letter-spacing: .08em;
        }

        .hero {
            position: relative;
            overflow: hidden;
            padding: 2.7rem 3rem;
            border-radius: 22px;
            color: #FFFFFF;
            background: linear-gradient(112deg, #0B132B 0%, #172B5D 62%, #1D4ED8 135%);
            box-shadow: 0 18px 42px rgba(15, 35, 78, .21);
        }
        .hero::after {
            content: "";
            position: absolute;
            width: 310px;
            height: 310px;
            right: -85px;
            top: -135px;
            border-radius: 50%;
            border: 42px solid rgba(45, 212, 191, .18);
            box-shadow: 0 0 0 36px rgba(37, 99, 235, .14);
        }
        .eyebrow {
            margin-bottom: .65rem;
            color: #7DD3FC;
            font-size: .75rem;
            font-weight: 800;
            letter-spacing: .13em;
        }
        .hero h1 { margin: 0; color: #FFFFFF; font-size: clamp(2.1rem, 4vw, 3.35rem); line-height: 1.12; }
        .hero p { max-width: 700px; margin: 1rem 0 0; color: #DCE7FF; font-size: 1.05rem; line-height: 1.65; }
        .hero-badge {
            display: inline-block;
            margin-top: 1.35rem;
            padding: .46rem .78rem;
            border-radius: 999px;
            background: rgba(20, 184, 166, .18);
            border: 1px solid rgba(94, 234, 212, .38);
            color: #CCFBF1;
            font-size: .82rem;
            font-weight: 700;
        }

        .section-kicker { margin: 2rem 0 .9rem; color: var(--ink); font-size: 1.12rem; font-weight: 800; }
        .section-subtitle { margin: -.55rem 0 1.1rem; color: var(--muted); font-size: .92rem; }
        .metric-card {
            min-height: 148px;
            padding: 1.25rem;
            background: #FFFFFF;
            border: 1px solid var(--line);
            border-radius: 16px;
            box-shadow: 0 7px 20px rgba(31, 52, 94, .055);
        }
        .metric-icon { font-size: 1.2rem; }
        .metric-label { margin-top: .55rem; color: var(--muted); font-size: .77rem; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; }
        .metric-value { margin-top: .25rem; color: var(--ink); font-size: 1.7rem; font-weight: 800; line-height: 1.2; }
        .metric-note { margin-top: .42rem; color: #667085; font-size: .79rem; }
        .positive { color: var(--success); font-weight: 700; }

        .risk-card {
            padding: 1.2rem 1.25rem;
            border-radius: 15px;
            border: 1px solid var(--line);
            background: #FFFFFF;
        }
        .risk-card h3 { margin: 0 0 .35rem; color: var(--ink); font-size: 1rem; }
        .risk-card p { margin: 0; color: var(--muted); font-size: .87rem; line-height: 1.55; }
        .risk-line { width: 42px; height: 4px; margin-bottom: .9rem; border-radius: 5px; }
        .approve .risk-line { background: var(--success); }
        .review .risk-line { background: var(--warning); }
        .reject .risk-line { background: var(--danger); }

        .action-card {
            height: 100%;
            padding: 1.3rem;
            border: 1px solid var(--line);
            border-radius: 16px;
            background: #FFFFFF;
            box-shadow: 0 7px 20px rgba(31, 52, 94, .045);
        }
        .action-card h3 { margin: .7rem 0 .35rem; color: var(--ink); font-size: 1rem; }
        .action-card p { min-height: 43px; margin: 0 0 1rem; color: var(--muted); font-size: .86rem; line-height: 1.55; }
        div[data-testid="stPageLink"] a {
            width: 100%;
            justify-content: center;
            border: 1px solid #BED1FF;
            border-radius: 9px;
            color: #1746A2;
            font-weight: 700;
        }
        div[data-testid="stPageLink"] a:hover { border-color: var(--blue); background: #EEF4FF; }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <section class="hero">
        <div class="eyebrow">INTELLIGENT CREDIT DECISIONS</div>
        <h1>Make lending decisions with clarity.</h1>
        <p>Score applicants, understand the drivers behind every decision, and keep a clear view of portfolio risk—all from one credit intelligence workspace.</p>
        <div class="hero-badge">● Model online &nbsp;|&nbsp; LightGBM risk engine</div>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div class='section-kicker'>Portfolio snapshot</div>", unsafe_allow_html=True)
st.markdown("<div class='section-subtitle'>A concise view of the model and credit policy currently guiding decisions.</div>", unsafe_allow_html=True)

metrics = [
    ("▦", "Applications analysed", "307,511", "Historical applications in the training population"),
    ("◌", "Model discrimination", "0.7855 AUC", "<span class='positive'>Strong separation</span> between risk groups"),
    ("◈", "Approval threshold", "< 30%", "Applicants below this probability are approved"),
    ("↗", "False alarm rate", "< 10%", "Designed to keep unnecessary declines low"),
]
metric_columns = st.columns(4)
for column, (icon, label, value, note) in zip(metric_columns, metrics):
    with column:
        st.markdown(
            f"""<div class='metric-card'>
                <div class='metric-icon'>{icon}</div>
                <div class='metric-label'>{label}</div>
                <div class='metric-value'>{value}</div>
                <div class='metric-note'>{note}</div>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown("<div class='section-kicker'>Decision policy</div>", unsafe_allow_html=True)
risk_columns = st.columns(3)
risk_content = [
    ("approve", "Approve", "Default probability below 30%", "Low-risk applications can move forward with confidence."),
    ("review", "Manual review", "Default probability from 30% to 67%", "Surface these cases for an underwriter's judgement."),
    ("reject", "Decline", "Default probability above 67%", "High-risk applications exceed the production threshold."),
]
for column, (style, title, range_text, description) in zip(risk_columns, risk_content):
    with column:
        st.markdown(
            f"""<div class='risk-card {style}'>
                <div class='risk-line'></div>
                <h3>{title}</h3>
                <p><b>{range_text}</b><br>{description}</p>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown("<div class='section-kicker'>Start here</div>", unsafe_allow_html=True)
st.markdown("<div class='section-subtitle'>Choose the workflow that matches the decision you need to make.</div>", unsafe_allow_html=True)

actions = [
    ("🔍", "Assess an applicant", "Enter a customer's details and receive an explainable risk decision.", "pages/2_Single_Prediction.py", "Open single prediction"),
    ("📁", "Score a portfolio", "Upload a CSV, validate it, and generate decisions in one batch.", "pages/3_Batch_Prediction.py", "Open batch prediction"),
    ("📊", "Explore portfolio risk", "Review business KPIs, risk distribution, and model performance.", "pages/1_Executive_Dashboard.py", "Open executive dashboard"),
]
action_columns = st.columns(3)
for column, (icon, title, description, page, label) in zip(action_columns, actions):
    with column:
        st.markdown(
            f"""<div class='action-card'>
                <div class='metric-icon'>{icon}</div>
                <h3>{title}</h3>
                <p>{description}</p>
            </div>""",
            unsafe_allow_html=True,
        )
        st.page_link(page, label=label, icon="→")

