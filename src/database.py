"""SQLite database layer for BasketWise AI.

Stores products, monthly price history, uploaded receipts, line items,
and the illustrative India CPI benchmark series.
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from typing import Iterator

import pandas as pd

from src.data_seed import DEMO_INDIA_CPI, DEMO_PRODUCTS, MONTHS, SAMPLE_RECEIPT_STORES

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "basketwise.db",
)


@contextmanager
def get_conn(db_path: str = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection with foreign keys enabled."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str = DEFAULT_DB_PATH, seed_demo: bool = True) -> None:
    """Create schema tables and optionally seed demo data if empty."""
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                brand TEXT DEFAULT 'Generic',
                unit TEXT DEFAULT '1 unit',
                base_qty REAL NOT NULL DEFAULT 1.0,
                alt_name TEXT DEFAULT '',
                alt_saving_pct REAL NOT NULL DEFAULT 0.0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                month TEXT NOT NULL,
                unit_price REAL NOT NULL,
                source TEXT DEFAULT 'demo',
                UNIQUE(product_id, month),
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_name TEXT NOT NULL,
                receipt_date TEXT NOT NULL,
                month TEXT NOT NULL,
                filename TEXT DEFAULT '',
                total_amount REAL NOT NULL DEFAULT 0.0,
                ocr_mode TEXT DEFAULT 'manual',
                raw_text TEXT DEFAULT '',
                is_demo INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS receipt_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_id INTEGER NOT NULL,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (receipt_id) REFERENCES receipts(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS cpi_reference (
                month TEXT PRIMARY KEY,
                cpi_index REAL NOT NULL,
                food_cpi_index REAL NOT NULL,
                source TEXT DEFAULT 'Demo reference (illustrative)'
            );
            """
        )

        if seed_demo:
            count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            if count == 0:
                _seed_demo_data(conn)


