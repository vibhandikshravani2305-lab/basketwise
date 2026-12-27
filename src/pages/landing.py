"""Landing Page for BasketWise AI."""

from __future__ import annotations

import os

import streamlit as st

from src.config import APP_NAME, APP_TAGLINE, DEMO_DATASET_NOTE
from src.database import get_monthly_spending_df, get_price_history_df, get_products_df
from src.inflation import compute_monthly_basket_index


def render(navigate_to) -> None:
    """Render the startup-grade BasketWise AI landing page."""
    products_df = get_products_df()
    spend_df = get_monthly_spending_df()
    hist_df = get_price_history_df()

    n_products = len(products_df)
    total_spend = float(spend_df["total_spend"].sum()) if not spend_df.empty else 0.0
    months = sorted(hist_df["month"].unique()) if not hist_df.empty else []
    latest_inf = 0.0
    if len(months) >= 2:
        idx_df = compute_monthly_basket_index(hist_df, months[0])
        if not idx_df.empty:
            latest_inf = float(idx_df.iloc[-1]["personal_inflation"])

    # Hero Section
    left, right = st.columns([1.15, 1.0], gap="large")
    with left:
        st.markdown(
            f"""
            <div style="padding-top:1.4rem;">
                <div class="bw-brand" style="margin-bottom:0.85rem;">
                    <span class="bw-logo-mark">B</span>
                    <div>
                        <div class="bw-brand-name">{APP_NAME}</div>
                        <div class="bw-brand-sub">{APP_TAGLINE}</div>
                    </div>
                </div>
                <h1 class="bw-hero-title">Your Grocery Bills Tell a Bigger Story.</h1>
                <p class="bw-hero-lead">
                    Turn everyday supermarket and quick-commerce bills into clear personal inflation insights.
                    Track every staple in ₹ INR, measure your real household basket cost using a fixed-base
                    index, and compare it transparently with India’s CPI benchmark.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        cta1, cta2, _ = st.columns([1.05, 1.25, 0.8])
        with cta1:
            if st.button("Get Started →", type="primary", width='stretch', key="lp_get_started"):
                navigate_to("Upload Receipt")
        with cta2:
            if st.button("Explore Dashboard", type="secondary", width='stretch', key="lp_explore_dash"):
                navigate_to("Dashboard")

        st.markdown(
            f"""
            <div style="margin-top:1.5rem;display:flex;gap:1.6rem;flex-wrap:wrap;color:#55645D;font-size:0.83rem;">
                <div><strong style="color:#143D2B;">✓</strong> Built for Indian households (₹ INR)</div>
                <div><strong style="color:#143D2B;">✓</strong> Exact Laspeyres basket math</div>
                <div><strong style="color:#143D2B;">✓</strong> Local SQLite privacy</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        hero_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "assets",
            "hero.jpg",
        )
        st.markdown('<div style="padding-top:0.9rem;">', unsafe_allow_html=True)
        if os.path.exists(hero_path):
            st.image(hero_path, width='stretch')
        st.markdown(
            f"""
            <div class="bw-card" style="margin-top:-0.5rem;padding:0.95rem 1.15rem;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
                    <div>
                        <div style="font-size:0.72rem;color:#7A8780;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;">Demo Household Snapshot</div>
                        <div style="font-size:1.25rem;font-weight:800;color:#143D2B;">+{latest_inf:.2f}% Personal Inflation</div>
                    </div>
                    <span class="bw-pill bw-pill-mint">Base = Jan 2026</span>
                </div>
            </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Stats Row
    st.markdown("<div style='height:2.2rem;'></div>", unsafe_allow_html=True)
    s1, s2, s3, s4 = st.columns(4, gap="medium")
    with s1:
        st.markdown(
            f"""<div class="bw-card" style="text-align:center;">
                <div style="font-size:1.75rem;font-weight:800;color:#143D2B;">{n_products}</div>
                <div style="font-size:0.82rem;color:#55645D;margin-top:0.2rem;">Staple Products Tracked</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""<div class="bw-card" style="text-align:center;">
                <div style="font-size:1.75rem;font-weight:800;color:#143D2B;">₹{total_spend:,.0f}</div>
                <div style="font-size:0.82rem;color:#55645D;margin-top:0.2rem;">12-Month Demo Spend Logged</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""<div class="bw-card" style="text-align:center;">
                <div style="font-size:1.75rem;font-weight:800;color:#143D2B;">{latest_inf:+.1f}%</div>
                <div style="font-size:0.82rem;color:#55645D;margin-top:0.2rem;">Personal Basket Inflation</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with s4:
        st.markdown(
            """<div class="bw-card" style="text-align:center;">
                <div style="font-size:1.75rem;font-weight:800;color:#143D2B;">100%</div>
                <div style="font-size:0.82rem;color:#55645D;margin-top:0.2rem;">Local SQLite Data Control</div>
            </div>""",
            unsafe_allow_html=True,
        )

    # Feature Highlights
    st.markdown(
        """
        <div style="margin-top:2.8rem;margin-bottom:1.1rem;">
            <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#2E7D5B;">Why BasketWise AI</div>
            <h2 style="font-size:1.65rem;font-weight:800;letter-spacing:-0.03em;color:#143D2B;margin:0.2rem 0 0 0;">Built for real kitchen budgets, not abstract indices</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    f1, f2, f3 = st.columns(3, gap="medium")
    features = [
        (
            "01 · Receipt Scanning",
            "Receipt-to-Basket Workflow",
            "Upload JPG, PNG, or PDF bills from DMart, Reliance Smart, BigBasket, Blinkit, or Zepto. Verify every extracted item in an editable table before saving.",
        ),
        (
            "02 · True Inflation Math",
            "Fixed-Base Laspeyres Index",
            "Separates price inflation from buying more items. Hold base-period quantities fixed so you see the exact percentage rise in your household’s grocery bill.",
        ),
        (
            "03 · Actionable Savings",
            "Clear Household Insights",
            "Spot which product pushed your bill up most, catch items whose prices actually cooled down, and compare smart store-brand or bulk swaps in ₹ INR.",
        ),
    ]
    for col, (eyebrow, title, desc) in zip((f1, f2, f3), features):
        with col:
            st.markdown(
                f"""
                <div class="bw-card">
                    <div style="font-size:0.74rem;font-weight:700;color:#2E7D5B;letter-spacing:0.04em;margin-bottom:0.45rem;">{eyebrow}</div>
                    <div style="font-size:1.06rem;font-weight:700;color:#143D2B;margin-bottom:0.45rem;">{title}</div>
                    <div style="font-size:0.89rem;color:#55645D;line-height:1.58;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # How it Works
    st.markdown(
        """
        <div style="margin-top:2.8rem;margin-bottom:1.1rem;">
            <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#2E7D5B;">How It Works</div>
            <h2 style="font-size:1.65rem;font-weight:800;letter-spacing:-0.03em;color:#143D2B;margin:0.2rem 0 0 0;">From paper receipt to personal inflation in three steps</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    h1, h2, h3 = st.columns(3, gap="medium")
    steps = [
        ("Step 1", "Upload your grocery bill", "Drop in a photo or PDF receipt—or load a demo bill during your presentation—to extract product names, quantities, and unit rates."),
        ("Step 2", "Review & save to basket", "Fix any OCR typo in one click. BasketWise AI automatically stores receipts in SQLite and updates monthly price history."),
        ("Step 3", "Compare & save every month", "Watch your dashboard, Laspeyres index, category breakdown, and CPI comparison chart refresh instantly with every bill."),
    ]
    for col, (tag, title, desc) in zip((h1, h2, h3), steps):
        with col:
            st.markdown(
                f"""
                <div class="bw-card" style="background:#FBF9F4;">
                    <span class="bw-pill bw-pill-mint" style="margin-bottom:0.65rem;">{tag}</span>
                    <div style="font-size:1.02rem;font-weight:700;color:#143D2B;margin-bottom:0.4rem;">{title}</div>
                    <div style="font-size:0.87rem;color:#55645D;line-height:1.55;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Bottom honesty note & footer
    st.markdown(
        f"""
        <div class="bw-demo-banner" style="margin-top:2.2rem;">
            <span><strong>Transparency Note:</strong> {DEMO_DATASET_NOTE} Official India CPI comparison values are illustrative demo benchmarks until connected to a live data source.</span>
            <span class="bw-demo-tag">Mini-Project Demo</span>
        </div>
        <div class="bw-footer">
            <div><strong style="color:#143D2B;">BasketWise AI</strong> · {APP_TAGLINE}</div>
            <div>Python · Streamlit · Pandas · NumPy · SQLite · Plotly · OCR</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
