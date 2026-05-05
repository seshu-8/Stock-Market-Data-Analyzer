"""
data_cleaner.py
---------------
Cleans and validates raw stock price dataframes.
"""

import pandas as pd
import numpy as np


REQUIRED_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def clean_stock_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Full cleaning pipeline:
      1. Validate required columns
      2. Drop fully null rows
      3. Forward-fill minor gaps (weekends / holidays)
      4. Remove duplicates
      5. Ensure numeric dtypes
      6. Sort by date ascending

    Parameters:
        df (pd.DataFrame): Raw OHLCV dataframe

    Returns:
        pd.DataFrame: Cleaned dataframe
    """
    if df is None or df.empty:
        print("[ERROR] Empty dataframe passed to cleaner.")
        return pd.DataFrame()

    df = df.copy()

    # ── 1. Check required columns ────────────────────────────────────────────
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        print(f"[ERROR] Missing columns: {missing}")
        return pd.DataFrame()

    # ── 2. Drop all-null rows ────────────────────────────────────────────────
    before = len(df)
    df.dropna(how="all", inplace=True)
    dropped = before - len(df)
    if dropped:
        print(f"[INFO] Dropped {dropped} fully-null rows.")

    # ── 3. Forward-fill small gaps ───────────────────────────────────────────
    null_before = df[REQUIRED_COLUMNS].isnull().sum().sum()
    df[REQUIRED_COLUMNS] = df[REQUIRED_COLUMNS].ffill()
    null_after = df[REQUIRED_COLUMNS].isnull().sum().sum()
    if null_before:
        print(f"[INFO] Forward-filled {null_before - null_after} missing values.")

    # ── 4. Remove duplicate dates ────────────────────────────────────────────
    dups = df.index.duplicated().sum()
    if dups:
        df = df[~df.index.duplicated(keep="last")]
        print(f"[INFO] Removed {dups} duplicate date entries.")

    # ── 5. Ensure numeric dtypes ─────────────────────────────────────────────
    for col in REQUIRED_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # ── 6. Sort ascending ────────────────────────────────────────────────────
    df.sort_index(inplace=True)

    print(f"[SUCCESS] Cleaning complete. {len(df)} rows ready for analysis.")
    return df


def get_data_summary(df: pd.DataFrame) -> dict:
    """
    Return a quick health-check summary of the cleaned dataset.
    """
    return {
        "Total Rows":     len(df),
        "Start Date":     str(df.index.min().date()),
        "End Date":       str(df.index.max().date()),
        "Trading Days":   len(df),
        "Null Values":    int(df.isnull().sum().sum()),
        "Columns":        list(df.columns),
    }


def validate_price_logic(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove rows where High < Low or Close is negative (data errors).
    """
    bad_hl  = df["High"] < df["Low"]
    bad_neg = df["Close"] < 0
    bad_total = (bad_hl | bad_neg).sum()

    if bad_total:
        df = df[~(bad_hl | bad_neg)]
        print(f"[INFO] Removed {bad_total} rows with invalid price logic.")

    return df
