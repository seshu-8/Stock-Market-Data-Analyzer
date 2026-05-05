"""
data_fetcher.py
---------------
Handles all stock data fetching:
  - Live data via yfinance
  - Fallback: load from CSV
"""

import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta


def fetch_stock_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a given ticker from Yahoo Finance.

    Parameters:
        ticker (str): Stock symbol e.g. 'AAPL', 'RELIANCE.NS'
        start  (str): Start date  'YYYY-MM-DD'
        end    (str): End date    'YYYY-MM-DD'

    Returns:
        pd.DataFrame: Raw OHLCV dataframe, or empty df on failure
    """
    print(f"[INFO] Fetching data for '{ticker}' from {start} to {end} ...")
    try:
        df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)
        if df.empty:
            print(f"[WARNING] No data returned for '{ticker}'. Check the ticker symbol.")
            return pd.DataFrame()
        # Flatten multi-level columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.index = pd.to_datetime(df.index)
        df.index.name = "Date"
        print(f"[SUCCESS] Fetched {len(df)} rows for '{ticker}'.")
        return df
    except Exception as e:
        print(f"[ERROR] Failed to fetch data: {e}")
        return pd.DataFrame()


def load_from_csv(filepath: str) -> pd.DataFrame:
    """
    Load stock data from a CSV file (fallback when offline).

    The CSV must contain at minimum: Date, Open, High, Low, Close, Volume

    Parameters:
        filepath (str): Path to CSV file

    Returns:
        pd.DataFrame
    """
    if not os.path.exists(filepath):
        print(f"[ERROR] CSV file not found: {filepath}")
        return pd.DataFrame()

    print(f"[INFO] Loading data from CSV: {filepath}")
    try:
        df = pd.read_csv(filepath, parse_dates=["Date"], index_col="Date")
        df.index = pd.to_datetime(df.index)
        print(f"[SUCCESS] Loaded {len(df)} rows from CSV.")
        return df
    except Exception as e:
        print(f"[ERROR] Failed to load CSV: {e}")
        return pd.DataFrame()


def save_to_csv(df: pd.DataFrame, ticker: str, output_dir: str = "data") -> str:
    """
    Save fetched dataframe to CSV for offline use.

    Returns:
        str: Path to saved file
    """
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{ticker.replace('.', '_')}_data.csv"
    filepath = os.path.join(output_dir, filename)
    df.to_csv(filepath)
    print(f"[INFO] Data saved to {filepath}")
    return filepath


def get_company_info(ticker: str) -> dict:
    """
    Fetch basic company metadata from Yahoo Finance.

    Returns:
        dict: Name, sector, industry, market cap, description
    """
    try:
        t = yf.Ticker(ticker)
        info = t.info
        return {
            "Name":        info.get("longName",         "N/A"),
            "Sector":      info.get("sector",           "N/A"),
            "Industry":    info.get("industry",         "N/A"),
            "Market Cap":  info.get("marketCap",        "N/A"),
            "Country":     info.get("country",          "N/A"),
            "Currency":    info.get("currency",         "N/A"),
            "Description": info.get("longBusinessSummary", "N/A"),
        }
    except Exception as e:
        print(f"[WARNING] Could not fetch company info: {e}")
        return {}


def generate_sample_csv(output_dir: str = "data") -> str:
    """
    Generate a sample CSV with synthetic OHLCV data for AAPL-like prices.
    Useful for offline demos and testing.
    """
    import numpy as np
    np.random.seed(42)
    os.makedirs(output_dir, exist_ok=True)

    dates = pd.date_range(start="2023-01-01", end="2024-01-01", freq="B")
    n = len(dates)

    close  = 150 + np.cumsum(np.random.randn(n) * 2)
    open_  = close + np.random.randn(n) * 1.5
    high   = np.maximum(close, open_) + abs(np.random.randn(n))
    low    = np.minimum(close, open_) - abs(np.random.randn(n))
    volume = np.random.randint(50_000_000, 150_000_000, size=n)

    df = pd.DataFrame({
        "Date":   dates,
        "Open":   open_.round(2),
        "High":   high.round(2),
        "Low":    low.round(2),
        "Close":  close.round(2),
        "Volume": volume,
    })
    df.set_index("Date", inplace=True)

    filepath = os.path.join(output_dir, "SAMPLE_AAPL_data.csv")
    df.to_csv(filepath)
    print(f"[INFO] Sample CSV generated at {filepath}")
    return filepath
