"""My Grocery Basket Page — CRUD, search/filter, and product-wise price history."""

from __future__ import annotations

from datetime import date

import streamlit as st

from src.charts import product_price_history_chart
from src.config import CATEGORIES
from src.database import (
    add_product,
    delete_product,
    get_price_history_df,
    get_products_df,
    update_product,
)
from src.styles import kpi_card, page_header


def render() -> None:
    """Render the product management & price history page."""
    page_header(
        "My Grocery Basket",
        "Manage every tracked Indian grocery item, compare latest vs previous prices, and inspect monthly price history.",
        badge_text="Product Catalog",
    )

    products_df = get_products_df()
    history_df = get_price_history_df()

    # Summary KPIs
    total_items = len(products_df)
    risers = int((products_df["price_diff"] > 0).sum()) if not products_df.empty else 0
    drops = int((products_df["price_diff"] < 0).sum()) if not products_df.empty else 0
    est_basket = float((products_df["current_price"] * products_df["base_qty"]).sum()) if not products_df.empty else 0.0

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        kpi_card("Tracked Products", f"{total_items}", "active SKUs in SQLite", pill_text="Basket", pill_variant="mint")
    with k2:
        kpi_card("Monthly Basket Value", f"₹{est_basket:,.0f}", "at latest unit prices", featured=True)
    with k3:
        kpi_card("Month-on-Month Rises", f"{risers}", "items cost more", pill_text="Watch", pill_variant="rise")
    with k4:
        kpi_card("Month-on-Month Drops", f"{drops}", "items got cheaper", pill_text="Savings", pill_variant="mint")

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    # Search & Filter Controls
    fc1, fc2, fc3 = st.columns([1.8, 1.1, 1.0])
    with fc1:
        query = st.text_input("Search products or brands", placeholder="e.g. Atta, Amul, Onions, Tata...", key="basket_search")
    with fc2:
        all_cats = ["All Categories"] + sorted(products_df["category"].unique().tolist()) if not products_df.empty else ["All Categories"]
        sel_cat = st.selectbox("Category", all_cats, key="basket_cat")
    with fc3:
        trend_filter = st.selectbox("Price Movement", ["All", "Increased", "Decreased", "Unchanged"], key="basket_trend")

    filtered = products_df.copy()
    if not filtered.empty:
        if query.strip():
            q = query.strip().lower()
            filtered = filtered[
                filtered["name"].str.lower().str.contains(q, na=False)
                | filtered["brand"].str.lower().str.contains(q, na=False)
            ]
        if sel_cat != "All Categories":
            filtered = filtered[filtered["category"] == sel_cat]
        if trend_filter == "Increased":
            filtered = filtered[filtered["price_diff"] > 0]
        elif trend_filter == "Decreased":
            filtered = filtered[filtered["price_diff"] < 0]
        elif trend_filter == "Unchanged":
            filtered = filtered[filtered["price_diff"] == 0]

    # Basket Table
    st.markdown('<div class="bw-card">', unsafe_allow_html=True)
    st.markdown(f"#### Tracked Products ({len(filtered)})")
    if filtered.empty:
        st.info("No products match your search criteria. Try clearing filters or adding a new grocery product below.")
    else:
        view_df = filtered[
            [
                "name", "category", "brand", "unit", "base_qty",
                "previous_price", "current_price", "price_diff", "price_diff_pct", "last_updated",
            ]
        ].rename(
            columns={
                "name": "Product",
                "category": "Category",
                "brand": "Brand",
                "unit": "Pack Size",
                "base_qty": "Base Qty",
                "previous_price": "Prev Price (₹)",
                "current_price": "Current Price (₹)",
                "price_diff": "Diff (₹)",
                "price_diff_pct": "Change (%)",
                "last_updated": "Updated",
            }
        )
        st.dataframe(
            view_df,
            width='stretch',
            hide_index=True,
            column_config={
                "Prev Price (₹)": st.column_config.NumberColumn(format="₹%.2f"),
                "Current Price (₹)": st.column_config.NumberColumn(format="₹%.2f"),
                "Diff (₹)": st.column_config.NumberColumn(format="%+.2f"),
                "Change (%)": st.column_config.NumberColumn(format="%+.1f%%"),
            },
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    # Product Price History Chart
    if not products_df.empty:
        st.markdown('<div class="bw-card">', unsafe_allow_html=True)
        h_left, h_right = st.columns([1.4, 1.0])
        with h_left:
            st.markdown("#### Product-Wise Price History")
        with h_right:
            selected_name = st.selectbox(
                "Select product to inspect",
                products_df["name"].tolist(),
                key="basket_hist_product",
                label_visibility="collapsed",
            )
        p_row = products_df[products_df["name"] == selected_name].iloc[0]
        p_hist = history_df[history_df["product_id"] == p_row["id"]].sort_values("month")
        st.caption(
            f"{p_row['brand']} · {p_row['category']} · Pack: {p_row['unit']} · "
            f"Base: ₹{p_row['base_price']:,.2f} → Latest: ₹{p_row['current_price']:,.2f} ({p_row['vs_base_pct']:+.1f}% vs base)"
        )
        st.plotly_chart(product_price_history_chart(p_hist, selected_name), width='stretch', config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    # CRUD Tabs: Add / Edit / Delete
    tab_add, tab_edit, tab_del = st.tabs(["+ Add Product", "Edit Product / Update Price", "Delete Product"])

    with tab_add:
        with st.form("add_product_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                new_name = st.text_input("Product Name *", placeholder="e.g. Organic Jaggery Powder")
                new_brand = st.text_input("Brand", value="Local / Generic")
            with c2:
                new_cat = st.selectbox("Category", CATEGORIES)
                new_unit = st.text_input("Pack Size / Unit", value="1 kg pack")
            with c3:
                new_qty = st.number_input("Base Monthly Qty", min_value=0.1, value=1.0, step=0.5)
                new_price = st.number_input("Current Price (₹)", min_value=0.0, value=100.0, step=5.0)
            new_month = st.text_input("Observation Month (YYYY-MM)", value=date.today().strftime("%Y-%m"))
            submitted = st.form_submit_button("Add to Grocery Basket", type="primary")
            if submitted:
                try:
                    add_product(
                        name=new_name,
                        category=new_cat,
                        brand=new_brand,
                        unit=new_unit,
                        base_qty=new_qty,
                        price=new_price,
                        month=new_month.strip(),
                    )
                    st.success(f"Added '{new_name}' to your basket at ₹{new_price:,.2f}.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not add product: {exc}")

    with tab_edit:
        if products_df.empty:
            st.info("No products available to edit.")
        else:
            edit_choice = st.selectbox("Choose product to edit", products_df["name"].tolist(), key="edit_prod_sel")
            cur = products_df[products_df["name"] == edit_choice].iloc[0]
            with st.form("edit_product_form"):
                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    e_name = st.text_input("Product Name", value=str(cur["name"]))
                    e_brand = st.text_input("Brand", value=str(cur["brand"]))
                with ec2:
                    cat_idx = CATEGORIES.index(cur["category"]) if cur["category"] in CATEGORIES else 0
                    e_cat = st.selectbox("Category", CATEGORIES, index=cat_idx)
                    e_unit = st.text_input("Pack Size / Unit", value=str(cur["unit"]))
                with ec3:
                    e_qty = st.number_input("Base Monthly Qty", min_value=0.1, value=float(cur["base_qty"]), step=0.5)
                    e_price = st.number_input("Log New / Updated Price (₹)", min_value=0.0, value=float(cur["current_price"]), step=1.0)
                e_month = st.text_input("Price Month (YYYY-MM)", value=str(cur["last_updated"] or date.today().strftime("%Y-%m")))
                if st.form_submit_button("Save Changes", type="primary"):
                    try:
                        update_product(
                            product_id=int(cur["id"]),
                            name=e_name,
                            category=e_cat,
                            brand=e_brand,
                            unit=e_unit,
                            base_qty=e_qty,
                            new_price=e_price,
                            month=e_month.strip(),
                        )
                        st.success(f"Updated '{e_name}' (₹{e_price:,.2f} for {e_month}).")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not update product: {exc}")

    with tab_del:
        if products_df.empty:
            st.info("No products available to delete.")
        else:
            del_choice = st.selectbox("Select product to remove", products_df["name"].tolist(), key="del_prod_sel")
            del_id = int(products_df[products_df["name"] == del_choice].iloc[0]["id"])
            st.warning(f"Deleting **{del_choice}** will remove it and its price history from your SQLite database.")
            if st.button("Confirm Delete Product", type="secondary"):
                delete_product(del_id)
                st.success(f"Removed '{del_choice}' from your basket.")
                st.rerun()