def _seed_demo_data(conn: sqlite3.Connection) -> None:
    """Populate realistic Indian grocery products, receipts, and demo CPI."""
    product_ids: list[int] = []
    for p in DEMO_PRODUCTS:
        cur = conn.execute(
            """
            INSERT INTO products (name, category, brand, unit, base_qty, alt_name, alt_saving_pct)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                p["name"],
                p["category"],
                p["brand"],
                p["unit"],
                p["base_qty"],
                p["alt_name"],
                p["alt_saving_pct"],
            ),
        )
        pid = int(cur.lastrowid)
        product_ids.append(pid)

        for month, price in zip(MONTHS, p["prices"]):
            conn.execute(
                """
                INSERT INTO price_history (product_id, month, unit_price, source)
                VALUES (?, ?, ?, 'demo')
                """,
                (pid, month, float(price)),
            )

    # Create monthly household receipts corresponding to base basket quantities
    for idx, (store_name, r_date) in enumerate(SAMPLE_RECEIPT_STORES):
        month = MONTHS[idx]
        total = sum(p["prices"][idx] * p["base_qty"] for p in DEMO_PRODUCTS)
        cur = conn.execute(
            """
            INSERT INTO receipts (store_name, receipt_date, month, filename, total_amount, ocr_mode, is_demo)
            VALUES (?, ?, ?, ?, ?, 'demo_seed', 1)
            """,
            (store_name, r_date, month, f"demo_bill_{month}.pdf", round(float(total), 2)),
        )
        rid = int(cur.lastrowid)
        for pid, p in zip(product_ids, DEMO_PRODUCTS):
            qty = float(p["base_qty"])
            u_price = float(p["prices"][idx])
            conn.execute(
                """
                INSERT INTO receipt_items (receipt_id, product_id, product_name, category, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (rid, pid, p["name"], p["category"], qty, u_price, round(qty * u_price, 2)),
            )

    for row in DEMO_INDIA_CPI:
        conn.execute(
            """
            INSERT OR REPLACE INTO cpi_reference (month, cpi_index, food_cpi_index, source)
            VALUES (?, ?, ?, ?)
            """,
            (row["month"], row["cpi_index"], row["food_cpi_index"], row["source"]),
        )


def reset_demo_data(db_path: str = DEFAULT_DB_PATH) -> None:
    """Clear all tables and restore the original demo dataset."""
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            DELETE FROM receipt_items;
            DELETE FROM receipts;
            DELETE FROM price_history;
            DELETE FROM products;
            DELETE FROM cpi_reference;
            """
        )
        _seed_demo_data(conn)


def get_products_df(db_path: str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Return all tracked products with latest price, previous price, and deltas."""
    with get_conn(db_path) as conn:
        products = pd.read_sql_query("SELECT * FROM products ORDER BY category, name", conn)
        history = pd.read_sql_query(
            "SELECT product_id, month, unit_price, source FROM price_history ORDER BY product_id, month",
            conn,
        )

    if products.empty:
        return products

    latest_rows = []
    for _, prod in products.iterrows():
        ph = history[history["product_id"] == prod["id"]].sort_values("month")
        if ph.empty:
            curr_price = 0.0
            prev_price = 0.0
            base_price = 0.0
            last_month = ""
            n_points = 0
        else:
            curr_price = float(ph.iloc[-1]["unit_price"])
            prev_price = float(ph.iloc[-2]["unit_price"]) if len(ph) > 1 else curr_price
            base_price = float(ph.iloc[0]["unit_price"])
            last_month = str(ph.iloc[-1]["month"])
            n_points = len(ph)
        diff = curr_price - prev_price
        pct = ((diff / prev_price) * 100.0) if prev_price > 0 else 0.0
        base_diff = curr_price - base_price
        base_pct = ((base_diff / base_price) * 100.0) if base_price > 0 else 0.0
        latest_rows.append(
            {
                "product_id": int(prod["id"]),
                "current_price": round(curr_price, 2),
                "previous_price": round(prev_price, 2),
                "base_price": round(base_price, 2),
                "price_diff": round(diff, 2),
                "price_diff_pct": round(pct, 2),
                "vs_base_diff": round(base_diff, 2),
                "vs_base_pct": round(base_pct, 2),
                "last_updated": last_month,
                "observations": n_points,
            }
        )

    stats = pd.DataFrame(latest_rows)
    return products.merge(stats, left_on="id", right_on="product_id", how="left").drop(
        columns=["product_id"]
    )


def get_price_history_df(db_path: str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Return full price history joined with product metadata."""
    with get_conn(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT ph.product_id, p.name, p.category, p.brand, p.unit, p.base_qty,
                   ph.month, ph.unit_price, ph.source
            FROM price_history ph
            JOIN products p ON p.id = ph.product_id
            ORDER BY ph.month, p.name
            """,
            conn,
        )


def get_receipts_df(db_path: str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Return all saved receipts sorted newest first."""
    with get_conn(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT r.*,
                   (SELECT COUNT(*) FROM receipt_items ri WHERE ri.receipt_id = r.id) AS item_count
            FROM receipts r
            ORDER BY r.receipt_date DESC, r.id DESC
            """,
            conn,
        )


def get_monthly_spending_df(db_path: str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Aggregate actual receipt spending by month."""
    with get_conn(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT month,
                   ROUND(SUM(total_amount), 2) AS total_spend,
                   COUNT(*) AS receipt_count
            FROM receipts
            GROUP BY month
            ORDER BY month
            """,
            conn,
        )


def get_category_spending_df(
    db_path: str = DEFAULT_DB_PATH,
    months: list[str] | None = None,
) -> pd.DataFrame:
    """Aggregate receipt item spend by category, optionally filtered by months."""
    with get_conn(db_path) as conn:
        if months:
            placeholders = ",".join("?" for _ in months)
            query = f"""
                SELECT ri.category,
                       ROUND(SUM(ri.total_price), 2) AS total_spend,
                       COUNT(*) AS line_items
                FROM receipt_items ri
                JOIN receipts r ON r.id = ri.receipt_id
                WHERE r.month IN ({placeholders})
                GROUP BY ri.category
                ORDER BY total_spend DESC
            """
            return pd.read_sql_query(query, conn, params=months)
        return pd.read_sql_query(
            """
            SELECT category,
                   ROUND(SUM(total_price), 2) AS total_spend,
                   COUNT(*) AS line_items
            FROM receipt_items
            GROUP BY category
            ORDER BY total_spend DESC
            """,
            conn,
        )


def get_cpi_df(db_path: str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Return the illustrative India CPI benchmark table."""
    with get_conn(db_path) as conn:
        return pd.read_sql_query("SELECT * FROM cpi_reference ORDER BY month", conn)


def get_available_months(db_path: str = DEFAULT_DB_PATH) -> list[str]:
    """Return sorted unique months present in price_history."""
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT DISTINCT month FROM price_history ORDER BY month").fetchall()
    return [str(r[0]) for r in rows]


def add_product(
    name: str,
    category: str,
    brand: str,
    unit: str,
    base_qty: float,
    price: float,
    month: str | None = None,
    alt_name: str = "",
    alt_saving_pct: float = 0.0,
    db_path: str = DEFAULT_DB_PATH,
) -> int:
    """Add a new grocery product and record its initial price."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Product name cannot be empty.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if base_qty <= 0:
        raise ValueError("Base quantity must be greater than zero.")
    target_month = month or date.today().strftime("%Y-%m")

    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO products (name, category, brand, unit, base_qty, alt_name, alt_saving_pct)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                clean_name,
                category.strip() or "Staples & Grains",
                brand.strip() or "Generic",
                unit.strip() or "1 unit",
                float(base_qty),
                alt_name.strip(),
                float(alt_saving_pct),
            ),
        )
        pid = int(cur.lastrowid)
        conn.execute(
            """
            INSERT OR REPLACE INTO price_history (product_id, month, unit_price, source)
            VALUES (?, ?, ?, 'manual')
            """,
            (pid, target_month, float(price)),
        )
        return pid


