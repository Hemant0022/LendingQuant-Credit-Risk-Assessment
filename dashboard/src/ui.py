"""Shared presentation helpers for the LendingQuant Streamlit experience."""

import streamlit as st


def apply_page_theme() -> None:
    """Apply the shared visual language to each dashboard page."""
    st.markdown(
        """
        <style>
            :root {
                --lq-navy: #0B132B;
                --lq-ink: #17233F;
                --lq-blue: #2563EB;
                --lq-teal: #14B8A6;
                --lq-mist: #F5F8FF;
                --lq-line: #E5EAF4;
                --lq-muted: #65728C;
            }
            .stApp { background: var(--lq-mist); }
            #MainMenu, footer { visibility: hidden; }
            .block-container { max-width: 1380px; padding-top: 1.65rem; padding-bottom: 3rem; }
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, #0B132B 0%, #101E42 100%);
                border-right: 1px solid rgba(255,255,255,.08);
            }
            [data-testid="stSidebar"] * { color: #F8FAFC !important; }
            [data-testid="stSidebarNav"]::before {
                content: "LENDINGQUANT\\A Credit intelligence";
                display: block; white-space: pre-line;
                padding: 1.25rem 1.45rem 1.05rem; margin-bottom: .65rem;
                color: #FFFFFF !important; font-size: 1.05rem; font-weight: 800;
                letter-spacing: .08em; line-height: 1.65;
            }
            [data-testid="stSidebarNav"]::after {
                content: "MODEL v1.0  •  HEALTHY"; display: inline-block;
                margin: .15rem 1.35rem 1.1rem; padding: .35rem .55rem;
                border: 1px solid rgba(45, 212, 191, .38); border-radius: 999px;
                color: #5EEAD4 !important; font-size: .63rem; font-weight: 700; letter-spacing: .08em;
            }
            .lq-header {
                padding: 1.6rem 1.85rem; margin-bottom: 1.55rem; border-radius: 18px;
                background: linear-gradient(105deg, #0B132B 0%, #17346F 100%);
                box-shadow: 0 14px 32px rgba(15, 35, 78, .16); color: #FFFFFF;
            }
            .lq-eyebrow { color: #7DD3FC; font-size: .71rem; font-weight: 800; letter-spacing: .13em; }
            .lq-header h1 { margin: .35rem 0 .35rem; color: #FFFFFF; font-size: 2rem; line-height: 1.15; }
            .lq-header p { margin: 0; color: #DCE7FF; font-size: .94rem; }
            .lq-section { margin: 1.65rem 0 .7rem; color: var(--lq-ink); font-size: 1.1rem; font-weight: 800; }
            [data-testid="stMetric"] {
                padding: 1rem 1.1rem; border: 1px solid var(--lq-line); border-radius: 14px;
                background: #FFFFFF; box-shadow: 0 6px 18px rgba(31, 52, 94, .05);
            }
            [data-testid="stMetricLabel"] { color: var(--lq-muted); font-size: .76rem; font-weight: 700; letter-spacing: .035em; text-transform: uppercase; }
            [data-testid="stMetricValue"] { color: var(--lq-ink); font-weight: 800; }
            [data-testid="stDataFrame"], [data-testid="stTable"] {
                border: 1px solid var(--lq-line); border-radius: 12px; overflow: hidden;
            }
            [data-testid="stFileUploader"] {
                padding: .65rem; border: 1.5px dashed #A9BFEF; border-radius: 14px; background: #FFFFFF;
            }
            .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
                border: 0; border-radius: 9px; color: #FFFFFF; font-weight: 700;
                background: linear-gradient(90deg, #2563EB, #1D4ED8);
                box-shadow: 0 7px 14px rgba(37, 99, 235, .18);
            }
            .stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
                color: #FFFFFF; border: 0; transform: translateY(-1px);
            }
            [data-testid="stExpander"] { border: 1px solid var(--lq-line); border-radius: 12px; background: #FFFFFF; }
            [data-baseweb="tab-list"] { gap: .35rem; }
            [data-baseweb="tab"] { border-radius: 8px 8px 0 0; font-weight: 700; }
            .lq-steps { display: flex; gap: .55rem; flex-wrap: wrap; margin: -.25rem 0 1.4rem; }
            .lq-step { padding: .45rem .7rem; border-radius: 999px; background: #E8EEFB; color: #36518C; font-size: .75rem; font-weight: 700; }
            .lq-step-active { background: #DBEAFE; color: #1D4ED8; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(eyebrow: str, title: str, subtitle: str, icon: str) -> None:
    st.markdown(
        f"""<section class="lq-header">
            <div class="lq-eyebrow">{icon} &nbsp;{eyebrow.upper()}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </section>""",
        unsafe_allow_html=True,
    )


def section_heading(title: str) -> None:
    st.markdown(f"<div class='lq-section'>{title}</div>", unsafe_allow_html=True)


def workflow_steps(*steps: str, active: int = 0) -> None:
    chips = "".join(
        f"<span class='lq-step {'lq-step-active' if index == active else ''}'>{index + 1}. {step}</span>"
        for index, step in enumerate(steps)
    )
    st.markdown(f"<div class='lq-steps'>{chips}</div>", unsafe_allow_html=True)


def render_chart(fig, **kwargs) -> None:
    """Render a Plotly chart with the dashboard's shared chart treatment."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color="#334155"),
        title_font=dict(color="#17233F", size=17),
        margin=dict(t=55, r=25, b=40, l=45),
        hoverlabel=dict(bgcolor="#0B132B", font_color="#FFFFFF"),
    )
    fig.update_xaxes(gridcolor="#E8EDF6", zerolinecolor="#E8EDF6")
    fig.update_yaxes(gridcolor="#E8EDF6", zerolinecolor="#E8EDF6")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, **kwargs)
