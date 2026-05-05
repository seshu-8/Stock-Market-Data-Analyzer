"""
analyzer.py
-----------
Core financial calculations:
  - Daily / cumulative returns
  - Moving averages (SMA, EMA)
  - Volatility (rolling std dev, annualised)
  - Sharpe ratio
  - Max drawdown
  - Price statistics
"""

import pandas as pd
import numpy as np


# ── Returns ──────────────────────────────────────────────────────────────────

def calculate_daily_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Add 'Daily_Return' column (percentage change in Close)."""
    df = df.copy()
    df["Daily_Return"] = df["Close"].pct_change() * 100
    return df


def calculate_cumulative_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Add 'Cumulative_Return' column (growth of $1 invested on day 1)."""
    df = df.copy()
    if "Daily_Return" not in df.columns:
        df = calculate_daily_returns(df)
    df["Cumulative_Return"] = (1 + df["Daily_Return"] / 100).cumprod()
    return df


# ── Moving Averages ───────────────────────────────────────────────────────────

def calculate_moving_averages(df: pd.DataFrame,
                               sma_windows: list = None,
                               ema_windows: list = None) -> pd.DataFrame:
    """
    Add SMA and EMA columns.

    Parameters:
        sma_windows (list): e.g. [20, 50, 200]
        ema_windows (list): e.g. [12, 26]
    """
    df = df.copy()
    sma_windows = sma_windows or [20, 50, 200]
    ema_windows = ema_windows or [12, 26]

    for w in sma_windows:
        df[f"SMA_{w}"] = df["Close"].rolling(window=w).mean().round(4)

    for w in ema_windows:
        df[f"EMA_{w}"] = df["Close"].ewm(span=w, adjust=False).mean().round(4)

    # MACD = EMA_12 - EMA_26
    if "EMA_12" in df.columns and "EMA_26" in df.columns:
        df["MACD"] = df["EMA_12"] - df["EMA_26"]
        df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()

    return df


# ── Volatility ────────────────────────────────────────────────────────────────

def calculate_volatility(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """
    Add rolling volatility (annualised std dev of daily returns).
    Formula: rolling_std * sqrt(252)
    """
    df = df.copy()
    if "Daily_Return" not in df.columns:
        df = calculate_daily_returns(df)

    df[f"Volatility_{window}d"] = (
        df["Daily_Return"].rolling(window=window).std() * np.sqrt(252)
    ).round(4)

    return df


# ── Risk / Performance Metrics ────────────────────────────────────────────────

def calculate_sharpe_ratio(df: pd.DataFrame,
                            risk_free_rate: float = 0.05) -> float:
    """
    Annualised Sharpe Ratio = (mean_daily_return - rf) / std_daily_return * sqrt(252).

    Parameters:
        risk_free_rate: Annual risk-free rate (default 5 % = 0.05)
    """
    if "Daily_Return" not in df.columns:
        df = calculate_daily_returns(df)

    daily_rf   = risk_free_rate / 252
    excess_ret = df["Daily_Return"].dropna() / 100 - daily_rf
    if excess_ret.std() == 0:
        return 0.0
    sharpe = (excess_ret.mean() / excess_ret.std()) * np.sqrt(252)
    return round(float(sharpe), 4)


def calculate_max_drawdown(df: pd.DataFrame) -> float:
    """
    Maximum drawdown from peak equity.
    Returns value as a percentage (negative number means loss).
    """
    if "Cumulative_Return" not in df.columns:
        df = calculate_cumulative_returns(df)

    roll_max  = df["Cumulative_Return"].cummax()
    drawdown  = (df["Cumulative_Return"] - roll_max) / roll_max * 100
    return round(float(drawdown.min()), 4)


def calculate_beta(df: pd.DataFrame, market_df: pd.DataFrame) -> float:
    """
    Beta = Cov(stock, market) / Var(market).
    Both dataframes must have 'Daily_Return' columns.
    """
    stock_ret  = df["Daily_Return"].dropna()
    market_ret = market_df["Daily_Return"].dropna()
    aligned    = pd.concat([stock_ret, market_ret], axis=1).dropna()
    if len(aligned) < 5:
        return float("nan")
    cov_matrix = np.cov(aligned.iloc[:, 0], aligned.iloc[:, 1])
    beta = cov_matrix[0, 1] / cov_matrix[1, 1]
    return round(float(beta), 4)


# ── Price Statistics ──────────────────────────────────────────────────────────

def calculate_price_statistics(df: pd.DataFrame) -> dict:
    """Return a dictionary of useful price statistics."""
    close = df["Close"].dropna()
    daily = df["Daily_Return"].dropna() if "Daily_Return" in df.columns else pd.Series()

    return {
        "All-Time High":          round(float(close.max()), 2),
        "All-Time Low":           round(float(close.min()), 2),
        "Mean Close":             round(float(close.mean()), 2),
        "Median Close":           round(float(close.median()), 2),
        "Std Dev (Close)":        round(float(close.std()), 2),
        "Total Trading Days":     len(close),
        "Avg Daily Return (%)":   round(float(daily.mean()), 4) if len(daily) else "N/A",
        "Std Daily Return (%)":   round(float(daily.std()), 4)  if len(daily) else "N/A",
        "Best Day Return (%)":    round(float(daily.max()), 4)  if len(daily) else "N/A",
        "Worst Day Return (%)":   round(float(daily.min()), 4)  if len(daily) else "N/A",
        "Positive Days":          int((daily > 0).sum())        if len(daily) else "N/A",
        "Negative Days":          int((daily < 0).sum())        if len(daily) else "N/A",
    }


def full_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Run the complete analysis pipeline and return enriched dataframe."""
    df = calculate_daily_returns(df)
    df = calculate_cumulative_returns(df)
    df = calculate_moving_averages(df)
    df = calculate_volatility(df)
    return df
