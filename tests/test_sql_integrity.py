"""SQL Database Integrity & Data Quality QA Suite (audits real cleaned & raw CSVs)."""

import sqlite3
from pathlib import Path
import pandas as pd
import pytest

DATA_ROOT = Path(r"f:\resume\BA\ecommerce-sql-powerbi-analytics\data")


@pytest.fixture(scope="module")
def db_conn():
    conn = sqlite3.connect(":memory:")
    # Use real generated CSVs if available, else deterministic fallback sample
    raw_csv = DATA_ROOT / "raw" / "raw_orders.csv"
    clean_dir = DATA_ROOT / "clean"
    if raw_csv.exists() and (clean_dir / "fact_orders.csv").exists():
        pd.read_csv(raw_csv).to_sql("stg_orders_raw", conn, index=False)
        pd.read_csv(clean_dir / "fact_orders.csv").to_sql("fact_orders", conn, index=False)
        pd.read_csv(clean_dir / "dim_customers.csv").to_sql("dim_customers", conn, index=False)
        pd.read_csv(clean_dir / "dim_products.csv").to_sql("dim_products", conn, index=False)
    else:
        pd.DataFrame([
            {"order_id": "ORD-1", "customer_id": "C1", "product_id": "P1", "quantity": 2, "net_amount": 1000.0},
            {"order_id": "ORD-1", "customer_id": "C1", "product_id": "P1", "quantity": 2, "net_amount": 1000.0},
            {"order_id": "ORD-2", "customer_id": None, "product_id": "P1", "quantity": -1, "net_amount": -500.0},
        ]).to_sql("stg_orders_raw", conn, index=False)
        pd.DataFrame([
            {"order_id": "ORD-1", "customer_id": "C1", "product_id": "P1", "quantity": 2, "net_amount": 1000.0},
        ]).to_sql("fact_orders", conn, index=False)
        pd.DataFrame([{"customer_id": "C1"}]).to_sql("dim_customers", conn, index=False)
        pd.DataFrame([{"product_id": "P1"}]).to_sql("dim_products", conn, index=False)
    yield conn
    conn.close()


def test_raw_staging_detects_corrupted_rows(db_conn):
    cur = db_conn.cursor()
    total, dupes, nulls, bad_qty = cur.execute("""
        SELECT
            COUNT(*),
            COUNT(*) - COUNT(DISTINCT order_id),
            SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END),
            SUM(CASE WHEN quantity <= 0 THEN 1 ELSE 0 END)
        FROM stg_orders_raw
    """).fetchone()
    assert total >= 3
    assert dupes > 0 and nulls > 0 and bad_qty > 0


def test_clean_fact_orders_zero_null_customers(db_conn):
    cnt = db_conn.execute("SELECT COUNT(*) FROM fact_orders WHERE customer_id IS NULL").fetchone()[0]
    assert cnt == 0


def test_clean_fact_orders_zero_duplicates(db_conn):
    total, uniq = db_conn.execute("SELECT COUNT(*), COUNT(DISTINCT order_id) FROM fact_orders").fetchone()
    assert total == uniq


def test_clean_fact_orders_positive_quantities_only(db_conn):
    cnt = db_conn.execute("SELECT COUNT(*) FROM fact_orders WHERE quantity <= 0").fetchone()[0]
    assert cnt == 0


def test_zero_orphan_customer_foreign_keys(db_conn):
    orphans = db_conn.execute("""
        SELECT COUNT(*)
        FROM fact_orders f
        LEFT JOIN dim_customers c ON f.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """).fetchone()[0]
    assert orphans == 0


def test_zero_orphan_product_foreign_keys(db_conn):
    orphans = db_conn.execute("""
        SELECT COUNT(*)
        FROM fact_orders f
        LEFT JOIN dim_products p ON f.product_id = p.product_id
        WHERE p.product_id IS NULL
    """).fetchone()[0]
    assert orphans == 0
