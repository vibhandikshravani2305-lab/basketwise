"""Dashboard Page for BasketWise AI."""

from __future__ import annotations

import streamlit as st

from src.charts import category_donut_chart, inflation_trend_chart, monthly_spending_chart
from src.config import DEMO_CPI_NOTE, DEMO_DATASET_NOTE
from src.database import (
    get_available_months,
    get_category_spending_df,
    get_cpi_df,
    get_monthly_spending_df,
    get_price_history_df,
    get_products_df,
)
from src.inflation import compute_monthly_basket_index, compute_product_contributions
from src.styles import demo_banner, kpi_card, page_header


def render() -> None:
    """Render the interactive executive grocery inflation dashboard."""
    page_header(
        "Dashboard",
        "Overview of your household grocery spend, personal inflation rate, and biggest price movers.",
        badge_text="Live SQLite View",
    )
    demo_banner(f"{DEMO_DATASET_NOTE} {DEMO_CPI_NOTE}")

    months = get_available_months()
    if not months:
        st.info("No grocery price data found yet. Upload a receipt or add products in My Grocery Basket to get started.")
        return

    # Date filter row
    fcol1, fcol2, fcol3 = st.columns([1.1, 1.1, 2.0])
    with fcol1:
        start_month = st.selectbox("From Month", months, index=0, key="dash_start")
    with fcol2:
        valid_ends = [m for m in months if m >= start_month]
        end_month = st.selectbox("To Month", valid_ends, index=len(valid_ends) - 1, key="dash_end")
    with fcol3:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        show_cpi = st.toggle("Overlay India CPI benchmark (demo)", value=True, key="dash_show_cpi")

    selected_months = [m for m in months if start_month <= m <= end_month]

    spend_df = get_monthly_spending_df()
    spend_filtered = spend_df[spend_df["month"].isin(selected_months)] if not spend_df.empty else spend_df
    cat_df = get_category_spending_df(months=selected_months)
    hist_df = get_price_history_df()
    products_df = get_products_df()
    cpi_df = get_cpi_df()

    index_df = compute_monthly_basket_index(hist_df, base_month=start_month, cpi_df=cpi_df)
    index_filtered = index_df[index_df["month"].isin(selected_months)] if not index_df.empty else index_df
    contrib_df = compute_product_contributions(hist_df, base_month=start_month, current_month=end_month)

    total_spend = float(spend_filtered["total_spend"].sum()) if not spend_filtered.empty else 0.0
    avg_monthly = float(spend_filtered["total_spend"].mean()) if not spend_filtered.empty else 0.0
    latest_inf = float(index_filtered.iloc[-1]["personal_inflation"]) if not index_filtered.empty else 0.0
    latest_cpi = (
        float(index_filtered.iloc[-1]["cpi_inflation"])
        if not index_filtered.empty and "cpi_inflation" in index_filtered.columns and index_filtered.iloc[-1]["cpi_inflation"] == index_filtered.iloc[-1]["cpi_inflation"]
        else None
    )
    n_products = len(products_df)
    n_receipts = int(spend_filtered["receipt_count"].sum()) if not spend_filtered.empty else 0

    # KPI Row
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        kpi_card(
            "Personal Inflation",
            f"{latest_inf:+.2f}%",
            f"vs {start_month} base",
            pill_text=f"CPI {latest_cpi:+.1f}%" if latest_cpi is not None else None,
            pill_variant="forest-inv",
            featured=True,
        )
    with k2:
        kpi_card(
            "Total Grocery Spend",
            f"₹{total_spend:,.0f}",
            f"across {n_receipts} receipts",
            pill_text=f"{len(selected_months)} mo",
            pill_variant="neutral",
        )
    with k3:
        kpi_card(
            "Avg Monthly Spend",
            f"₹{avg_monthly:,.0f}",
            "per active month",
            pill_text="INR",
            pill_variant="mint",
        )
    with k4:
        risers = int((contrib_df["price_change_pct"] > 0).sum()) if not contrib_df.empty else 0
        kpi_card(
            "Products Tracked",
            f"{n_products}",
            f"{risers} rose since {start_month}",
            pill_text="Active Basket",
            pill_variant="mint",
        )

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Primary Charts Row
    c1, c2 = st.columns([1.05, 1.0], gap="medium")
    with c1:
        st.markdown(
            """<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Monthly Grocery Spending</div>
                <div style="font-size:0.8rem;color:#7A8780;margin-bottom:0.25rem;">Actual logged receipt totals in ₹ INR</div>
            """,
            unsafe_allow_html=True,
        )
        if spend_filtered.empty:
            st.info("No receipts logged in this date range.")
        else:
            st.plotly_chart(monthly_spending_chart(spend_filtered), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(
            f"""<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Personal Inflation Trend</div>
                <div style="font-size:0.8rem;color:#7A8780;margin-bottom:0.25rem;">Fixed-base Laspeyres index (Base: {start_month} = 0%)</div>
            """,
            unsafe_allow_html=True,
        )
        if index_filtered.empty:
            st.info("Not enough price history to chart inflation trend.")
        else:
            st.plotly_chart(inflation_trend_chart(index_filtered, show_cpi=show_cpi), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Secondary Row: Biggest Increases + Category Breakdown
    b1, b2 = st.columns([1.15, 0.95], gap="medium")
    with b1:
        st.markdown(
            f"""<div class="bw-card">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                    <div>
                        <div style="font-weight:700;font-size:1rem;color:#143D2B;">Biggest Price Increases</div>
                        <div style="font-size:0.8rem;color:#7A8780;">Top movers between {start_month} and {end_month}</div>
                    </div>
                    <span class="bw-pill bw-pill-rise">Watchlist</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        if contrib_df.empty:
            st.info("Add price observations across two months to compare movers.")
        else:
            top_risers = contrib_df.sort_values("price_change_pct", ascending=False).head(6)
            rows_html = []
            for _, row in top_risers.iterrows():
                pct = float(row["price_change_pct"])
                diff = float(row["price_change"])
                pill_cls = "bw-pill-rise" if pct > 0 else ("bw-pill-mint" if pct < 0 else "bw-pill-neutral")
                rows_html.append(
                    f"""
                    <div class="bw-mover-row">
                        <div>
                            <div class="bw-mover-name">{row['name']}</div>
                            <div class="bw-mover-meta">{row['category']} · ₹{row['base_price']:,.0f} → ₹{row['current_price']:,.0f} ({row['unit']})</div>
                        </div>
                        <div style="text-align:right;white-space:nowrap;">
                            <span class="bw-pill {pill_cls}">{pct:+.1f}%</span>
                            <div class="bw-mover-meta" style="margin-top:2px;">{diff:+.0f} ₹ / unit</div>
                        </div>
                    </div>
                    """
                )
            st.markdown("".join(rows_html), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with b2:
        st.markdown(
            """<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Spending Category Breakdown</div>
                <div style="font-size:0.8rem;color:#7A8780;margin-bottom:0.25rem;">Share of total grocery expenditure</div>
            """,
            unsafe_allow_html=True,
        )
        if cat_df.empty:
            st.info("No category spending data for the selected range.")
        else:
            st.plotly_chart(category_donut_chart(cat_df), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)
