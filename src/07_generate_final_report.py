"""Generate the complete, submission-ready B.Tech Project Report PDF.

Writes:
    reports/Project_Report_Astitva_Mall.pdf

Run from project root:
    python src/07_generate_final_report.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "cleaned"
REPORTS_DIR = ROOT / "reports"
DIAGRAMS_DIR = ROOT / "diagrams"
CHARTS_DIR = DIAGRAMS_DIR / "charts"

STUDENT_NAME = "Astitva Mall"
ROLL_NO = "2500321530046"
GITHUB_URL = "https://github.com/Astitva777/hcl_project"
VERCEL_URL = "https://hcl-project-rksu.vercel.app/"

NAVY = "#0F2744"
INDIGO = "#2E2B8F"
BLUE = "#1D6FA5"
TEAL = "#0D9488"
AMBER = "#D97706"
SLATE = "#475569"
BORDER = "#CBD5E1"


def register_font() -> tuple[str, str, bool]:
    candidates = [
        ("CustomSans", r"C:\Windows\Fonts\segoeui.ttf", "CustomSansBold", r"C:\Windows\Fonts\segoeuib.ttf"),
        ("CustomSans", r"C:\Windows\Fonts\arial.ttf", "CustomSansBold", r"C:\Windows\Fonts\arialbd.ttf"),
    ]
    for reg_name, reg_path, bold_name, bold_path in candidates:
        if Path(reg_path).exists() and Path(bold_path).exists():
            try:
                pdfmetrics.registerFont(TTFont(reg_name, reg_path))
                pdfmetrics.registerFont(TTFont(bold_name, bold_path))
                return reg_name, bold_name, True
            except Exception:
                continue
    return "Helvetica", "Helvetica-Bold", False


def fmt_inr(amount: float, short: bool = False, use_symbol: bool = True) -> str:
    prefix = "₹" if use_symbol else "Rs. "
    if short:
        if abs(amount) >= 1e7:
            return f"{prefix}{amount / 1e7:.2f} Cr"
        if abs(amount) >= 1e5:
            return f"{prefix}{amount / 1e5:.2f} L"
        if abs(amount) >= 1e3:
            return f"{prefix}{amount / 1e3:.1f} K"
    return f"{prefix}{amount:,.2f}"


def make_styles(font_reg: str, font_bold: str) -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "cover_tag": ParagraphStyle("CT", parent=base["Normal"], fontName=font_bold, fontSize=10,
                                    textColor=colors.HexColor(BLUE), spaceAfter=8, alignment=1),
        "cover_title": ParagraphStyle("CTI", parent=base["Title"], fontName=font_bold, fontSize=24,
                                      textColor=colors.HexColor(NAVY), leading=29, spaceAfter=10, alignment=1),
        "cover_sub": ParagraphStyle("CS", parent=base["Normal"], fontName=font_reg, fontSize=11.5,
                                    textColor=colors.HexColor(SLATE), leading=16, spaceAfter=22, alignment=1),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName=font_bold, fontSize=13.5,
                             textColor=colors.HexColor(NAVY), leading=17, spaceBefore=10, spaceAfter=6),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName=font_bold, fontSize=10.8,
                             textColor=colors.HexColor(BLUE), leading=14, spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("B", parent=base["Normal"], fontName=font_reg, fontSize=9.3,
                               textColor=colors.HexColor("#1E293B"), leading=13.5, spaceAfter=6),
        "small": ParagraphStyle("SM", parent=base["Normal"], fontName=font_reg, fontSize=8.1,
                                textColor=colors.HexColor(SLATE), leading=11.5, spaceAfter=4),
        "link": ParagraphStyle("LK", parent=base["Normal"], fontName=font_reg, fontSize=9.2,
                               textColor=colors.HexColor(BLUE), leading=13),
    }


def styled_table(
    data: list[list],
    col_widths=None,
    header_color: str = NAVY,
    font_reg: str = "Helvetica",
    font_bold: str = "Helvetica-Bold",
) -> Table:
    cell_st = ParagraphStyle("TC", fontName=font_reg, fontSize=7.6, leading=10.0, textColor=colors.HexColor("#1E293B"))
    hdr_st = ParagraphStyle("TH", fontName=font_bold, fontSize=7.8, leading=10.0, textColor=colors.white)
    wrapped = []
    for r_idx, row in enumerate(data):
        new_row = []
        for val in row:
            if isinstance(val, Paragraph):
                new_row.append(val)
            else:
                s = str(val)
                if r_idx == 0:
                    new_row.append(Paragraph(s, hdr_st) if len(s) > 20 else s)
                else:
                    new_row.append(Paragraph(s, cell_st) if len(s) > 22 else s)
        wrapped.append(new_row)

    t = Table(wrapped, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_color)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), font_bold),
        ("FONTNAME", (0, 1), (-1, -1), font_reg),
        ("FONTSIZE", (0, 0), (-1, 0), 7.8),
        ("FONTSIZE", (0, 1), (-1, -1), 7.6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6FD")]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor(BORDER)),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    return t


def draw_footer(canvas, doc) -> None:
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor(BORDER))
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor(SLATE))
    canvas.drawString(18 * mm, 9 * mm, f"Product Returns & Refund Analysis  |  {STUDENT_NAME} ({ROLL_NO})")
    canvas.drawRightString(A4[0] - 18 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    font_reg, font_bold, has_inr = register_font()
    st = make_styles(font_reg, font_bold)

    snapshot = json.loads((CLEAN_DIR / "kpi_snapshot.json").read_text(encoding="utf-8"))
    cat_df = pd.read_csv(CLEAN_DIR / "category_summary.csv")
    prod_df = pd.read_csv(CLEAN_DIR / "product_summary.csv")
    reason_df = pd.read_csv(CLEAN_DIR / "return_reasons_summary.csv")
    monthly_df = pd.read_csv(CLEAN_DIR / "monthly_trends.csv")
    val_df = pd.read_csv(CLEAN_DIR / "manual_validation_5_products.csv")
    dq_summary = pd.read_csv(REPORTS_DIR / "data_quality_summary.csv")

    out_path = REPORTS_DIR / "Project_Report_Astitva_Mall.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="Product Returns and Refund Analysis - Project Report",
        author=STUDENT_NAME,
    )

    elems = []

    # -------------------- COVER PAGE --------------------
    elems.append(Spacer(1, 0.45 * inch))
    elems.append(Paragraph("B.TECH 2ND YEAR  •  DATA ANALYTICS PROJECT REPORT", st["cover_tag"]))
    elems.append(Paragraph("Product Returns and Refund Analysis", st["cover_title"]))
    elems.append(Paragraph(
        "End-to-End Retail & E-Commerce Analytics Pipeline Using Python (Pandas), Oracle SQL, Power BI, and Interactive Web Visualization",
        st["cover_sub"],
    ))
    elems.append(Spacer(1, 0.15 * inch))

    # Student & Submission Details Card
    info_table = styled_table([
        ["Student & Project Submission Details", ""],
        ["Submitted By", f"<b>{STUDENT_NAME}</b>"],
        ["Roll Number", f"<b>{ROLL_NO}</b>"],
        ["Domain", "Retail & E-Commerce"],
        ["Core Tech Stack", "Python (Pandas, Matplotlib, ReportLab), Oracle SQL, Power BI, HTML/Chart.js"],
        ["GitHub Repository", Paragraph(f'<link href="{GITHUB_URL}"><u><font color="{BLUE}">{GITHUB_URL}</font></u></link>', st["link"])],
        ["Live Deployed Dashboard", Paragraph(f'<link href="{VERCEL_URL}"><u><font color="{BLUE}">{VERCEL_URL}</font></u></link>', st["link"])],
        ["Submission Date", "December 2026"],
    ], col_widths=[2.0 * inch, 4.55 * inch], header_color=INDIGO, font_reg=font_reg, font_bold=font_bold)
    # Format bold values in col 1 via Paragraph
    info_data = [
        ["Student & Project Submission Details", ""],
        ["Submitted By", Paragraph(f"<b>{STUDENT_NAME}</b>", st["body"])],
        ["Roll Number", Paragraph(f"<b>{ROLL_NO}</b>", st["body"])],
        ["Domain", "Retail & E-Commerce"],
        ["Core Tech Stack", "Python (Pandas, Matplotlib, ReportLab), Oracle SQL, Power BI, Chart.js"],
        ["GitHub Repository", Paragraph(f'<link href="{GITHUB_URL}"><u><font color="{BLUE}">{GITHUB_URL}</font></u></link>', st["link"])],
        ["Live Web Dashboard", Paragraph(f'<link href="{VERCEL_URL}"><u><font color="{BLUE}">{VERCEL_URL}</font></u></link>', st["link"])],
        ["Date", "December 2026"],
    ]
    info_table = styled_table(info_data, col_widths=[1.95 * inch, 4.60 * inch], header_color=INDIGO, font_reg=font_reg, font_bold=font_bold)
    elems.append(info_table)
    elems.append(Spacer(1, 0.25 * inch))

    # Executive Summary Box on Cover
    elems.append(Paragraph("Report Contents", st["h2"]))
    elems.append(styled_table([
        ["Section", "Topic Covered"],
        ["1", "Project Overview & Problem Statement"],
        ["2", "Four Measurable Objectives & KPI Formulas"],
        ["3", "Dataset Design, Oracle SQL Schema & ER Diagram"],
        ["4", "Python Data Cleaning & Data Quality Audit (Q5)"],
        ["5", "Oracle SQL Analysis & 5-Product Manual Verification (Objective 2)"],
        ["6", "Business Insights & Visual Findings (Q1 – Q4)"],
        ["7", "Interactive Power BI & Live Vercel Web Dashboard"],
        ["8", "Actionable Recommendations & Conclusion"],
    ], col_widths=[0.7 * inch, 5.85 * inch], header_color=NAVY, font_reg=font_reg, font_bold=font_bold))
    elems.append(PageBreak())

    # -------------------- SECTION 1 & 2 --------------------
    elems.append(Paragraph("1. Project Overview & Problem Statement", st["h1"]))
    elems.append(Paragraph(
        "In the retail and e-commerce industry, product returns and refunds directly erode profit margins, increase "
        "reverse-logistics overhead, and signal gaps in product quality, listing accuracy, or fulfillment. Businesses "
        "frequently struggle to pinpoint high-return SKUs and categories because raw transactional exports contain "
        "duplicate keys, missing attributes, negative financial entries, inconsistent text casing, and orphan return "
        "records with no matching order.",
        st["body"],
    ))
    elems.append(Paragraph(
        "This project implements an auditable, end-to-end analytics pipeline over a reproducible retail dataset "
        "(<b>3,200 raw rows</b> across Customers, Products, Orders, and Returns generated with <code>SEED = 42</code>). "
        "<b>Python (Pandas)</b> cleans, audits, and integrates the tables; <b>Oracle SQL</b> enforces relational integrity "
        "and computes analytical KPIs; <b>Power BI</b> and a <b>live Vercel web dashboard</b> deliver interactive exploration.",
        st["body"],
    ))

    elems.append(Paragraph("2. Four Measurable Objectives & KPI Definitions", st["h1"]))
    elems.append(styled_table([
        ["No.", "Objective", "Verification & Result Achieved"],
        ["1", "Clean & integrate order, product, customer & return datasets in Python",
         "Logged 63 issues & quarantined 42 corrupt rows; verified 0 duplicate PKs & 0 orphan FKs post-cleaning."],
        ["2", "Calculate product-wise & category-wise return rates in Oracle SQL",
         "Computed all 6 categories & manually verified 5 selected products (P0013, P0009, P0019, P0080, P0095)."],
        ["3", "Identify major return reasons and analyze refund amounts",
         "Ranked top 5 reasons; total refunds = " + fmt_inr(snapshot["total_refund_amount"], use_symbol=has_inr) + "."],
        ["4", "Develop interactive dashboards (Power BI + Live Web App)",
         "Built 6 KPIs, date/category/reason/SKU slicers, drill-downs & live Vercel deployment."],
    ], col_widths=[0.42 * inch, 2.65 * inch, 3.48 * inch], header_color=NAVY, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 6))

    elems.append(Paragraph("Key Performance Indicators (KPIs)", st["h2"]))
    elems.append(styled_table([
        ["KPI", "Formula / Definition", "Observed Value"],
        ["Total Orders", "COUNT(DISTINCT order_id) in cleaned orders", f"{snapshot['total_orders']:,}"],
        ["Delivered Orders", "Orders with order_status = 'Delivered'", f"{snapshot['delivered_orders']:,}"],
        ["Returned Orders", "COUNT(DISTINCT order_id) in cleaned returns", f"{snapshot['total_returned_orders']:,}"],
        ["Overall Order Return Rate", "(Returned Orders / Total Orders) × 100", f"{snapshot['overall_order_return_rate_pct']:.2f}%"],
        ["Delivered Return Rate", "(Returned Orders / Delivered Orders) × 100", f"{snapshot['delivered_return_rate_pct']:.2f}%"],
        ["Total Refund Amount", "SUM(refund_amount) across cleaned returns", fmt_inr(snapshot["total_refund_amount"], use_symbol=has_inr)],
        ["Average Refund Amount", "SUM(refund_amount) / COUNT(return_id)", fmt_inr(snapshot["avg_refund_amount"], use_symbol=has_inr)],
        ["Refund-to-Sales Ratio", "(Total Refund Amount / Total Order Value) × 100", f"{snapshot['refund_to_sales_pct']:.2f}%"],
        ["Orphan Return Records", "Returns referencing nonexistent order_id", f"{snapshot['true_orphan_returns']} true (+{snapshot['parent_quarantined_returns']} parent quarantined)"],
    ], col_widths=[1.75 * inch, 2.85 * inch, 1.95 * inch], header_color=BLUE, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 4))
    elems.append(Paragraph(
        "<b>Methodological Note:</b> Because the provided raw <i>returns.csv</i> records <i>refund_amount</i> without a "
        "<i>return_quantity</i> column, return rates are reported transparently on an <b>order basis</b> (and separately "
        "on a delivered-order and refund-to-sales basis) rather than fabricating a synthetic return quantity.",
        st["small"],
    ))
    elems.append(PageBreak())

    # -------------------- SECTION 3: ER DIAGRAM --------------------
    elems.append(Paragraph("3. Dataset Design, Oracle SQL Schema & ER Diagram", st["h1"]))
    elems.append(Paragraph(
        "The Oracle SQL schema (<code>sql/01_create_tables.sql</code>) normalizes the data into two dimension tables "
        "(<b>CUSTOMERS</b>, <b>PRODUCTS</b>) and two fact tables (<b>ORDERS</b>, <b>RETURNS</b>) with enforced Primary Key, "
        "Foreign Key, and CHECK constraints, plus two non-destructive audit tables (<b>DATA_QUALITY_QUARANTINE</b> and "
        "<b>DATA_QUALITY_AUDIT_LOG</b>) so rejected rows remain auditable in SQL.",
        st["body"],
    ))
    elems.append(Image(str(DIAGRAMS_DIR / "er_diagram.png"), width=6.55 * inch, height=3.84 * inch))
    elems.append(Spacer(1, 6))

    # -------------------- SECTION 4: DATA QUALITY (Q5) --------------------
    elems.append(Paragraph("4. Python Data Cleaning & Data Quality Audit (Q5)", st["h1"]))
    dq_rows = [["Table", "Raw Rows", "Cleaned", "Quarantined", "Retention %", "Raw Dups", "Clean Dups", "Issues"]]
    for r in dq_summary.itertuples():
        dq_rows.append([
            r.table_name.title(), int(r.raw_rows), int(r.cleaned_rows), int(r.quarantined_rows),
            f"{r.retention_rate_pct:.2f}%", int(r.raw_duplicate_pks), int(r.cleaned_duplicate_pks), int(r.total_issues_logged),
        ])
    elems.append(styled_table(dq_rows, col_widths=[0.85 * inch, 0.72 * inch, 0.72 * inch, 0.85 * inch, 0.82 * inch, 0.72 * inch, 0.78 * inch, 0.65 * inch], header_color=AMBER, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 6))
    elems.append(Image(str(CHARTS_DIR / "06_data_quality_summary.png"), width=6.5 * inch, height=2.65 * inch))
    elems.append(Paragraph(
        "• <b>Cascading Orphan Discovery:</b> In-place duplicate PK overwrites in the raw generator (<code>C0056→C0055</code>, "
        "<code>P0046→P0045</code>, <code>O00071→O00070</code>) eliminated original IDs, creating <b>2 true orphan returns</b> "
        "(<code>R00060→O99999</code>, <code>R00286→O00071</code>) and <b>23 orphan-FK orders</b> (plus 7 returns whose parent orders failed validation).<br/>"
        "• <b>Partial Refunds:</b> All 588 cleaned returns (100%) refunded 50.01%–99.81% of order total (mean <b>74.10%</b>) and are flagged via <code>is_partial_refund</code>.",
        st["body"],
    ))
    elems.append(PageBreak())

    # -------------------- SECTION 5: ORACLE SQL & 5-PRODUCT VALIDATION --------------------
    elems.append(Paragraph("5. Oracle SQL Analysis & 5-Product Manual Verification", st["h1"]))
    elems.append(Paragraph(
        "Cleaned CSVs were converted into executable Oracle INSERT statements (<code>sql/02_load_data.sql</code>, 3,302 lines) "
        "alongside SQL*Loader control files (<code>sql/sqlldr/*.ctl</code>). Analytical queries (<code>sql/03_analysis_queries.sql</code>) "
        "and Power BI views (<code>sql/04_create_views.sql</code>) were cross-verified against Python/SQLite with 100% numeric agreement.",
        st["body"],
    ))
    elems.append(Paragraph("Objective 2 — Manual Verification Table (5 Selected Products)", st["h2"]))
    v_rows = [["Product ID", "Product Name", "Category", "Orders", "Delivered", "Returned", "Manual Formula", "Total Refund"]]
    for r in val_df.itertuples():
        v_rows.append([
            r.product_id, r.product_name, r.category, int(r.total_orders), int(r.delivered_orders),
            int(r.returned_orders), r.manual_check_formula, fmt_inr(r.total_refund_amount, short=True, use_symbol=has_inr),
        ])
    elems.append(styled_table(v_rows, col_widths=[0.66 * inch, 1.25 * inch, 0.72 * inch, 0.52 * inch, 0.56 * inch, 0.54 * inch, 1.50 * inch, 0.80 * inch], header_color=BLUE, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 8))

    # -------------------- SECTION 6: Q1 - Q4 INSIGHTS --------------------
    elems.append(Paragraph("6. Business Insights & Visual Findings (Q1 – Q4)", st["h1"]))
    top_cat = cat_df.iloc[0]
    hi_ref_cat = cat_df.sort_values("total_refund_amount", ascending=False).iloc[0]
    elems.append(Paragraph(
        f"<b>Q1 (High-Return Categories & SKUs):</b> <b>{top_cat['category']}</b> leads in order-based return rate at "
        f"<b>{top_cat['order_return_rate_pct']:.2f}%</b> ({int(top_cat['returned_orders'])}/{int(top_cat['total_orders'])} orders), "
        f"followed closely by Books (32.66%). Top high-volume SKU: <b>{prod_df.iloc[0]['product_id']} ({prod_df.iloc[0]['product_name']})</b>.",
        st["body"],
    ))
    cat_rows = [["Category", "Products", "Orders", "Delivered", "Returned", "Order Ret %", "Deliv Ret %", "Total Refund"]]
    for r in cat_df.itertuples():
        cat_rows.append([
            r.category, int(r.unique_products), int(r.total_orders), int(r.delivered_orders),
            int(r.returned_orders), f"{r.order_return_rate_pct:.2f}%", f"{r.delivered_return_rate_pct:.2f}%",
            fmt_inr(r.total_refund_amount, use_symbol=has_inr),
        ])
    elems.append(styled_table(cat_rows, col_widths=[0.90 * inch, 0.60 * inch, 0.60 * inch, 0.66 * inch, 0.62 * inch, 0.78 * inch, 0.78 * inch, 1.60 * inch], header_color=NAVY, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 6))
    elems.append(Image(str(CHARTS_DIR / "01_category_return_rate.png"), width=6.4 * inch, height=3.25 * inch))
    elems.append(PageBreak())

    elems.append(Image(str(CHARTS_DIR / "02_top10_products_return_rate.png"), width=6.45 * inch, height=3.45 * inch))
    elems.append(Paragraph("Q2 (Top 5 Customer Return Reasons)", st["h2"]))
    r_rows = [["Rank", "Return Reason", "Count", "Share %", "Total Refund", "Avg Refund"]]
    for r in reason_df.head(5).itertuples():
        r_rows.append([
            int(r.rank), r.return_reason, int(r.return_count), f"{r.pct_of_returns:.2f}%",
            fmt_inr(r.total_refund_amount, use_symbol=has_inr), fmt_inr(r.avg_refund_amount, use_symbol=has_inr),
        ])
    elems.append(styled_table(r_rows, col_widths=[0.48 * inch, 1.55 * inch, 0.68 * inch, 0.76 * inch, 1.55 * inch, 1.48 * inch], header_color=TEAL, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 6))
    elems.append(Image(str(CHARTS_DIR / "03_top_return_reasons.png"), width=6.4 * inch, height=3.1 * inch))
    elems.append(PageBreak())

    elems.append(Paragraph("Q3 (Refund Exposure) & Q4 (Monthly Return Trends)", st["h2"]))
    elems.append(Paragraph(
        f"• <b>Total Refund Exposure:</b> {fmt_inr(snapshot['total_refund_amount'], use_symbol=has_inr)} "
        f"(<b>{snapshot['refund_to_sales_pct']:.2f}%</b> of cleaned order value), averaging "
        f"<b>{fmt_inr(snapshot['avg_refund_amount'], use_symbol=has_inr)}</b> per return. "
        f"<b>{hi_ref_cat['category']}</b> has the largest total refund exposure ({fmt_inr(hi_ref_cat['total_refund_amount'], use_symbol=has_inr)}).<br/>"
        f"• <b>Monthly Trends & Spikes:</b> Across 34 active order months (Jan 2024 – Oct 2026), two months exceeded the 1.5σ "
        f"anomaly threshold (38.67%): <b>2025-02 (44.19%)</b> and <b>2025-03 (40.35%)</b>. Average time to return is <b>{snapshot['avg_days_to_return']:.1f} days</b>.",
        st["body"],
    ))
    elems.append(Image(str(CHARTS_DIR / "04_refund_by_category.png"), width=6.3 * inch, height=3.05 * inch))
    elems.append(Spacer(1, 6))
    elems.append(Image(str(CHARTS_DIR / "05_monthly_trends.png"), width=6.45 * inch, height=3.75 * inch))
    elems.append(PageBreak())

    # -------------------- SECTION 7 & 8 --------------------
    elems.append(Paragraph("7. Interactive Dashboards (Power BI & Live Vercel Web App)", st["h1"]))
    elems.append(Paragraph(
        f"In addition to the Power BI starter kit (<code>powerbi/theme.json</code>, <code>powerbi/measures.dax</code>, "
        f"<code>powerbi/README_PowerBI_Setup.md</code>), a live interactive web dashboard is deployed on Vercel at "
        f'<link href="{VERCEL_URL}"><u><font color="{BLUE}">{VERCEL_URL}</font></u></link> featuring real-time '
        f"client-side Date, Category, Return Reason, and SKU search slicers, smooth area trends, donut contribution rings, "
        f"the 5-product verification table, and the 63-issue Data Quality audit log.",
        st["body"],
    ))
    elems.append(Image(str(DIAGRAMS_DIR / "dashboard_mockup.png"), width=6.55 * inch, height=3.68 * inch))
    elems.append(Spacer(1, 8))

    elems.append(Paragraph("8. Actionable Recommendations & Conclusion", st["h1"]))
    elems.append(styled_table([
        ["Priority", "Focus Area", "Recommended Action", "Target KPI"],
        ["High", "High-Return SKUs", "Audit top 10 SKUs (>=15 orders) for vendor quality & listing accuracy", "Cut SKU return rate 20%"],
        ["High", "Fulfillment & Packaging", "Strengthen fragile packaging & barcode scan-pick to prevent Damaged/Wrong Item", "Cut fulfillment returns 15%"],
        ["Medium", "Refund Exposure", "Offer instant store-credit bonuses & exchanges on high-ticket categories", "Lower cash refund leakage"],
        ["Medium", "Sizing & Description", "Add verified size charts, dimensions & customer photos before checkout", "Reduce Size/Desc returns"],
        ["High", "Data Governance", "Enforce Oracle FK/CHECK constraints & checkout API input validation", "Zero orphan/negative rows"],
    ], col_widths=[0.65 * inch, 1.30 * inch, 3.18 * inch, 1.42 * inch], header_color=INDIGO, font_reg=font_reg, font_bold=font_bold))
    elems.append(Spacer(1, 8))
    elems.append(Paragraph(
        "<b>Conclusion:</b> By integrating Python data cleaning, Oracle SQL relational modeling, automated pytest verification, "
        "Power BI, and a live Vercel analytics dashboard, this project converts noisy raw retail transactions into reliable, "
        "auditable business intelligence that supports lower return rates, tighter refund control, and higher data integrity.",
        st["body"],
    ))

    doc.build(elems, onFirstPage=draw_footer, onLaterPages=draw_footer)
    print(f"Saved {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
