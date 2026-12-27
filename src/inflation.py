"""Fixed-base Laspeyres personal grocery inflation engine.

Core formula:
    Basket Index = (sum(P_t * Q_0) / sum(P_0 * Q_0)) * 100
    Personal Inflation (%) = Basket Index - 100

Each product's percentage-point contribution sums identically to Personal Inflation:
    Contribution_i = ((P_i,t - P_i,0) * Q_i,0 / sum(P_0 * Q_0)) * 100
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_monthly_basket_index(
    history_df: pd.DataFrame,
    base_month: str,
    cpi_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Compute monthly Laspeyres Basket Index and Personal Inflation %."""
    if history_df.empty:
        return pd.DataFrame(
            columns=[
                "month", "basket_cost", "base_cost", "basket_index",
                "personal_inflation", "mom_change", "cpi_index",
                "cpi_inflation", "food_cpi_inflation", "gap_vs_cpi",
            ]
        )

    pivot = history_df.pivot_table(
        index="product_id",
        columns="month",
        values="unit_price",
        aggfunc="mean",
    ).sort_index(axis=1)

    if base_month not in pivot.columns:
        base_month = str(pivot.columns[0])

    # Include only products with a valid price in the base period so the basket stays fixed.
    valid_ids = pivot[pivot[base_month].notna()].index
    pivot = pivot.loc[valid_ids].sort_index(axis=1)
    # Forward-fill occasional missing month observations; backfill only after base period.
    pivot = pivot.ffill(axis=1)

    qty_map = (
        history_df.drop_duplicates("product_id")
        .set_index("product_id")["base_qty"]
        .reindex(valid_ids)
        .astype(float)
    )

    base_prices = pivot[base_month].astype(float)
    base_cost = float(np.sum(base_prices.values * qty_map.values))
    if base_cost <= 0:
        return pd.DataFrame()

    rows = []
    prev_index = None
    for m in pivot.columns:
        curr_prices = pivot[m].astype(float)
        # If a product has no price yet before base_month, substitute base price to avoid NaN distortion.
        curr_prices = curr_prices.fillna(base_prices)
        cost = float(np.sum(curr_prices.values * qty_map.values))
        b_idx = (cost / base_cost) * 100.0
        p_inf = b_idx - 100.0
        mom = ((b_idx / prev_index) - 1.0) * 100.0 if prev_index and prev_index > 0 else 0.0
        prev_index = b_idx
        rows.append(
            {
                "month": str(m),
                "basket_cost": round(cost, 2),
                "base_cost": round(base_cost, 2),
                "basket_index": round(b_idx, 2),
                "personal_inflation": round(p_inf, 2),
                "mom_change": round(mom, 2),
            }
        )

    out = pd.DataFrame(rows)

    if cpi_df is not None and not cpi_df.empty:
        cpi = cpi_df.copy().sort_values("month")
        base_row = cpi[cpi["month"] == base_month]
        if not base_row.empty:
            base_cpi = float(base_row.iloc[0]["cpi_index"])
            base_food = float(base_row.iloc[0]["food_cpi_index"])
        else:
            base_cpi = float(cpi.iloc[0]["cpi_index"])
            base_food = float(cpi.iloc[0]["food_cpi_index"])
        cpi["cpi_rebased"] = (cpi["cpi_index"] / base_cpi) * 100.0
        cpi["cpi_inflation"] = (cpi["cpi_rebased"] - 100.0).round(2)
        cpi["food_cpi_rebased"] = (cpi["food_cpi_index"] / base_food) * 100.0
        cpi["food_cpi_inflation"] = (cpi["food_cpi_rebased"] - 100.0).round(2)
        out = out.merge(
            cpi[["month", "cpi_rebased", "cpi_inflation", "food_cpi_inflation"]].rename(
                columns={"cpi_rebased": "cpi_index"}
            ),
            on="month",
            how="left",
        )
        out["cpi_index"] = out["cpi_index"].round(2)
        out["gap_vs_cpi"] = (out["personal_inflation"] - out["cpi_inflation"]).round(2)
    else:
        out["cpi_index"] = np.nan
        out["cpi_inflation"] = np.nan
        out["food_cpi_inflation"] = np.nan
        out["gap_vs_cpi"] = np.nan

    return out


