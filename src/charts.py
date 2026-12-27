"""Interactive Plotly chart builders styled for BasketWise AI."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.config import CATEGORY_COLORS, PALETTE


def _apply_base_layout(fig: go.Figure, height: int = 340, y_prefix: str = "", y_suffix: str = "") -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=16, t=22, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", color=PALETTE["text_secondary"], size=12),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=PALETTE["border"],
            font=dict(color=PALETTE["text_primary"], size=12),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11.5),
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=PALETTE["border"],
            tickfont=dict(size=11),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EFEAE0",
            zeroline=True,
            zerolinecolor="#D8D0C2",
            tickprefix=y_prefix,
            ticksuffix=y_suffix,
            tickfont=dict(size=11),
        ),
    )
    return fig


def monthly_spending_chart(spend_df: pd.DataFrame, height: int = 330) -> go.Figure:
    """Rounded bar chart of monthly grocery spending in INR."""
    fig = go.Figure()
    if spend_df.empty:
        return _apply_base_layout(fig, height=height, y_prefix="₹")

    avg_spend = float(spend_df["total_spend"].mean())
    fig.add_trace(
        go.Bar(
            x=spend_df["month"],
            y=spend_df["total_spend"],
            name="Monthly Spend",
            marker=dict(
                color=PALETTE["forest"],
                cornerradius=6,
                line=dict(width=0),
            ),
            hovertemplate="<b>%{x}</b><br>Spend: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_hline(
        y=avg_spend,
        line_dash="dot",
        line_color=PALETTE["amber"],
        annotation_text=f"Avg ₹{avg_spend:,.0f}",
        annotation_position="top right",
        annotation_font=dict(color=PALETTE["amber"], size=11),
    )
    return _apply_base_layout(fig, height=height, y_prefix="₹")


def inflation_trend_chart(index_df: pd.DataFrame, show_cpi: bool = True, height: int = 330) -> go.Figure:
    """Line chart comparing personal basket inflation % against illustrative India CPI."""
    fig = go.Figure()
    if index_df.empty:
        return _apply_base_layout(fig, height=height, y_suffix="%")

    fig.add_trace(
        go.Scatter(
            x=index_df["month"],
            y=index_df["personal_inflation"],
            mode="lines+markers",
            name="Personal Basket Inflation",
            line=dict(color=PALETTE["forest"], width=3, shape="spline"),
            marker=dict(size=7, color=PALETTE["forest"], line=dict(color="#FFFFFF", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(46, 125, 91, 0.12)",
            hovertemplate="Personal: %{y:+.2f}%<extra></extra>",
        )
    )

    if show_cpi and "cpi_inflation" in index_df.columns and index_df["cpi_inflation"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=index_df["month"],
                y=index_df["cpi_inflation"],
                mode="lines",
                name="India Headline CPI (Demo)",
                line=dict(color=PALETTE["amber"], width=2.2, dash="dash"),
                hovertemplate="Headline CPI (demo): %{y:+.2f}%<extra></extra>",
            )
        )
    if show_cpi and "food_cpi_inflation" in index_df.columns and index_df["food_cpi_inflation"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=index_df["month"],
                y=index_df["food_cpi_inflation"],
                mode="lines",
                name="India Food CPI (Demo)",
                line=dict(color="#7A8780", width=1.8, dash="dot"),
                hovertemplate="Food CPI (demo): %{y:+.2f}%<extra></extra>",
            )
        )

    return _apply_base_layout(fig, height=height, y_suffix="%")


def category_donut_chart(cat_df: pd.DataFrame, height: int = 320) -> go.Figure:
    """Clean donut chart showing grocery spend breakdown by category."""
    fig = go.Figure()
    if cat_df.empty:
        return _apply_base_layout(fig, height=height)

    colors = [CATEGORY_COLORS.get(c, PALETTE["forest_soft"]) for c in cat_df["category"]]
    fig.add_trace(
        go.Pie(
            labels=cat_df["category"],
            values=cat_df["total_spend"],
            hole=0.62,
            marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
            textposition="inside",
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            hovertemplate="<b>%{label}</b><br>₹%{value:,.0f} (%{percent})<extra></extra>",
        )
    )
    total = float(cat_df["total_spend"].sum())
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=12, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", color=PALETTE["text_secondary"], size=11.5),
        showlegend=True,
        legend=dict(orientation="h", yanchor="top", y=-0.04, xanchor="center", x=0.5, font=dict(size=11)),
        annotations=[
            dict(
                text=f"<b>₹{total:,.0f}</b><br><span style='font-size:11px;color:#7A8780'>Total</span>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=15, color=PALETTE["forest"]),
            )
        ],
    )
    return fig


def product_price_history_chart(prod_history: pd.DataFrame, product_name: str, height: int = 290) -> go.Figure:
    """Line chart tracing one product's monthly price movement in INR."""
    fig = go.Figure()
    if prod_history.empty:
        return _apply_base_layout(fig, height=height, y_prefix="₹")

    df = prod_history.sort_values("month")
    fig.add_trace(
        go.Scatter(
            x=df["month"],
            y=df["unit_price"],
            mode="lines+markers",
            name=product_name,
            line=dict(color=PALETTE["forest"], width=2.8, shape="spline"),
            marker=dict(size=8, color=PALETTE["forest_soft"], line=dict(color="#FFFFFF", width=2)),
            fill="tozeroy",
            fillcolor="rgba(46, 125, 91, 0.10)",
            hovertemplate="<b>%{x}</b><br>Price: ₹%{y:,.2f}<extra></extra>",
        )
    )
    fig.update_yaxes(rangemode="normal")
    return _apply_base_layout(fig, height=height, y_prefix="₹")


