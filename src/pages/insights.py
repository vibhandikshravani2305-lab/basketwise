"""Insights & Recommendations Page for BasketWise AI."""

from __future__ import annotations

import streamlit as st

from src.charts import monthly_spending_chart
from src.database import (
    get_available_months,
    get_monthly_spending_df,
    get_price_history_df,
    get_products_df,
)
from src.inflation import (
    compute_category_contributions,
    compute_product_contributions,
    compute_swap_savings,
)
from src.styles import kpi_card, page_header


def render() -> None:
    """Render plain-language household grocery insights and savings opportunities."""
    page_header(
        "Insights & Recommendations",
        "Actionable highlights tailored to your Indian grocery basket—spot price spikes, cooling staples, and realistic savings swaps.",
        badge_text="Smart Household Brief",
    )

    months = get_available_months()
    if len(months) < 2:
        st.info("Add at least two months of grocery data to unlock personalized insights.")
        return

    base_month = months[0]
    curr_month = months[-1]

    hist_df = get_price_history_df()
    products_df = get_products_df()
    spend_df = get_monthly_spending_df()

    contrib_df = compute_product_contributions(hist_df, base_month=base_month, current_month=curr_month)
    cat_contrib_df = compute_category_contributions(contrib_df)
    swaps_df = compute_swap_savings(products_df, contrib_df)

    top_riser = contrib_df.sort_values("price_change_pct", ascending=False).iloc[0] if not contrib_df.empty else None
    top_cat = cat_contrib_df.iloc[0] if not cat_contrib_df.empty else None
    drops = contrib_df[contrib_df["price_change_pct"] < 0].sort_values("price_change_pct") if not contrib_df.empty else contrib_df
    total_monthly_saving = float(swaps_df["monthly_saving"].sum()) if not swaps_df.empty else 0.0

    # Top headline cards
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        kpi_card(
            "Potential Savings",
            f"₹{total_monthly_saving:,.0f}/mo",
            f"₹{total_monthly_saving * 12:,.0f} estimated / year",
            pill_text="Smart Swaps",
            pill_variant="forest-inv",
            featured=True,
        )
    with k2:
        if top_riser is not None:
            kpi_card(
                "Steepest Price Jump",
                f"{top_riser['price_change_pct']:+.1f}%",
                str(top_riser["name"]),
                pill_text=f"₹{top_riser['base_price']:.0f}→₹{top_riser['current_price']:.0f}",
                pill_variant="rise",
            )
    with k3:
        if top_cat is not None:
            kpi_card(
                "Top Inflation Driver",
                str(top_cat["category"]).split(" & ")[0],
                f"{top_cat['inflation_contribution_pp']:+.2f} pp of total inflation",
                pill_text=f"{top_cat['category_inflation_pct']:+.1f}%",
                pill_variant="amber",
            )
    with k4:
        kpi_card(
            "Prices Decreased",
            f"{len(drops)} items",
            f"cheaper than {base_month}",
            pill_text="Relief",
            pill_variant="mint",
        )

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Row: Biggest Risers vs Price Drops
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            f"""<div class="bw-card">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                    <div>
                        <div style="font-weight:700;font-size:1rem;color:#143D2B;">Products with Largest Increases</div>
                        <div style="font-size:0.8rem;color:#7A8780;">Price change between {base_month} and {curr_month}</div>
                    </div>
                    <span class="bw-pill bw-pill-rise">Rising</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        risers = contrib_df.sort_values("price_change_pct", ascending=False).head(5)
        rows = []
        for _, r in risers.iterrows():
            rows.append(
                f"""<div class="bw-mover-row">
                    <div>
                        <div class="bw-mover-name">{r['name']}</div>
                        <div class="bw-mover-meta">{r['category']} · Adds <strong>{r['inflation_contribution_pp']:+.2f} pp</strong> to basket inflation</div>
                    </div>
                    <div style="text-align:right;white-space:nowrap;">
                        <span class="bw-pill bw-pill-rise">{r['price_change_pct']:+.1f}%</span>
                        <div class="bw-mover-meta">₹{r['spend_delta']:+,.0f}/mo</div>
                    </div>
                </div>"""
            )
        st.markdown("".join(rows), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(
            f"""<div class="bw-card">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                    <div>
                        <div style="font-weight:700;font-size:1rem;color:#143D2B;">Products That Got Cheaper</div>
                        <div style="font-size:0.8rem;color:#7A8780;">Good candidates to stock up or shift usage</div>
                    </div>
                    <span class="bw-pill bw-pill-mint">Deflating</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        if drops.empty:
            st.info("No products decreased in price over this period.")
        else:
            drows = []
            for _, r in drops.iterrows():
                drows.append(
                    f"""<div class="bw-mover-row">
                        <div>
                            <div class="bw-mover-name">{r['name']}</div>
                            <div class="bw-mover-meta">{r['category']} · Saves <strong>₹{abs(r['spend_delta']):,.0f}/mo</strong> vs {base_month}</div>
                        </div>
                        <div style="text-align:right;white-space:nowrap;">
                            <span class="bw-pill bw-pill-mint">{r['price_change_pct']:+.1f}%</span>
                            <div class="bw-mover-meta">₹{r['base_price']:.0f} → ₹{r['current_price']:.0f}</div>
                        </div>
                    </div>"""
                )
            st.markdown("".join(drows), unsafe_allow_html=True)

        # Flat items callout
        flat = contrib_df[contrib_df["price_change_pct"] == 0]
        if not flat.empty:
            names = ", ".join(flat["name"].tolist())
            st.markdown(
                f"""<div style="margin-top:0.9rem;background:#F6F3EC;border-radius:10px;padding:0.65rem 0.85rem;font-size:0.81rem;color:#4E5C55;">
                    <strong>Price Stable:</strong> {names} stayed flat since {base_month}.
                </div>""",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Smart Alternative Swaps
    st.markdown('<div class="bw-card">', unsafe_allow_html=True)
    st.markdown("#### Potential Savings Through Alternative Products")
    st.caption("Illustrative household swap suggestions based on common Indian retail pack-size and store-brand differences. Savings estimates are demo guidance.")
    if swaps_df.empty:
        st.info("No swap recommendations available for current basket.")
    else:
        top_swaps = swaps_df.head(8)[
            ["name", "current_spend", "alt_name", "saving_pct_display", "monthly_saving", "annual_saving"]
        ].rename(
            columns={
                "name": "Current Product",
                "current_spend": "Current Monthly Spend (₹)",
                "alt_name": "Suggested Alternative",
                "saving_pct_display": "Est. Saving (%)",
                "monthly_saving": "Monthly Saving (₹)",
                "annual_saving": "Annual Saving (₹)",
            }
        )
        st.dataframe(
            top_swaps,
            width='stretch',
            hide_index=True,
            column_config={
                "Current Monthly Spend (₹)": st.column_config.NumberColumn(format="₹%.0f"),
                "Est. Saving (%)": st.column_config.NumberColumn(format="%d%%"),
                "Monthly Saving (₹)": st.column_config.NumberColumn(format="₹%.0f"),
                "Annual Saving (₹)": st.column_config.NumberColumn(format="₹%.0f"),
            },
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)

    # Monthly Spending Patterns
    p1, p2 = st.columns([1.25, 0.9], gap="medium")
    with p1:
        st.markdown(
            """<div class="bw-card" style="padding-bottom:0.65rem;">
                <div style="font-weight:700;font-size:1rem;color:#143D2B;">Monthly Spending Pattern</div>
                <div style="font-size:0.8rem;color:#7A8780;">Spot peak months driven by seasonal produce or bulk refills</div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(monthly_spending_chart(spend_df, height=290), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with p2:
        st.markdown('<div class="bw-card">', unsafe_allow_html=True)
        st.markdown("#### Key Pattern Takeaways")
        if not spend_df.empty:
            hi = spend_df.loc[spend_df["total_spend"].idxmax()]
            lo = spend_df.loc[spend_df["total_spend"].idxmin()]
            spread = float(hi["total_spend"] - lo["total_spend"])
            st.markdown(
                f"""
                <div class="bw-mover-row">
                    <div>
                        <div class="bw-mover-name">Highest Spend Month</div>
                        <div class="bw-mover-meta">{hi['month']} recorded peak expenditure</div>
                    </div>
                    <span class="bw-pill bw-pill-rise">₹{hi['total_spend']:,.0f}</span>
                </div>
                <div class="bw-mover-row">
                    <div>
                        <div class="bw-mover-name">Lowest Spend Month</div>
                        <div class="bw-mover-meta">{lo['month']} had the lightest grocery bill</div>
                    </div>
                    <span class="bw-pill bw-pill-mint">₹{lo['total_spend']:,.0f}</span>
                </div>
                <div class="bw-mover-row">
                    <div>
                        <div class="bw-mover-name">Monthly Bill Spread</div>
                        <div class="bw-mover-meta">Gap between peak and lowest month</div>
                    </div>
                    <span class="bw-pill bw-pill-neutral">₹{spread:,.0f}</span>
                </div>
                <div style="margin-top:0.85rem;background:#E3F4EB;border:1px solid #BFE3D0;border-radius:10px;padding:0.75rem 0.9rem;font-size:0.82rem;color:#143D2B;">
                    <strong>Practical Tip:</strong> Shifting just your top 3 rising staples (oil, dal, and bulk rice) to value packs or mandi purchases can offset roughly <strong>{min(100, (total_monthly_saving / max(1.0, float(contrib_df['spend_delta'].sum()))) * 100):.0f}%</strong> of this year’s basket inflation.
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)