def compute_product_contributions(
    history_df: pd.DataFrame,
    base_month: str,
    current_month: str,
) -> pd.DataFrame:
    """Break down exact Laspeyres basket inflation contribution per product."""
    if history_df.empty:
        return pd.DataFrame()

    meta = history_df.drop_duplicates("product_id")[
        ["product_id", "name", "category", "brand", "unit", "base_qty"]
    ].copy()

    base_prices = (
        history_df[history_df["month"] == base_month]
        .groupby("product_id")["unit_price"]
        .mean()
        .rename("base_price")
    )
    curr_prices = (
        history_df[history_df["month"] <= current_month]
        .sort_values("month")
        .groupby("product_id")["unit_price"]
        .last()
        .rename("current_price")
    )

    df = meta.merge(base_prices, on="product_id", how="inner").merge(
        curr_prices, on="product_id", how="inner"
    )
    if df.empty:
        return pd.DataFrame()

    df["base_spend"] = df["base_price"] * df["base_qty"]
    df["current_spend"] = df["current_price"] * df["base_qty"]
    df["spend_delta"] = df["current_spend"] - df["base_spend"]
    df["price_change"] = df["current_price"] - df["base_price"]
    df["price_change_pct"] = np.where(
        df["base_price"] > 0, (df["price_change"] / df["base_price"]) * 100.0, 0.0
    )

    total_base = float(df["base_spend"].sum())
    df["basket_weight_pct"] = (df["base_spend"] / total_base) * 100.0 if total_base > 0 else 0.0
    df["inflation_contribution_pp"] = (
        (df["spend_delta"] / total_base) * 100.0 if total_base > 0 else 0.0
    )

    for col in [
        "base_price", "current_price", "base_spend", "current_spend",
        "spend_delta", "price_change", "price_change_pct",
        "basket_weight_pct", "inflation_contribution_pp",
    ]:
        df[col] = df[col].round(2)

    return df.sort_values("inflation_contribution_pp", ascending=False).reset_index(drop=True)


def compute_category_contributions(contrib_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate product-level Laspeyres contributions by grocery category."""
    if contrib_df.empty:
        return pd.DataFrame()

    grouped = (
        contrib_df.groupby("category", as_index=False)
        .agg(
            items=("product_id", "count"),
            base_spend=("base_spend", "sum"),
            current_spend=("current_spend", "sum"),
            spend_delta=("spend_delta", "sum"),
            basket_weight_pct=("basket_weight_pct", "sum"),
            inflation_contribution_pp=("inflation_contribution_pp", "sum"),
        )
    )
    grouped["category_inflation_pct"] = np.where(
        grouped["base_spend"] > 0,
        (grouped["spend_delta"] / grouped["base_spend"]) * 100.0,
        0.0,
    )
    for col in [
        "base_spend", "current_spend", "spend_delta",
        "basket_weight_pct", "inflation_contribution_pp", "category_inflation_pct",
    ]:
        grouped[col] = grouped[col].round(2)

    return grouped.sort_values("inflation_contribution_pp", ascending=False).reset_index(drop=True)


def compute_swap_savings(
    products_df: pd.DataFrame,
    contrib_df: pd.DataFrame,
) -> pd.DataFrame:
    """Estimate monthly & annual savings from realistic product alternatives."""
    if products_df.empty or contrib_df.empty:
        return pd.DataFrame()

    merged = contrib_df.merge(
        products_df[["id", "alt_name", "alt_saving_pct"]],
        left_on="product_id",
        right_on="id",
        how="left",
    )
    merged = merged[(merged["alt_saving_pct"] > 0) & (merged["alt_name"].str.len() > 0)].copy()
    if merged.empty:
        return pd.DataFrame()

    merged["monthly_saving"] = (merged["current_spend"] * merged["alt_saving_pct"]).round(0)
    merged["annual_saving"] = (merged["monthly_saving"] * 12).round(0)
    merged["saving_pct_display"] = (merged["alt_saving_pct"] * 100).round(0).astype(int)
    return merged.sort_values("monthly_saving", ascending=False).reset_index(drop=True)
