"""
report_generator.py
-------------------
Generates:
  1. CSV summary report
  2. Text / console report
  3. PDF report (optional – requires fpdf2)
"""

import os
import json
import pandas as pd
from datetime import datetime


# ── Text Report ───────────────────────────────────────────────────────────────

def generate_text_report(ticker: str,
                          stats: dict,
                          sharpe: float,
                          max_dd: float,
                          output_dir: str = "reports") -> str:
    """
    Write a plain-text analysis report and print it to console.
    Returns path to saved .txt file.
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    filename  = os.path.join(output_dir, f"{ticker}_report.txt")

    lines = [
        "=" * 62,
        f"  STOCK MARKET DATA ANALYZER  –  {ticker}",
        f"  Generated : {timestamp}",
        "=" * 62,
        "",
        "⚠  DISCLAIMER: This report is for EDUCATIONAL PURPOSES ONLY.",
        "   It does NOT constitute financial advice.",
        "",
        "── PRICE STATISTICS ─────────────────────────────────────────",
    ]

    for k, v in stats.items():
        lines.append(f"  {k:<30} {v}")

    lines += [
        "",
        "── RISK METRICS ─────────────────────────────────────────────",
        f"  {'Annualised Sharpe Ratio':<30} {sharpe:.4f}",
        f"  {'Maximum Drawdown (%)':<30} {max_dd:.4f}%",
        "",
        "── INTERPRETATION ───────────────────────────────────────────",
        f"  Sharpe > 1  →  Good risk-adjusted return",
        f"  Sharpe > 2  →  Very good",
        f"  Sharpe < 0  →  Negative excess return vs risk-free rate",
        "",
        f"  Max Drawdown shows the worst peak-to-trough loss.",
        f"  The lower (more negative) it is, the riskier the asset.",
        "",
        "=" * 62,
        "  End of Report",
        "=" * 62,
    ]

    report_text = "\n".join(lines)
    print(report_text)

    with open(filename, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"\n[INFO] Text report saved → {filename}")
    return filename


# ── CSV Report ────────────────────────────────────────────────────────────────

def generate_csv_report(df: pd.DataFrame, ticker: str,
                         output_dir: str = "reports") -> str:
    """
    Save the full enriched dataframe (Close, MAs, Returns, Volatility) as CSV.
    """
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, f"{ticker}_analysis.csv")
    df.to_csv(filename)
    print(f"[INFO] CSV report saved → {filename}")
    return filename


# ── JSON Summary ──────────────────────────────────────────────────────────────

def generate_json_summary(ticker: str, stats: dict,
                           sharpe: float, max_dd: float,
                           output_dir: str = "reports") -> str:
    """
    Save a machine-readable JSON summary (useful for APIs / dashboards).
    """
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, f"{ticker}_summary.json")

    summary = {
        "ticker":    ticker,
        "generated": datetime.now().isoformat(),
        "statistics": stats,
        "risk": {
            "sharpe_ratio":   sharpe,
            "max_drawdown_%": max_dd,
        },
        "disclaimer": "For educational purposes only. Not financial advice.",
    }

    with open(filename, "w") as f:
        json.dump(summary, f, indent=4, default=str)

    print(f"[INFO] JSON summary saved → {filename}")
    return filename


# ── PDF Report ────────────────────────────────────────────────────────────────

def generate_pdf_report(ticker: str, stats: dict,
                         sharpe: float, max_dd: float,
                         chart_paths: list = None,
                         output_dir: str = "reports") -> str:
    """
    Generate a professional PDF report using fpdf2.
    Falls back gracefully if fpdf2 is not installed.
    """
    try:
        from fpdf import FPDF
    except ImportError:
        print("[WARNING] fpdf2 not installed. Run: pip install fpdf2")
        print("[INFO] Skipping PDF generation.")
        return ""

    os.makedirs(output_dir, exist_ok=True)
    filename  = os.path.join(output_dir, f"{ticker}_report.pdf")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # ── Cover Page ─────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.set_fill_color(15, 23, 42)   # dark navy
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_text_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 28)
    pdf.ln(40)
    pdf.cell(0, 14, "Stock Market Data Analyzer", align="C", ln=True)

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(37, 99, 235)
    pdf.cell(0, 12, ticker, align="C", ln=True)

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(148, 163, 184)
    pdf.ln(4)
    pdf.cell(0, 8, f"Analysis Report  |  Generated: {timestamp}", align="C", ln=True)
    pdf.ln(8)

    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(239, 68, 68)
    pdf.cell(0, 6,
             "DISCLAIMER: For educational purposes only. Not financial advice.",
             align="C", ln=True)

    # ── Stats Page ─────────────────────────────────────────────────────────
    pdf.add_page()
    _pdf_section(pdf, "Price Statistics")
    for k, v in stats.items():
        _pdf_row(pdf, str(k), str(v))

    pdf.ln(8)
    _pdf_section(pdf, "Risk Metrics")
    _pdf_row(pdf, "Annualised Sharpe Ratio", f"{sharpe:.4f}")
    _pdf_row(pdf, "Maximum Drawdown (%)",    f"{max_dd:.4f}%")

    pdf.ln(8)
    _pdf_section(pdf, "Interpretation")
    notes = [
        "Sharpe Ratio > 1.0 - Good risk-adjusted return",
        "Sharpe Ratio > 2.0 - Very good performance",
        "Sharpe Ratio < 0   - Negative excess return",
        "Higher (less negative) drawdown - Less risky asset",
    ]
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(15, 23, 42)
    for note in notes:
        pdf.cell(6), pdf.cell(0, 7, f"- {note}", ln=True)

    # ── Chart Pages ────────────────────────────────────────────────────────
    if chart_paths:
        for path in chart_paths:
            if path and os.path.exists(path):
                pdf.add_page()
                chart_name = os.path.basename(path).replace("_", " ").replace(".png", "")
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(15, 23, 42)
                pdf.cell(0, 10, chart_name.title(), ln=True)
                pdf.ln(2)
                try:
                    pdf.image(path, x=10, w=190)
                except Exception as e:
                    pdf.cell(0, 8, f"[Chart unavailable: {e}]", ln=True)

    pdf.output(filename)
    print(f"[INFO] PDF report saved → {filename}")
    return filename


# ── Helpers ───────────────────────────────────────────────────────────────────

def _pdf_section(pdf, title: str):
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_fill_color(37, 99, 235)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, f"  {title}", fill=True, ln=True)
    pdf.ln(2)


def _pdf_row(pdf, label: str, value: str):
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(90, 7, f"  {label}")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 7, value, ln=True)
