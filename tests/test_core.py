"""Unit tests for BasketWise AI core engine (SQLite, Laspeyres math, OCR parser)."""

from __future__ import annotations

import os
import tempfile

import pytest

from src.database import (
    add_product,
    delete_product,
    get_cpi_df,
    get_monthly_spending_df,
    get_price_history_df,
    get_products_df,
    init_db,
    save_receipt,
    update_product,
)
from src.inflation import (
    compute_category_contributions,
    compute_monthly_basket_index,
    compute_product_contributions,
    compute_swap_savings,
)
from src.ocr import get_demo_ocr_sample, parse_receipt_text


@pytest.fixture()
def temp_db() -> str:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = os.path.join(tmp, "test_basketwise.db")
        init_db(db_path=db_path, seed_demo=True)
        yield db_path


def test_seed_and_laspeyres_reconciliation(temp_db: str) -> None:
    products = get_products_df(db_path=temp_db)
    assert len(products) == 18

    hist = get_price_history_df(db_path=temp_db)
    cpi = get_cpi_df(db_path=temp_db)
    idx = compute_monthly_basket_index(hist, base_month="2026-01", cpi_df=cpi)

    assert len(idx) == 12
    assert idx.iloc[0]["basket_index"] == pytest.approx(100.0, abs=1e-6)
    assert idx.iloc[0]["personal_inflation"] == pytest.approx(0.0, abs=1e-6)

    # Check exact identity: sum(product contribution pp) == personal_inflation
    contrib = compute_product_contributions(hist, base_month="2026-01", current_month="2026-12")
    headline = float(idx.iloc[-1]["personal_inflation"])
    sum_pp = float(contrib["inflation_contribution_pp"].sum())
    assert sum_pp == pytest.approx(headline, abs=0.1)

    cat_contrib = compute_category_contributions(contrib)
    assert float(cat_contrib["inflation_contribution_pp"].sum()) == pytest.approx(sum_pp, abs=0.1)
    assert float(cat_contrib["basket_weight_pct"].sum()) == pytest.approx(100.0, abs=0.15)


def test_product_crud(temp_db: str) -> None:
    pid = add_product(
        name="Organic Jaggery",
        category="Staples & Grains",
        brand="24 Mantra",
        unit="500 g",
        base_qty=1.0,
        price=85.0,
        month="2026-12",
        db_path=temp_db,
    )
    df = get_products_df(db_path=temp_db)
    assert "Organic Jaggery" in df["name"].values

    update_product(
        product_id=pid,
        name="Organic Jaggery Powder",
        category="Staples & Grains",
        brand="24 Mantra",
        unit="500 g",
        base_qty=2.0,
        new_price=92.0,
        month="2026-12",
        db_path=temp_db,
    )
    df2 = get_products_df(db_path=temp_db)
    row = df2[df2["id"] == pid].iloc[0]
    assert row["name"] == "Organic Jaggery Powder"
    assert float(row["current_price"]) == 92.0

    delete_product(pid, db_path=temp_db)
    df3 = get_products_df(db_path=temp_db)
    assert pid not in df3["id"].values


def test_save_receipt_updates_spending_and_history(temp_db: str) -> None:
    before_spend = get_monthly_spending_df(db_path=temp_db)
    dec_before = float(before_spend[before_spend["month"] == "2026-12"]["total_spend"].iloc[0])

    rid = save_receipt(
        store_name="DMart Test",
        receipt_date="2026-12-27",
        items=[
            {
                "product_name": "Aashirvaad Shudh Chakki Atta",
                "category": "Staples & Grains",
                "quantity": 1,
                "unit_price": 290.0,
                "total_price": 290.0,
            },
            {
                "product_name": "MDH Haldi Powder",
                "category": "Spices & Condiments",
                "quantity": 1,
                "unit_price": 65.0,
                "total_price": 65.0,
            },
        ],
        ocr_mode="demo_ocr",
        db_path=temp_db,
    )
    assert rid > 0

    after_spend = get_monthly_spending_df(db_path=temp_db)
    dec_after = float(after_spend[after_spend["month"] == "2026-12"]["total_spend"].iloc[0])
    assert dec_after == pytest.approx(dec_before + 355.0, abs=0.01)

    products = get_products_df(db_path=temp_db)
    atta = products[products["name"] == "Aashirvaad Shudh Chakki Atta"].iloc[0]
    assert float(atta["current_price"]) == 290.0
    assert "MDH Haldi Powder" in products["name"].values


def test_ocr_parser_and_demo_sample() -> None:
    raw = """
    DMART READY - PUNE
    Aashirvaad Atta 5kg   2  280.00  560.00
    Amul Taaza Milk 1L    6   60.00  360.00
    Tata Salt 1kg         28.00
    TOTAL                948.00
    """
    items = parse_receipt_text(raw)
    assert len(items) == 3
    assert items[0]["product_name"] == "Aashirvaad Atta 5kg"
    assert items[0]["total_price"] == 560.0
    assert items[1]["category"] == "Dairy & Eggs"

    sample = get_demo_ocr_sample("dmart")
    assert sample["mode"] == "demo_ocr"
    assert len(sample["items"]) >= 6


def test_swap_savings(temp_db: str) -> None:
    products = get_products_df(db_path=temp_db)
    hist = get_price_history_df(db_path=temp_db)
    contrib = compute_product_contributions(hist, base_month="2026-01", current_month="2026-12")
    swaps = compute_swap_savings(products, contrib)
    assert not swaps.empty
    assert float(swaps["monthly_saving"].sum()) > 500
