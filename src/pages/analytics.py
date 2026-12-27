"""Inflation Analytics Page — Exact Laspeyres Fixed-Basket Index & India CPI comparison."""

from __future__ import annotations

import streamlit as st

from src.charts import (
    basket_index_level_chart,
    category_inflation_bar_chart,
    contribution_bar_chart,
    inflation_trend_chart,
)
from src.config import DEMO_CPI_NOTE
from src.database import get_available_months, get_cpi_df, get_price_history_df
from src.inflation import (
    compute_category_contributions,
    compute_monthly_basket_index,
    compute_product_contributions,
)
from src.styles import demo_banner, kpi_card, page_header


def render() -> None:
    """Render the fixed-base Laspeyres inflation analytics page."""
    page_header(
        "Inflation Analytics",
        "Measure your true personal grocery inflation using a fixed base-period basket and compare it cleanly against India’s CPI benchmark.",
        badge_text="Laspeyres Index Engine",
    )
    demo_banner(DEMO_CPI_NOTE)

    months = get_available_months()
    if len(months) < 2:
        st.info("Add price observations for at least two months to calculate personal basket inflation.")
        return

    hist_df = get_price_history_df()
    cpi_df = get_cpi_df()

    sc1, sc2 = st.columns(2)
    with sc1:
        base_month = st.selectbox("Base Period (Index = 100)", months, index=0, key="an_base")
    with sc2:
        valid_curr = [m for m in months if m >= base_month]
        curr_month = st.selectbox("Comparison Period", valid_curr, index=len(valid_curr) - 1, key="an_curr")

    index_df = compute_monthly_basket_index(hist_df, base_month=base_month, cpi_df=cpi_df)
    contrib_df = compute_product_contributions(hist_df, base_month=base_month, current_month=curr_month)
    cat_contrib_df = compute_category_contributions(contrib_df)

    curr_row = index_df[index_df["month"] == curr_month].iloc[0]
    basket_cost = float(curr_row["basket_cost"])
    base_cost = float(curr_row["base_cost"])
    basket_idx = float(curr_row["basket_index"])
    personal_inf = float(curr_row["personal_inflation"])
    cpi_inf = float(curr_row["cpi_inflation"]) if curr_row["cpi_inflation"] == curr_row["cpi_inflation"] else 0.0
    gap = personal_inf - cpi_inf

    # Formula transparency box with live numbers substituted
    st.markdown(
        f"""
        <div class="bw-formula-box">
            <div style="font-size:0.78rem;font-weight:700;color:#2E7D5B;text-transform:uppercase;letter-spacing:0.05em;">
                Fixed-Base Laspeyres Basket Formula (Live Calculation)
            </div>
            <div class="bw-formula-math">
                Basket Index = (Σ Pₜ × Q₀) / (Σ P₀ × Q₀) × 100 = (₹{basket_cost:,.2f} / ₹{base_cost:,.2f}) × 100 = <strong>{basket_idx:.2f}</strong>
            </div>
            <div class="bw-formula-math">
                Personal Inflation = Basket Index − 100 = {basket_idx:.2f} − 100 = <strong>{personal_inf:+.2f}%</strong>
                &nbsp;|&nbsp; Sum of item contributions: <strong>{contrib_df['inflation_contribution_pp'].sum():+.2f} pp</strong>
            </div>
            <div style="font-size:0.8rem;color:#55645D;margin-top:0.25rem;">
                Base quantities (Q₀) are held fixed from <strong>{base_month}</strong> so higher spending from buying extra items is never confused with price inflation.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Headline Comparison KPIs (Personal vs Official CPI clearly distinguished)
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        kpi_card(
            "Personal Basket Index",
            f"{basket_idx:.2f}",
            f"{base_month} = 100.0",
            pill_text=f"{personal_inf:+.2f}%",
            pill_variant="forest-inv",
            featured=True,
        )
    with k2:
        kpi_card(
            "Personal Grocery Inflation",
            f"{personal_inf:+.2f}%",
            f"Your basket ({base_month} → {curr_month})",
            pill_text=f"₹{basket_cost - base_cost:+,.0f}/mo",
            pill_variant="rise" if personal_inf > 0 else "mint",
        )
    with k3:
        kpi_card(
            "India CPI Benchmark (Demo)",
            f"{cpi_inf:+.2f}%",
            "Illustrative headline CPI",
            pill_text="Demo Ref",
            pill_variant="amber",
        )
    with k4:
        kpi_card(
            "Gap vs CPI Benchmark",
            f"{gap:+.2f} pp",
            "Personal minus Headline CPI",
            pill_text="Higher" if gap > 0 else "Lower",
            pill_variant="rise" if gap > 0 else "mint",
        )

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Two charts: Inflation % comparison and raw Index level
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            """<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Personal Inflation vs India CPI (Demo)</div>
                <div style="font-size:0.8rem;color:#7A8780;">Cumulative % change from selected base period</div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(inflation_trend_chart(index_df, show_cpi=True), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(
            """<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Basket Index Level (Base = 100)</div>
                <div style="font-size:0.8rem;color:#7A8780;">Rebased household cost index vs headline benchmark</div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(basket_index_level_chart(index_df, height=330), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Contributions breakdown
    r1, r2 = st.columns([1.15, 0.95], gap="medium")
    with r1:
        st.markdown(
            f"""<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Top Contributors to Basket Inflation</div>
                <div style="font-size:0.8rem;color:#7A8780;">Exact percentage-point (pp) impact accounting for basket weight & price jump</div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(contribution_bar_chart(contrib_df), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with r2:
        st.markdown(
            """<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Inflation by Grocery Category</div>
                <div style="font-size:0.8rem;color:#7A8780;">Category-level % change vs base period</div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(category_inflation_bar_chart(cat_contrib_df, height=380), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Full reconciliation table
    st.markdown('<div class="bw-card">', unsafe_allow_html=True)
    st.markdown(f"#### Product-Wise Price Changes & Exact Contribution ({base_month} → {curr_month})")
    st.caption("Notice that Basket Weights sum to ~100% and Inflation Contributions sum precisely to your Personal Inflation rate.")
    display = contrib_df[
        [
            "name", "category", "base_qty", "base_price", "current_price",
            "price_change_pct", "basket_weight_pct", "inflation_contribution_pp", "spend_delta",
        ]
    ].rename(
        columns={
            "name": "Product",
            "category": "Category",
            "base_qty": "Q₀",
            "base_price": "P₀ (₹)",
            "current_price": "Pₜ (₹)",
            "price_change_pct": "Price Δ (%)",
            "basket_weight_pct": "Weight (%)",
            "inflation_contribution_pp": "Contrib (pp)",
            "spend_delta": "Cost Impact (₹/mo)",
        }
    )
    st.dataframe(
        display,
        width='stretch',
        hide_index=True,
        column_config={
            "P₀ (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Pₜ (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Price Δ (%)": st.column_config.NumberColumn(format="%+.1f%%"),
            "Weight (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Contrib (pp)": st.column_config.NumberColumn(format="%+.2f"),
            "Cost Impact (₹/mo)": st.column_config.NumberColumn(format="%+.0f"),
        },
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # Monthly series table
    with st.expander("View Monthly Basket Index & CPI Comparison Table", expanded=False):
        m_disp = index_df[
            [
                "month", "basket_cost", "basket_index", "personal_inflation",
                "mom_change", "cpi_inflation", "food_cpi_inflation", "gap_vs_cpi",
            ]
        ].rename(
            columns={
                "month": "Month",
                "basket_cost": "Basket Cost (₹)",
                "basket_index": "Basket Index",
                "personal_inflation": "Personal Infl (%)",
                "mom_change": "MoM Δ (%)",
                "cpi_inflation": "Headline CPI Demo (%)",
                "food_cpi_inflation": "Food CPI Demo (%)",
                "gap_vs_cpi": "Gap vs CPI (pp)",
            }
        )
        st.dataframe(m_disp, width='stretch', hide_index=True)
