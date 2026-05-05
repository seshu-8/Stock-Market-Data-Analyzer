"""
main.py
-------
Entry point for the Stock Market Data Analyzer.

Usage:
    python main.py                        # uses defaults
    python main.py --ticker MSFT --start 2022-01-01 --end 2024-01-01
    python main.py --csv data/MY_FILE.csv --ticker MYSTOCK
    python main.py --sample               # offline demo with generated CSV
"""

import argparse
import sys
import os

# ── Make sure src/ is importable ─────────────────────────────────────────────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from data_fetcher      import (fetch_stock_data, load_from_csv,
                                save_to_csv, generate_sample_csv,
                                get_company_info)
from data_cleaner      import clean_stock_data, get_data_summary, validate_price_logic
from analyzer          import (full_analysis, calculate_price_statistics,
                                calculate_sharpe_ratio, calculate_max_drawdown)
from visualizer        import (plot_closing_price, plot_daily_returns,
                                plot_cumulative_return, plot_volatility,
                                plot_volume, plot_dashboard)
from report_generator  import (generate_text_report, generate_csv_report,
                                generate_json_summary, generate_pdf_report)


# ── Defaults ──────────────────────────────────────────────────────────────────
DEFAULT_TICKER = "AAPL"
DEFAULT_START  = "2022-01-01"
DEFAULT_END    = "2024-01-01"
OUTPUT_DIR     = "outputs"
REPORT_DIR     = "reports"
DATA_DIR       = "data"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Stock Market Data Analyzer – Python Course Project"
    )
    parser.add_argument("--ticker", default=DEFAULT_TICKER,
                        help="Stock ticker symbol (default: AAPL)")
    parser.add_argument("--start",  default=DEFAULT_START,
                        help="Start date YYYY-MM-DD (default: 2022-01-01)")
    parser.add_argument("--end",    default=DEFAULT_END,
                        help="End date YYYY-MM-DD (default: 2024-01-01)")
    parser.add_argument("--csv",    default=None,
                        help="Path to local CSV file (offline fallback)")
    parser.add_argument("--sample", action="store_true",
                        help="Use auto-generated sample data (offline demo)")
    return parser.parse_args()


def banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║        STOCK MARKET DATA ANALYZER  v1.0                  ║
║        Python Course Project – GitHub Portfolio          ║
║  ⚠  NOT financial advice – Educational use only          ║
╚══════════════════════════════════════════════════════════╝
    """)


def main():
    banner()
    args = parse_args()
    ticker = args.ticker.upper()

    # ── STEP 1: Fetch / Load Data ─────────────────────────────────────────────
    print("\n📥  STEP 1: Data Collection")
    print("-" * 45)

    if args.sample:
        csv_path = generate_sample_csv(DATA_DIR)
        df_raw   = load_from_csv(csv_path)
        ticker   = "SAMPLE"
    elif args.csv:
        df_raw = load_from_csv(args.csv)
    else:
        df_raw = fetch_stock_data(ticker, args.start, args.end)
        if not df_raw.empty:
            save_to_csv(df_raw, ticker, DATA_DIR)

    if df_raw.empty:
        print("\n[ERROR] No data available. Try --sample for offline demo.")
        sys.exit(1)

    # Company info (live only)
    if not args.sample and not args.csv:
        print("\n🏢  Company Info")
        info = get_company_info(ticker)
        for k, v in info.items():
            if k != "Description":
                print(f"  {k:<15} {v}")

    # ── STEP 2: Clean Data ────────────────────────────────────────────────────
    print("\n🧹  STEP 2: Data Cleaning")
    print("-" * 45)
    df_clean = clean_stock_data(df_raw)
    df_clean = validate_price_logic(df_clean)

    summary  = get_data_summary(df_clean)
    for k, v in summary.items():
        print(f"  {k:<25} {v}")

    # ── STEP 3: Analysis ──────────────────────────────────────────────────────
    print("\n📊  STEP 3: Financial Analysis")
    print("-" * 45)
    df_analysis = full_analysis(df_clean)

    stats   = calculate_price_statistics(df_analysis)
    sharpe  = calculate_sharpe_ratio(df_analysis)
    max_dd  = calculate_max_drawdown(df_analysis)

    print("\n  Price Statistics:")
    for k, v in stats.items():
        print(f"  {k:<30} {v}")

    print(f"\n  Annualised Sharpe Ratio : {sharpe:.4f}")
    print(f"  Maximum Drawdown        : {max_dd:.4f}%")

    # ── STEP 4: Visualisation ─────────────────────────────────────────────────
    print("\n🎨  STEP 4: Generating Charts")
    print("-" * 45)
    chart_paths = []
    chart_paths.append(plot_closing_price(df_analysis, ticker, OUTPUT_DIR))
    chart_paths.append(plot_daily_returns(df_analysis, ticker, OUTPUT_DIR))
    chart_paths.append(plot_cumulative_return(df_analysis, ticker, OUTPUT_DIR))
    chart_paths.append(plot_volatility(df_analysis, ticker, OUTPUT_DIR))
    chart_paths.append(plot_volume(df_analysis, ticker, OUTPUT_DIR))
    chart_paths.append(plot_dashboard(df_analysis, ticker, OUTPUT_DIR))
    chart_paths = [p for p in chart_paths if p]

    # ── STEP 5: Reports ───────────────────────────────────────────────────────
    print("\n📝  STEP 5: Report Generation")
    print("-" * 45)
    generate_text_report(ticker, stats, sharpe, max_dd, REPORT_DIR)
    generate_csv_report(df_analysis, ticker, REPORT_DIR)
    generate_json_summary(ticker, stats, sharpe, max_dd, REPORT_DIR)
    generate_pdf_report(ticker, stats, sharpe, max_dd, chart_paths, REPORT_DIR)

    # ── Done ──────────────────────────────────────────────────────────────────
    print(f"""
╔══════════════════════════════════════════════════════════╗
║  ✅  Analysis Complete for  {ticker:<29} ║
║                                                          ║
║  Charts  →  {OUTPUT_DIR:<45} ║
║  Reports →  {REPORT_DIR:<45} ║
╚══════════════════════════════════════════════════════════╝
    """)
    print("  To open the interactive dashboard run:")
    print("  streamlit run dashboard.py\n")


if __name__ == "__main__":
    main()
