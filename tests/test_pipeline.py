"""Automated verification suite for Product Returns & Refund Analysis."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "cleaned"
REPORTS_DIR = ROOT / "reports"
PUBLIC_DIR = ROOT / "public"
SQL_DIR = ROOT / "sql"


def test_raw_datasets_present_and_sized() -> None:
    expected = {
        "customers.csv": 500,
        "products.csv": 100,
        "orders.csv": 2000,
        "returns.csv": 600,
    }
    for name, count in expected.items():
        df = pd.read_csv(RAW_DIR / name)
        assert len(df) == count, f"{name} expected {count} rows, got {len(df)}"


def test_cleaned_referential_integrity_and_constraints() -> None:
    customers = pd.read_csv(CLEAN_DIR / "customers_cleaned.csv")
    products = pd.read_csv(CLEAN_DIR / "products_cleaned.csv")
    orders = pd.read_csv(CLEAN_DIR / "orders_cleaned.csv")
    returns = pd.read_csv(CLEAN_DIR / "returns_cleaned.csv")

    assert len(customers) == 499
    assert len(products) == 99
    assert len(orders) == 1972
    assert len(returns) == 588

    assert customers["customer_id"].is_unique
    assert products["product_id"].is_unique
    assert orders["order_id"].is_unique
    assert returns["return_id"].is_unique

    assert set(orders["customer_id"]).issubset(set(customers["customer_id"]))
    assert set(orders["product_id"]).issubset(set(products["product_id"]))
    assert set(returns["order_id"]).issubset(set(orders["order_id"]))

    assert customers["age"].between(18, 100).all()
    assert (products["price"] > 0).all()
    assert (products["stock_quantity"] >= 0).all()
    assert (orders["quantity"] > 0).all()
    assert (orders["total_amount"] > 0).all()
    assert (returns["refund_amount"] >= 0).all()


def test_data_quality_audit_and_orphans() -> None:
    issues = pd.read_csv(REPORTS_DIR / "data_quality_issues_log.csv")
    quarantine = pd.read_csv(CLEAN_DIR / "quarantined_records.csv")

    assert len(issues) == 63
    assert len(quarantine) == 42

    true_orphans = issues[issues["issue_type"] == "Orphan Return"]
    assert len(true_orphans) == 2
    assert set(true_orphans["record_id"]) == {"R00060", "R00286"}


def test_kpis_and_five_product_manual_validation() -> None:
    snapshot = json.loads((CLEAN_DIR / "kpi_snapshot.json").read_text(encoding="utf-8"))
    assert snapshot["total_orders"] == 1972
    assert snapshot["delivered_orders"] == 1619
    assert snapshot["total_returned_orders"] == 588
    assert snapshot["overall_order_return_rate_pct"] == 29.82
    assert snapshot["delivered_return_rate_pct"] == 36.32
    assert snapshot["total_refund_amount"] == 27957609.14

    val5 = pd.read_csv(CLEAN_DIR / "manual_validation_5_products.csv")
    assert len(val5) == 5
    assert set(val5["product_id"]) == {"P0013", "P0009", "P0019", "P0080", "P0095"}

    orders = pd.read_csv(CLEAN_DIR / "orders_cleaned.csv")
    returns = pd.read_csv(CLEAN_DIR / "returns_cleaned.csv")
    for row in val5.itertuples():
        sub_ord = orders[orders["product_id"] == row.product_id]
        sub_ret = returns[returns["order_id"].isin(sub_ord["order_id"])]
        expected_rate = round(sub_ret["order_id"].nunique() / sub_ord["order_id"].nunique() * 100, 2)
        assert row.order_return_rate_pct == expected_rate


def test_vercel_static_dashboard_and_assets() -> None:
    vercel_cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    assert vercel_cfg["outputDirectory"] == "public"

    payload = json.loads((PUBLIC_DIR / "data" / "dashboard_data.json").read_text(encoding="utf-8"))
    assert len(payload["orders"]) == 1972
    assert sum(r[9] for r in payload["orders"]) == 588
    assert round(sum(r[12] for r in payload["orders"]), 2) == 27957609.14

    html = (PUBLIC_DIR / "index.html").read_text(encoding="utf-8")
    for ref in re.findall(r'(?:src|href)="(assets/[^"]+|data/[^"]+|[a-z]+\.html)"', html):
        assert (PUBLIC_DIR / ref).exists(), f"Missing public asset: {ref}"


def test_oracle_sql_files_exist() -> None:
    for name in [
        "01_create_tables.sql",
        "02_load_data.sql",
        "03_analysis_queries.sql",
        "04_create_views.sql",
    ]:
        assert (SQL_DIR / name).exists()
    load_sql = (SQL_DIR / "02_load_data.sql").read_text(encoding="utf-8")
    assert "SET DEFINE OFF;" in load_sql