def update_product(
    product_id: int,
    name: str,
    category: str,
    brand: str,
    unit: str,
    base_qty: float,
    new_price: float | None = None,
    month: str | None = None,
    db_path: str = DEFAULT_DB_PATH,
) -> None:
    """Update product details and optionally upsert a monthly price observation."""
    if not name.strip():
        raise ValueError("Product name cannot be empty.")
    if base_qty <= 0:
        raise ValueError("Base quantity must be greater than zero.")

    with get_conn(db_path) as conn:
        conn.execute(
            """
            UPDATE products
            SET name = ?, category = ?, brand = ?, unit = ?, base_qty = ?
            WHERE id = ?
            """,
            (name.strip(), category, brand.strip() or "Generic", unit.strip() or "1 unit", float(base_qty), int(product_id)),
        )
        if new_price is not None and new_price >= 0:
            target_month = month or date.today().strftime("%Y-%m")
            conn.execute(
                """
                INSERT OR REPLACE INTO price_history (product_id, month, unit_price, source)
                VALUES (?, ?, ?, 'manual')
                """,
                (int(product_id), target_month, float(new_price)),
            )


def delete_product(product_id: int, db_path: str = DEFAULT_DB_PATH) -> None:
    """Delete a product and cascade-delete its price history."""
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM products WHERE id = ?", (int(product_id),))


def save_receipt(
    store_name: str,
    receipt_date: str,
    items: list[dict],
    filename: str = "",
    ocr_mode: str = "manual",
    raw_text: str = "",
    db_path: str = DEFAULT_DB_PATH,
) -> int:
    """Save a receipt and its verified line items, updating product price history."""
    if not items:
        raise ValueError("Receipt must contain at least one item.")
    month = receipt_date[:7]
    clean_store = store_name.strip() or "Local Grocery Store"

    valid_items = []
    for row in items:
        pname = str(row.get("product_name", "")).strip()
        if not pname:
            continue
        qty = float(row.get("quantity", 1.0) or 1.0)
        u_price = float(row.get("unit_price", 0.0) or 0.0)
        t_price = float(row.get("total_price", qty * u_price) or (qty * u_price))
        if qty <= 0:
            qty = 1.0
        if u_price <= 0 and t_price > 0:
            u_price = round(t_price / qty, 2)
        t_price = round(qty * u_price, 2)
        valid_items.append(
            {
                "product_name": pname,
                "category": str(row.get("category", "Staples & Grains")).strip() or "Staples & Grains",
                "quantity": qty,
                "unit_price": round(u_price, 2),
                "total_price": t_price,
            }
        )

    if not valid_items:
        raise ValueError("No valid line items found to save.")

    total_amount = round(sum(i["total_price"] for i in valid_items), 2)

    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO receipts (store_name, receipt_date, month, filename, total_amount, ocr_mode, raw_text, is_demo)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0)
            """,
            (clean_store, receipt_date, month, filename, total_amount, ocr_mode, raw_text),
        )
        rid = int(cur.lastrowid)

        for item in valid_items:
            existing = conn.execute(
                "SELECT id FROM products WHERE LOWER(name) = LOWER(?)",
                (item["product_name"],),
            ).fetchone()
            if existing:
                pid = int(existing["id"])
            else:
                pcur = conn.execute(
                    """
                    INSERT INTO products (name, category, brand, unit, base_qty)
                    VALUES (?, ?, 'Store / Parsed', '1 unit', ?)
                    """,
                    (item["product_name"], item["category"], item["quantity"]),
                )
                pid = int(pcur.lastrowid)

            conn.execute(
                """
                INSERT INTO receipt_items (receipt_id, product_id, product_name, category, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (rid, pid, item["product_name"], item["category"], item["quantity"], item["unit_price"], item["total_price"]),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO price_history (product_id, month, unit_price, source)
                VALUES (?, ?, ?, 'receipt')
                """,
                (pid, month, item["unit_price"]),
            )

        return rid
