"""BasketWise AI — Personal Grocery Inflation Tracking Platform.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import os
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st

from src.config import APP_NAME, APP_TAGLINE
from src.database import init_db, reset_demo_data
from src.pages import analytics, basket, dashboard, insights, landing, upload
from src.styles import inject_styles

st.set_page_config(
    page_title=f"{APP_NAME} — {APP_TAGLINE}",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_PAGES = [
    "Home",
    "Dashboard",
    "Upload Receipt",
    "My Grocery Basket",
    "Inflation Analytics",
    "Insights & Recommendations",
]


def navigate_to(page_name: str) -> None:
    """Programmatic navigation helper shared with landing page CTAs."""
    if page_name in NAV_PAGES:
        st.session_state["active_page"] = page_name
        st.rerun()


def main() -> None:
    init_db()
    inject_styles()

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Home"

    with st.sidebar:
        st.markdown(
            f"""
            <div class="bw-brand" style="padding:0.25rem 0.25rem 0.85rem 0.25rem;border-bottom:1px solid #EFEAE0;margin-bottom:0.85rem;">
                <span class="bw-logo-mark">B</span>
                <div>
                    <div class="bw-brand-name">{APP_NAME}</div>
                    <div class="bw-brand-sub">{APP_TAGLINE}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("NAVIGATION")
        selected = st.radio(
            "Navigate",
            NAV_PAGES,
            index=NAV_PAGES.index(st.session_state["active_page"]),
            key="sidebar_nav_radio",
            label_visibility="collapsed",
        )
        st.session_state["active_page"] = selected

        st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="background:#F6F3EC;border:1px solid #E5DFD3;border-radius:12px;padding:0.85rem;font-size:0.78rem;color:#55645D;">
                <div style="font-weight:700;color:#143D2B;margin-bottom:0.25rem;">Demo Mode Active</div>
                Pre-loaded with 18 Indian grocery staples (Jan–Dec 2026) and illustrative CPI benchmarks in SQLite.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        if st.button("Reset Demo Data", type="secondary", width='stretch'):
            reset_demo_data()
            st.toast("Demo dataset restored.", icon="✅")
            st.rerun()

    page = st.session_state["active_page"]
    if page == "Home":
        landing.render(navigate_to)
    elif page == "Dashboard":
        dashboard.render()
    elif page == "Upload Receipt":
        upload.render()
    elif page == "My Grocery Basket":
        basket.render()
    elif page == "Inflation Analytics":
        analytics.render()
    elif page == "Insights & Recommendations":
        insights.render()


if __name__ == "__main__":
    main()