def contribution_bar_chart(contrib_df: pd.DataFrame, top_n: int = 10, height: int = 380) -> go.Figure:
    """Horizontal bar chart of exact percentage-point contribution to basket inflation."""
    fig = go.Figure()
    if contrib_df.empty:
        return _apply_base_layout(fig, height=height)

    top = pd.concat([contrib_df.head(top_n - 2), contrib_df.tail(2)]).drop_duplicates("product_id")
    top = top.sort_values("inflation_contribution_pp", ascending=True)
    colors = [PALETTE["rise"] if v > 0 else (PALETTE["drop"] if v < 0 else "#9AA59F") for v in top["inflation_contribution_pp"]]

    fig.add_trace(
        go.Bar(
            y=top["name"],
            x=top["inflation_contribution_pp"],
            orientation="h",
            marker=dict(color=colors, cornerradius=5),
            hovertemplate="<b>%{y}</b><br>Contribution: %{x:+.2f} pp<extra></extra>",
        )
    )
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=20, t=16, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", color=PALETTE["text_secondary"], size=11.5),
        xaxis=dict(
            showgrid=True,
            gridcolor="#EFEAE0",
            zeroline=True,
            zerolinecolor="#CFC7B8",
            ticksuffix=" pp",
            title="Percentage-point contribution to Personal Inflation",
        ),
        yaxis=dict(showgrid=False, automargin=True),
        hovermode="y unified",
    )
    return fig


def category_inflation_bar_chart(cat_contrib_df: pd.DataFrame, height: int = 320) -> go.Figure:
    """Bar chart comparing category-level inflation percentage."""
    fig = go.Figure()
    if cat_contrib_df.empty:
        return _apply_base_layout(fig, height=height, y_suffix="%")

    df = cat_contrib_df.sort_values("category_inflation_pct", ascending=True)
    colors = [PALETTE["rise"] if v > 5 else (PALETTE["amber"] if v > 0 else PALETTE["drop"]) for v in df["category_inflation_pct"]]
    fig.add_trace(
        go.Bar(
            y=df["category"],
            x=df["category_inflation_pct"],
            orientation="h",
            marker=dict(color=colors, cornerradius=6),
            text=[f"{v:+.1f}%" for v in df["category_inflation_pct"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Category Inflation: %{x:+.2f}%<br>Basket Contrib: %{customdata:+.2f} pp<extra></extra>",
            customdata=df["inflation_contribution_pp"],
        )
    )
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=42, t=16, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", color=PALETTE["text_secondary"], size=11.5),
        xaxis=dict(showgrid=True, gridcolor="#EFEAE0", zeroline=True, zerolinecolor="#CFC7B8", ticksuffix="%"),
        yaxis=dict(showgrid=False, automargin=True),
    )
    return fig


def basket_index_level_chart(index_df: pd.DataFrame, height: int = 300) -> go.Figure:
    """Compare raw rebased Basket Index (Base=100) vs Headline CPI Index (Base=100)."""
    fig = go.Figure()
    if index_df.empty:
        return _apply_base_layout(fig, height=height)

    fig.add_trace(
        go.Scatter(
            x=index_df["month"],
            y=index_df["basket_index"],
            mode="lines+markers",
            name="Personal Basket Index (Base=100)",
            line=dict(color=PALETTE["forest"], width=2.8),
            marker=dict(size=6, color=PALETTE["forest"]),
        )
    )
    if "cpi_index" in index_df.columns and index_df["cpi_index"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=index_df["month"],
                y=index_df["cpi_index"],
                mode="lines",
                name="India Headline CPI Index (Demo, Base=100)",
                line=dict(color=PALETTE["amber"], width=2.2, dash="dash"),
            )
        )
    return _apply_base_layout(fig, height=height)
