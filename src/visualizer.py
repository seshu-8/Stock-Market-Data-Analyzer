"""
visualizer.py
-------------
All chart generation:
  - Closing price with SMA
  - Daily returns distribution
  - Cumulative return
  - Volatility
  - Candlestick (Plotly)
  - Volume bar chart
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # non-interactive backend – safe for Streamlit too
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns

# ── Style ─────────────────────────────────────────────────────────────────────
PALETTE    = "#2563EB"          # primary blue
ACCENT     = "#F97316"          # orange
GREEN      = "#16A34A"
RED        = "#DC2626"
BG_COLOR   = "#0F172A"
TEXT_COLOR = "#F1F5F9"

def _dark_style():
    plt.rcParams.update({
        "figure.facecolor":  BG_COLOR,
        "axes.facecolor":    "#1E293B",
        "axes.edgecolor":    "#334155",
        "axes.labelcolor":   TEXT_COLOR,
        "xtick.color":       TEXT_COLOR,
        "ytick.color":       TEXT_COLOR,
        "text.color":        TEXT_COLOR,
        "grid.color":        "#334155",
        "grid.linestyle":    "--",
        "grid.linewidth":    0.5,
        "legend.facecolor":  "#1E293B",
        "legend.edgecolor":  "#334155",
        "font.size":         11,
    })

def _save(fig, folder: str, filename: str) -> str:
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[INFO] Chart saved → {path}")
    return path


# ── 1. Closing Price + Moving Averages ────────────────────────────────────────

def plot_closing_price(df: pd.DataFrame, ticker: str,
                       output_dir: str = "outputs") -> str:
    _dark_style()
    fig, ax = plt.subplots(figsize=(14, 5))

    ax.plot(df.index, df["Close"], color=PALETTE, linewidth=1.5,
            label="Close Price", zorder=3)

    ma_styles = {
        "SMA_20":  ("#FACC15", 1.4),
        "SMA_50":  (ACCENT,    1.6),
        "SMA_200": ("#A78BFA", 2.0),
    }
    for col, (color, lw) in ma_styles.items():
        if col in df.columns:
            ax.plot(df.index, df[col], color=color, linewidth=lw,
                    label=col, zorder=2)

    ax.set_title(f"{ticker} – Closing Price & Moving Averages",
                 fontsize=15, fontweight="bold", pad=12)
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend(loc="upper left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax.grid(True)

    return _save(fig, output_dir, f"{ticker}_closing_price.png")


# ── 2. Daily Returns Distribution ─────────────────────────────────────────────

def plot_daily_returns(df: pd.DataFrame, ticker: str,
                       output_dir: str = "outputs") -> str:
    if "Daily_Return" not in df.columns:
        print("[WARNING] Daily_Return column missing.")
        return ""

    _dark_style()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Time-series
    ret = df["Daily_Return"].dropna()
    colors = [GREEN if r >= 0 else RED for r in ret]
    axes[0].bar(ret.index, ret, color=colors, width=1.2)
    axes[0].axhline(0, color="white", linewidth=0.7, linestyle="--")
    axes[0].set_title("Daily Returns Over Time", fontweight="bold")
    axes[0].set_xlabel("Date")
    axes[0].set_ylabel("Return (%)")
    axes[0].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()

    # Histogram + KDE
    sns.histplot(ret, bins=60, kde=True, color=PALETTE,
                 ax=axes[1], line_kws={"linewidth": 2})
    axes[1].axvline(ret.mean(), color=ACCENT, linestyle="--",
                    linewidth=1.5, label=f"Mean: {ret.mean():.2f}%")
    axes[1].set_title("Return Distribution", fontweight="bold")
    axes[1].set_xlabel("Daily Return (%)")
    axes[1].legend()

    fig.suptitle(f"{ticker} – Daily Return Analysis",
                 fontsize=14, fontweight="bold", y=1.02)

    return _save(fig, output_dir, f"{ticker}_daily_returns.png")


# ── 3. Cumulative Return ──────────────────────────────────────────────────────

def plot_cumulative_return(df: pd.DataFrame, ticker: str,
                            output_dir: str = "outputs") -> str:
    if "Cumulative_Return" not in df.columns:
        print("[WARNING] Cumulative_Return column missing.")
        return ""

    _dark_style()
    fig, ax = plt.subplots(figsize=(14, 5))

    cum = df["Cumulative_Return"].dropna()
    ax.fill_between(cum.index, cum, 1, where=(cum >= 1),
                    alpha=0.25, color=GREEN, label="Gain")
    ax.fill_between(cum.index, cum, 1, where=(cum < 1),
                    alpha=0.25, color=RED, label="Loss")
    ax.plot(cum.index, cum, color=PALETTE, linewidth=2)
    ax.axhline(1, color="white", linewidth=0.8, linestyle="--")

    final = cum.iloc[-1]
    pct = (final - 1) * 100
    color = GREEN if pct >= 0 else RED
    ax.annotate(f"Total Return: {pct:+.2f}%",
                xy=(cum.index[-1], final),
                xytext=(-120, 15), textcoords="offset points",
                color=color, fontweight="bold", fontsize=12,
                arrowprops=dict(arrowstyle="->", color=color))

    ax.set_title(f"{ticker} – Cumulative Return",
                 fontsize=15, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth of $1 Invested")
    ax.legend()
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax.grid(True)

    return _save(fig, output_dir, f"{ticker}_cumulative_return.png")


# ── 4. Volatility Chart ────────────────────────────────────────────────────────

def plot_volatility(df: pd.DataFrame, ticker: str,
                    output_dir: str = "outputs") -> str:
    vol_col = next((c for c in df.columns if "Volatility" in c), None)
    if vol_col is None:
        print("[WARNING] No Volatility column found.")
        return ""

    _dark_style()
    fig, ax = plt.subplots(figsize=(14, 4))

    ax.plot(df.index, df[vol_col], color="#FB923C", linewidth=1.5)
    ax.fill_between(df.index, df[vol_col], alpha=0.3, color="#FB923C")

    avg_vol = df[vol_col].mean()
    ax.axhline(avg_vol, color="white", linestyle="--", linewidth=1,
               label=f"Avg Volatility: {avg_vol:.2%}")

    ax.set_title(f"{ticker} – Rolling 20-Day Annualised Volatility",
                 fontsize=14, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Annualised Volatility")
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"{x:.0%}"))
    ax.legend()
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax.grid(True)

    return _save(fig, output_dir, f"{ticker}_volatility.png")


# ── 5. Volume Chart ────────────────────────────────────────────────────────────

def plot_volume(df: pd.DataFrame, ticker: str,
                output_dir: str = "outputs") -> str:
    if "Volume" not in df.columns:
        return ""

    _dark_style()
    fig, ax = plt.subplots(figsize=(14, 3))

    colors = []
    for i in range(len(df)):
        if i == 0:
            colors.append(GREEN)
        elif df["Close"].iloc[i] >= df["Close"].iloc[i - 1]:
            colors.append(GREEN)
        else:
            colors.append(RED)

    ax.bar(df.index, df["Volume"] / 1e6, color=colors,
           width=1.2, alpha=0.8)
    ax.set_title(f"{ticker} – Daily Volume (Millions)", fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Volume (M)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax.grid(True, axis="y")

    return _save(fig, output_dir, f"{ticker}_volume.png")


# ── 6. Combined Dashboard ─────────────────────────────────────────────────────

def plot_dashboard(df: pd.DataFrame, ticker: str,
                   output_dir: str = "outputs") -> str:
    """4-panel summary dashboard saved as single PNG."""
    _dark_style()
    fig = plt.figure(figsize=(18, 12))
    fig.suptitle(f"{ticker}  ·  Stock Analysis Dashboard",
                 fontsize=18, fontweight="bold", y=0.98)

    gs = fig.add_gridspec(3, 2, hspace=0.45, wspace=0.3)

    # ── Panel 1: Close + MAs ──────────────────────────────────────────────────
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(df.index, df["Close"], color=PALETTE, lw=1.5, label="Close")
    for col, color in [("SMA_20", "#FACC15"), ("SMA_50", ACCENT),
                       ("SMA_200", "#A78BFA")]:
        if col in df.columns:
            ax1.plot(df.index, df[col], color=color, lw=1.4, label=col)
    ax1.set_title("Closing Price + Moving Averages", fontweight="bold")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax1.grid(True)

    # ── Panel 2: Cumulative Return ────────────────────────────────────────────
    ax2 = fig.add_subplot(gs[1, 0])
    if "Cumulative_Return" in df.columns:
        cum = df["Cumulative_Return"].dropna()
        ax2.fill_between(cum.index, cum, 1,
                         where=(cum >= 1), color=GREEN, alpha=0.25)
        ax2.fill_between(cum.index, cum, 1,
                         where=(cum < 1),  color=RED,   alpha=0.25)
        ax2.plot(cum.index, cum, color=PALETTE, lw=1.5)
        ax2.axhline(1, color="white", lw=0.7, ls="--")
    ax2.set_title("Cumulative Return", fontweight="bold")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax2.grid(True)

    # ── Panel 3: Daily Return Distribution ───────────────────────────────────
    ax3 = fig.add_subplot(gs[1, 1])
    if "Daily_Return" in df.columns:
        ret = df["Daily_Return"].dropna()
        sns.histplot(ret, bins=50, kde=True, color=PALETTE,
                     ax=ax3, line_kws={"lw": 2})
        ax3.axvline(ret.mean(), color=ACCENT, ls="--", lw=1.5,
                    label=f"μ={ret.mean():.2f}%")
        ax3.legend(fontsize=9)
    ax3.set_title("Return Distribution", fontweight="bold")
    ax3.set_xlabel("Daily Return (%)")

    # ── Panel 4: Volatility ───────────────────────────────────────────────────
    ax4 = fig.add_subplot(gs[2, 0])
    vol_col = next((c for c in df.columns if "Volatility" in c), None)
    if vol_col:
        ax4.plot(df.index, df[vol_col], color="#FB923C", lw=1.5)
        ax4.fill_between(df.index, df[vol_col], alpha=0.3, color="#FB923C")
        ax4.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, _: f"{x:.0%}"))
    ax4.set_title("Rolling 20-Day Volatility", fontweight="bold")
    ax4.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax4.grid(True)

    # ── Panel 5: Volume ───────────────────────────────────────────────────────
    ax5 = fig.add_subplot(gs[2, 1])
    if "Volume" in df.columns:
        colors = []
        for i in range(len(df)):
            if i == 0:
                colors.append(GREEN)
            elif df["Close"].iloc[i] >= df["Close"].iloc[i - 1]:
                colors.append(GREEN)
            else:
                colors.append(RED)
        ax5.bar(df.index, df["Volume"] / 1e6, color=colors,
                width=1.2, alpha=0.8)
    ax5.set_title("Volume (Millions)", fontweight="bold")
    ax5.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    ax5.grid(True, axis="y")

    return _save(fig, output_dir, f"{ticker}_dashboard.png")
