"""Custom fintech CSS design system for BasketWise AI (Streamlit)."""

from __future__ import annotations

import streamlit as st

from src.config import PALETTE


def inject_styles() -> None:
    """Inject refined white/soft beige + deep forest green + soft mint styling."""
    st.markdown(
        f"""
        <style>
        /* Typography */
        @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {{
            --bw-forest: {PALETTE['forest']};
            --bw-forest-mid: {PALETTE['forest_mid']};
            --bw-mint-bg: {PALETTE['mint_bg']};
            --bw-mint-border: {PALETTE['mint_border']};
            --bw-mint-ink: {PALETTE['drop']};
            --bw-beige: {PALETTE['beige_bg']};
            --bw-beige-alt: {PALETTE['beige_alt']};
            --bw-card: {PALETTE['card_bg']};
            --bw-border: {PALETTE['border']};
            --bw-text: {PALETTE['text_primary']};
            --bw-muted: {PALETTE['text_secondary']};
            --bw-rise: {PALETTE['rise']};
            --bw-rise-bg: {PALETTE['rise_bg']};
        }}

        html, body, [class*="css"] {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            color: var(--bw-text);
        }}

        /* App canvas */
        .stApp {{
            background-color: var(--bw-beige);
        }}

        .main .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1240px;
        }}

        /* Hide default Streamlit footer/menu clutter while keeping deploy accessible cleanly */
        #MainMenu {{ visibility: hidden; }}
        footer {{ visibility: hidden; }}
        header[data-testid="stHeader"] {{
            background: rgba(246, 243, 236, 0.85);
            backdrop-filter: blur(8px);
        }}

        /* Sidebar styling */
        section[data-testid="stSidebar"] {{
            background-color: #FFFFFF;
            border-right: 1px solid var(--bw-border);
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding-top: 1.25rem;
        }}

        /* Brand mark */
        .bw-brand {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 0.25rem;
        }}
        .bw-logo-mark {{
            width: 34px;
            height: 34px;
            border-radius: 10px;
            background: linear-gradient(145deg, {PALETTE['forest']} 0%, {PALETTE['forest_soft']} 100%);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            color: #FFFFFF;
            font-weight: 800;
            font-size: 15px;
            letter-spacing: -0.02em;
            box-shadow: 0 4px 10px rgba(20, 61, 43, 0.18);
            flex-shrink: 0;
        }}
        .bw-brand-name {{
            font-weight: 800;
            font-size: 1.08rem;
            color: var(--bw-forest);
            letter-spacing: -0.02em;
            line-height: 1.1;
        }}
        .bw-brand-sub {{
            font-size: 0.72rem;
            color: var(--bw-muted);
            font-weight: 500;
        }}

        /* Elevated cards */
        .bw-card {{
            background: var(--bw-card);
            border: 1px solid var(--bw-border);
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 1px 2px rgba(20, 61, 43, 0.04), 0 8px 22px rgba(20, 61, 43, 0.03);
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
            height: 100%;
        }}
        .bw-card:hover {{
            border-color: #D4CEC1;
            box-shadow: 0 4px 10px rgba(20, 61, 43, 0.06), 0 14px 28px rgba(20, 61, 43, 0.05);
        }}

        /* KPI cards */
        .bw-kpi {{
            background: #FFFFFF;
            border: 1px solid var(--bw-border);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 1px 2px rgba(20, 61, 43, 0.04), 0 6px 18px rgba(20, 61, 43, 0.03);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}
        .bw-kpi:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(20, 61, 43, 0.07);
        }}
        .bw-kpi-featured {{
            background: linear-gradient(155deg, {PALETTE['forest']} 0%, {PALETTE['forest_mid']} 100%);
            border: 1px solid {PALETTE['forest']};
            color: #FFFFFF;
        }}
        .bw-kpi-label {{
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--bw-muted);
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.45rem;
        }}
        .bw-kpi-featured .bw-kpi-label {{
            color: #CDE6D8;
        }}
        .bw-kpi-value {{
            font-size: 1.72rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: var(--bw-text);
            line-height: 1.15;
            margin-bottom: 0.4rem;
            font-variant-numeric: tabular-nums;
        }}
        .bw-kpi-featured .bw-kpi-value {{
            color: #FFFFFF;
        }}
        .bw-kpi-sub {{
            font-size: 0.79rem;
            color: var(--bw-muted);
            display: flex;
            align-items: center;
            gap: 6px;
            flex-wrap: wrap;
        }}
        .bw-kpi-featured .bw-kpi-sub {{
            color: #D9EDE2;
        }}

        /* Status pills */
        .bw-pill {{
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.73rem;
            font-weight: 600;
            letter-spacing: 0.01em;
            white-space: nowrap;
        }}
        .bw-pill-mint {{
            background: var(--bw-mint-bg);
            color: var(--bw-mint-ink);
        }}
        .bw-pill-rise {{
            background: var(--bw-rise-bg);
            color: var(--bw-rise);
        }}
        .bw-pill-neutral {{
            background: {PALETTE['neutral_bg']};
            color: {PALETTE['neutral']};
        }}
        .bw-pill-amber {{
            background: {PALETTE['amber_bg']};
            color: {PALETTE['amber']};
        }}
        .bw-pill-forest-inv {{
            background: rgba(255, 255, 255, 0.16);
            color: #FFFFFF;
        }}

        /* Section headers */
        .bw-page-header {{
            margin-bottom: 1.25rem;
        }}
        .bw-page-title {{
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: var(--bw-forest);
            margin: 0;
            line-height: 1.2;
        }}
        .bw-page-subtitle {{
            font-size: 0.94rem;
            color: var(--bw-muted);
            margin: 0.3rem 0 0 0;
        }}

        /* Demo disclaimer strip */
        .bw-demo-banner {{
            background: #EFEAE0;
            border: 1px solid #DFD7C8;
            border-radius: 12px;
            padding: 0.65rem 1rem;
            font-size: 0.81rem;
            color: #4A5751;
            margin-bottom: 1.15rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .bw-demo-tag {{
            background: #FFFFFF;
            border: 1px solid #D5CCBC;
            color: var(--bw-forest);
            font-weight: 700;
            font-size: 0.7rem;
            padding: 2px 8px;
            border-radius: 999px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        /* Landing hero typography */
        .bw-hero-title {{
            font-family: 'DM Serif Display', Georgia, serif;
            font-size: clamp(2.3rem, 4.4vw, 3.65rem);
            font-weight: 400;
            line-height: 1.07;
            letter-spacing: -0.02em;
            color: var(--bw-forest);
            margin: 0.5rem 0 1rem 0;
        }}
        .bw-hero-lead {{
            font-size: 1.06rem;
            line-height: 1.65;
            color: var(--bw-muted);
            max-width: 540px;
            margin-bottom: 1.5rem;
        }}

        /* Formula callout */
        .bw-formula-box {{
            background: linear-gradient(180deg, #FBF9F4 0%, #FFFFFF 100%);
            border: 1px solid var(--bw-border);
            border-radius: 14px;
            padding: 1.05rem 1.25rem;
            margin-bottom: 1rem;
        }}
        .bw-formula-math {{
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 0.9rem;
            color: var(--bw-forest);
            font-weight: 600;
            background: var(--bw-mint-bg);
            border: 1px solid var(--bw-mint-border);
            padding: 0.65rem 0.9rem;
            border-radius: 10px;
            overflow-x: auto;
            margin: 0.45rem 0;
        }}

        /* Primary buttons */
        .stButton > button[kind="primary"] {{
            background-color: var(--bw-forest) !important;
            border: 1px solid var(--bw-forest) !important;
            color: #FFFFFF !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.52rem 1.2rem !important;
            box-shadow: 0 2px 6px rgba(20, 61, 43, 0.16) !important;
            transition: all 0.18s ease !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            background-color: var(--bw-forest-mid) !important;
            transform: translateY(-1px);
            box-shadow: 0 6px 14px rgba(20, 61, 43, 0.22) !important;
        }}
        .stButton > button[kind="secondary"] {{
            background-color: #FFFFFF !important;
            border: 1px solid var(--bw-border) !important;
            color: var(--bw-forest) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.52rem 1.15rem !important;
            transition: all 0.18s ease !important;
        }}
        .stButton > button[kind="secondary"]:hover {{
            border-color: var(--bw-forest) !important;
            background-color: var(--bw-mint-bg) !important;
        }}

        /* Navigation radio pills inside sidebar */
        section[data-testid="stSidebar"] div[role="radiogroup"] label {{
            padding: 0.52rem 0.78rem !important;
            border-radius: 10px !important;
            margin-bottom: 0.18rem !important;
            transition: background-color 0.15s ease;
            border: 1px solid transparent;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
            background-color: var(--bw-beige);
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
            background-color: var(--bw-mint-bg) !important;
            border-color: var(--bw-mint-border) !important;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {{
            color: var(--bw-forest) !important;
            font-weight: 700 !important;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{
            display: none;
        }}

        /* Dataframes & inputs */
        div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid var(--bw-border);
            background: #FFFFFF;
        }}
        div[data-testid="stFileUploader"] {{
            background: #FFFFFF;
            border: 1.5px dashed #B9C8BF;
            border-radius: 16px;
            padding: 0.85rem;
        }}

        /* Item list rows */
        .bw-mover-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.72rem 0;
            border-bottom: 1px solid #F0EBE1;
            gap: 12px;
        }}
        .bw-mover-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}
        .bw-mover-name {{
            font-weight: 600;
            font-size: 0.89rem;
            color: var(--bw-text);
        }}
        .bw-mover-meta {{
            font-size: 0.76rem;
            color: var(--bw-muted);
        }}

        /* Footer */
        .bw-footer {{
            border-top: 1px solid var(--bw-border);
            margin-top: 3rem;
            padding: 1.5rem 0 0.5rem 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
            font-size: 0.82rem;
            color: var(--bw-muted);
        }}

        /* Responsive tweaks */
        @media (max-width: 768px) {{
            .main .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
            }}
            .bw-kpi-value {{
                font-size: 1.4rem;
            }}
            .bw-page-title {{
                font-size: 1.42rem;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, badge_text: str | None = None) -> None:
    """Render a consistent editorial page header."""
    badge_html = (
        f'<span class="bw-pill bw-pill-mint" style="margin-bottom:0.45rem;">{badge_text}</span>'
        if badge_text
        else ""
    )
    st.markdown(
        f"""
        <div class="bw-page-header">
            {badge_html}
            <h1 class="bw-page-title">{title}</h1>
            <p class="bw-page-subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def demo_banner(text: str) -> None:
    """Render a subtle, honest demo-data notice bar."""
    st.markdown(
        f"""
        <div class="bw-demo-banner">
            <span>{text}</span>
            <span class="bw-demo-tag">Demo Data</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(
    label: str,
    value: str,
    sub_text: str,
    pill_text: str | None = None,
    pill_variant: str = "mint",
    featured: bool = False,
) -> None:
    """Render a fintech KPI card."""
    card_cls = "bw-kpi bw-kpi-featured" if featured else "bw-kpi"
    pill_cls = f"bw-pill bw-pill-{pill_variant}"
    pill_html = f'<span class="{pill_cls}">{pill_text}</span>' if pill_text else ""
    st.markdown(
        f"""
        <div class="{card_cls}">
            <div class="bw-kpi-label">{label}</div>
            <div class="bw-kpi-value">{value}</div>
            <div class="bw-kpi-sub">{pill_html}<span>{sub_text}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
