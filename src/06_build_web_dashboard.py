"""Build a static, interactive Vercel-ready web dashboard under public/.

Reads:
    data/cleaned/master_orders_returns.csv
    data/cleaned/manual_validation_5_products.csv
    data/cleaned/kpi_snapshot.json
    reports/data_quality_summary.csv
    reports/data_quality_issues_log.csv
    reports/*.pdf
    diagrams/er_diagram.png

Writes:
    public/data/dashboard_data.json
    public/assets/* (copied PDFs & ER diagram for direct viewing/download)
    public/index.html

Run from project root:
    python src/06_build_web_dashboard.py
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "cleaned"
REPORTS_DIR = ROOT / "reports"
DIAGRAMS_DIR = ROOT / "diagrams"
PUBLIC_DIR = ROOT / "public"
DATA_OUT = PUBLIC_DIR / "data"
ASSETS_OUT = PUBLIC_DIR / "assets"


def build_data_payload() -> dict:
    master = pd.read_csv(CLEAN_DIR / "master_orders_returns.csv")
    val_5 = pd.read_csv(CLEAN_DIR / "manual_validation_5_products.csv")
    dq_summary = pd.read_csv(REPORTS_DIR / "data_quality_summary.csv")
    issues_df = pd.read_csv(REPORTS_DIR / "data_quality_issues_log.csv")
    snapshot = json.loads((CLEAN_DIR / "kpi_snapshot.json").read_text(encoding="utf-8"))

    # Compact order-level rows for live client-side cross-filtering
    # Fields: [oid, pid, pname, cat, odate, omonth, ostatus, qty, total, is_ret, ret_date, reason, refund, ret_status, ref_method, is_partial, days]
    rows = []
    for r in master.itertuples(index=False):
        rows.append([
            str(r.order_id),
            str(r.product_id),
            str(r.product_name),
            str(r.category),
            str(r.order_date),
            str(r.order_month),
            str(r.order_status),
            int(r.quantity),
            round(float(r.total_amount), 2),
            int(r.is_returned),
            "" if pd.isna(r.return_date) else str(r.return_date),
            "" if pd.isna(r.return_reason) else str(r.return_reason),
            round(float(r.refund_amount_filled), 2),
            "" if pd.isna(r.return_status) else str(r.return_status),
            "" if pd.isna(r.refund_method) else str(r.refund_method),
            "" if pd.isna(r.is_partial_refund) else str(r.is_partial_refund),
            None if pd.isna(r.days_to_return) else int(r.days_to_return),
            str(r.city),
        ])

    return {
        "meta": {
            "generated_from": "data/cleaned/master_orders_returns.csv",
            "min_date": str(master["order_date"].min()),
            "max_date": str(master["order_date"].max()),
            "categories": sorted(master["category"].unique().tolist()),
            "reasons": sorted([x for x in master["return_reason"].dropna().unique().tolist() if x]),
            "true_orphan_returns": int(snapshot["true_orphan_returns"]),
            "parent_quarantined_returns": int(snapshot["parent_quarantined_returns"]),
            "total_issues_logged": int(snapshot["total_issues_logged"]),
            "total_quarantined": int(sum(snapshot["quarantined_row_counts"].values())),
        },
        "orders": rows,
        "manual_validation": val_5.to_dict(orient="records"),
        "dq_summary": dq_summary.to_dict(orient="records"),
        "dq_issues": issues_df.fillna("").to_dict(orient="records"),
    }


def copy_assets() -> None:
    ASSETS_OUT.mkdir(parents=True, exist_ok=True)
    for src, name in [
        (REPORTS_DIR / "problem_statement_and_kpis.pdf", "problem_statement_and_kpis.pdf"),
        (REPORTS_DIR / "data_quality_report.pdf", "data_quality_report.pdf"),
        (REPORTS_DIR / "data_quality_report.csv", "data_quality_report.csv"),
        (REPORTS_DIR / "business_insights.pdf", "business_insights.pdf"),
        (DIAGRAMS_DIR / "er_diagram.png", "er_diagram.png"),
        (DIAGRAMS_DIR / "dashboard_mockup.png", "dashboard_mockup.png"),
    ]:
        if src.exists():
            shutil.copy2(src, ASSETS_OUT / name)


def main() -> None:
    DATA_OUT.mkdir(parents=True, exist_ok=True)
    copy_assets()
    payload = build_data_payload()
    out_json = DATA_OUT / "dashboard_data.json"
    out_json.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    size_kb = out_json.stat().st_size / 1024
    print(f"Wrote {out_json} ({len(payload['orders']):,} orders, {size_kb:.1f} KB)")
    print(f"Copied reports & ER diagram into {ASSETS_OUT}")


if __name__ == "__main__":
    main()
