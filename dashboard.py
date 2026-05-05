"""
dashboard.py
------------
Streamlit interactive dashboard for the Stock Market Data Analyzer.

Run:
    streamlit run dashboard.py
"""

import sys
import os
import io
import base64
from datetime import date, timedelta

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from data_fetcher     import fetch_stock_data, load_from_csv, generate_sample_csv, get_company_info
from data_cleaner     import clean_stock_data, validate_price_logic
from analyzer         import (full_analysis, calculate_price_statistics,
                               calculate_sharpe_ratio, calculate_max_drawdown)
from report_generator import generate_csv_report, generate_json_summary


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Stock Market Data Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
#  CUSTOM CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', sans-serif;
    background-color: #0F172A;
    color: #F1F5F9;
}

/* ── Metric cards ── */
div[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 16px 20px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.4);
}
div[data-testid="metric-container"] label {
    color: #94A3B8 !important;
    font-size: 12px !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #F1F5F9 !important;
    font-size: 22px !important;
    font-weight: 700;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] svg {
    display: none;
}

/* ── Header ── */
.main-header {
    background: linear-gradient(135deg, #1E3A5F 0%, #0F172A 100%);
    border-radius: 16px;
    padding: 28px 36px;
    margin-bottom: 24px;
    border: 1px solid #2563EB44;
    box-shadow: 0 8px 32px rgba(37,99,235,0.15);
}
.main-header h1 {
    font-size: 2.2rem;
    font-weight: 800;
    color: #F1F5F9;
    margin: 0 0 8px 0;
    letter-spacing: -0.02em;
}
.main-header p { color: #94A3B8; margin: 0; font-size: 0.95rem; }

/* ── Section titles ── */
.section-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #60A5FA;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 24px 0 12px;
    border-bottom: 2px solid #1E40AF;
    padding-bottom: 6px;
}

/* ── Ticker badge ── */
.ticker-badge {
    display: inline-block;
    background: #2563EB;
    color: white;
    font-weight: 800;
    font-size: 1.4rem;
    padding: 6px 18px;
    border-radius: 8px;
    letter-spacing: 0.08em;
}

/* ── Disclaimer ── */
.disclaimer {
    background: #1C0A0A;
    border: 1px solid #7F1D1D;
    border-radius: 8px;
    padding: 10px 16px;
    color: #FCA5A5;
    font-size: 0.82rem;
    margin-top: 16px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0F172A !important;
    border-right: 1px solid #1E293B;
}
[data-testid="stSidebar"] .block-container { padding-top: 1rem; }

/* ── Tab style ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #1E293B;
    border-radius: 10px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 8px;
    color: #94A3B8;
    font-weight: 600;
    font-size: 0.88rem;
}
.stTabs [aria-selected="true"] {
    background: #2563EB !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  COLOUR PALETTE (Plotly)
# ══════════════════════════════════════════════════════════════════════════════
BLUE    = "#2563EB"
ORANGE  = "#F97316"
GREEN   = "#16A34A"
RED     = "#DC2626"
PURPLE  = "#7C3AED"
YELLOW  = "#FACC15"
BG      = "#0F172A"
PANEL   = "#1E293B"
GRID    = "#334155"

PLOTLY_LAYOUT = dict(
    paper_bgcolor=BG,
    plot_bgcolor=PANEL,
    font=dict(color="#F1F5F9", family="Inter, Segoe UI, sans-serif"),
    xaxis=dict(gridcolor=GRID, showgrid=True, zeroline=False),
    yaxis=dict(gridcolor=GRID, showgrid=True, zeroline=False),
    margin=dict(l=40, r=20, t=50, b=40),
    hovermode="x unified",
    legend=dict(bgcolor="#1E293B", bordercolor=GRID, borderwidth=1),
)


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    data_source = st.radio(
        "Data Source",
        ["🌐 Live (Yahoo Finance)", "📁 Upload CSV", "🧪 Sample Data (Demo)"],
        index=0,
    )

    ticker = "AAPL"
    df_raw = pd.DataFrame()

    if data_source == "🌐 Live (Yahoo Finance)":
        ticker = st.text_input("Ticker Symbol", value="AAPL",
                               help="e.g. AAPL, MSFT, TSLA, RELIANCE.NS").upper()
        col1, col2 = st.columns(2)
        start_date = col1.date_input("Start Date",
                                     value=date.today() - timedelta(days=730))
        end_date   = col2.date_input("End Date", value=date.today())

    elif data_source == "📁 Upload CSV":
        ticker = st.text_input("Ticker / Label", value="STOCK").upper()
        uploaded = st.file_uploader("Upload CSV",
                                    type=["csv"],
                                    help="Must have: Date, Open, High, Low, Close, Volume")

    else:  # Sample
        ticker = "DEMO"
        st.info("🧪 Generating synthetic AAPL-like data for offline demo.")

    st.markdown("---")
    st.markdown("### 📐 Analysis Settings")
    sma_20  = st.checkbox("SMA 20",  value=True)
    sma_50  = st.checkbox("SMA 50",  value=True)
    sma_200 = st.checkbox("SMA 200", value=True)
    show_ema = st.checkbox("EMA 12 / 26", value=False)
    vol_window = st.slider("Volatility Window (days)", 5, 60, 20)

    st.markdown("---")
    run_btn = st.button("🚀  Run Analysis", use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown("""
    <div style='color:#475569;font-size:0.78rem;text-align:center;'>
    Stock Market Data Analyzer<br>
    Python Course Project 🐍<br>
    <span style='color:#EF4444;'>Not financial advice</span>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
  <h1>📈 Stock Market Data Analyzer</h1>
  <p>Interactive financial analysis dashboard · Python Course Portfolio Project</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="disclaimer">
⚠️ <strong>DISCLAIMER:</strong> This project is for <strong>educational purposes only</strong>.
It does <strong>not</strong> constitute investment or financial advice.
Always consult a qualified financial advisor before making any investment decisions.
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

if run_btn:

    # ── Load Data ─────────────────────────────────────────────────────────────
    with st.spinner("📥 Fetching data..."):
        try:
            if data_source == "🌐 Live (Yahoo Finance)":
                df_raw = fetch_stock_data(ticker,
                                          str(start_date), str(end_date))
            elif data_source == "📁 Upload CSV" and uploaded:
                df_raw = pd.read_csv(uploaded, parse_dates=["Date"],
                                     index_col="Date")
            else:
                csv_path = generate_sample_csv("data")
                df_raw   = load_from_csv(csv_path)
        except Exception as e:
            st.error(f"Failed to load data: {e}")
            st.stop()

    if df_raw is None or df_raw.empty:
        st.error("⚠️ No data returned. Please check the ticker symbol or date range.")
        st.stop()

    # ── Clean ─────────────────────────────────────────────────────────────────
    with st.spinner("🧹 Cleaning data..."):
        df = clean_stock_data(df_raw)
        df = validate_price_logic(df)

    # ── Analyse ───────────────────────────────────────────────────────────────
    with st.spinner("🔬 Running analysis..."):
        sma_wins = ([20] if sma_20 else []) + \
                   ([50] if sma_50 else []) + \
                   ([200] if sma_200 else [])
        ema_wins = [12, 26] if show_ema else []

        from analyzer import (calculate_daily_returns,
                               calculate_cumulative_returns,
                               calculate_moving_averages,
                               calculate_volatility)

        df = calculate_daily_returns(df)
        df = calculate_cumulative_returns(df)
        df = calculate_moving_averages(df, sma_windows=sma_wins,
                                           ema_windows=ema_wins)
        df = calculate_volatility(df, window=vol_window)

        stats   = calculate_price_statistics(df)
        sharpe  = calculate_sharpe_ratio(df)
        max_dd  = calculate_max_drawdown(df)
        total_r = float((df["Cumulative_Return"].iloc[-1] - 1) * 100)

    # ══════════════════════════════════════════════════════════════════════════
    #  COMPANY HEADER
    # ══════════════════════════════════════════════════════════════════════════
    if data_source == "🌐 Live (Yahoo Finance)":
        with st.spinner("🏢 Loading company info..."):
            info = get_company_info(ticker)

        col_t, col_i = st.columns([1, 3])
        with col_t:
            st.markdown(f'<span class="ticker-badge">{ticker}</span>',
                        unsafe_allow_html=True)
        with col_i:
            if info:
                st.markdown(f"**{info.get('Name','N/A')}**  ·  "
                            f"_{info.get('Sector','N/A')}_  ·  "
                            f"{info.get('Country','N/A')}")
    else:
        st.markdown(f'<span class="ticker-badge">{ticker}</span>',
                    unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  KPI METRICS
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown('<p class="section-title">Key Performance Indicators</p>',
                unsafe_allow_html=True)

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    latest_close = float(df["Close"].iloc[-1])
    prev_close   = float(df["Close"].iloc[-2]) if len(df) > 1 else latest_close
    daily_chg    = ((latest_close - prev_close) / prev_close) * 100

    k1.metric("Latest Close",    f"${latest_close:,.2f}",
              f"{daily_chg:+.2f}%")
    k2.metric("All-Time High",   f"${stats['All-Time High']:,.2f}")
    k3.metric("All-Time Low",    f"${stats['All-Time Low']:,.2f}")
    k4.metric("Total Return",    f"{total_r:+.2f}%")
    k5.metric("Sharpe Ratio",    f"{sharpe:.3f}")
    k6.metric("Max Drawdown",    f"{max_dd:.2f}%")

    # ══════════════════════════════════════════════════════════════════════════
    #  TABS
    # ══════════════════════════════════════════════════════════════════════════
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📉 Price Chart",
        "🕯️ Candlestick",
        "📊 Returns",
        "⚡ Volatility",
        "📦 Volume",
        "📋 Data & Reports",
    ])


    # ────────────────────────────────────────────────────────────────────────
    # TAB 1 – Price + Moving Averages
    # ────────────────────────────────────────────────────────────────────────
    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df.index, y=df["Close"],
            name="Close", line=dict(color=BLUE, width=2),
            fill="tozeroy", fillcolor="rgba(37,99,235,0.07)"
        ))
        ma_colors = {"SMA_20": YELLOW, "SMA_50": ORANGE,
                     "SMA_200": PURPLE, "EMA_12": "#34D399",
                     "EMA_26": "#F472B6"}
        for col, color in ma_colors.items():
            if col in df.columns:
                fig.add_trace(go.Scatter(
                    x=df.index, y=df[col],
                    name=col, line=dict(color=color, width=1.5, dash="dot")
                ))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title=f"{ticker} – Closing Price & Moving Averages",
                          yaxis_title="Price (USD)", height=520)
        st.plotly_chart(fig, use_container_width=True)

        if "Cumulative_Return" in df.columns:
            cum = df["Cumulative_Return"].dropna()
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=cum.index, y=cum,
                name="Cumulative Return",
                line=dict(color=GREEN if total_r >= 0 else RED, width=2.5),
                fill="tozeroy",
                fillcolor="rgba(22,163,74,0.1)" if total_r >= 0 else "rgba(220,38,38,0.1)"
            ))
            fig2.add_hline(y=1, line_dash="dash", line_color="#94A3B8",
                           annotation_text="Break-even")
            fig2.update_layout(**PLOTLY_LAYOUT,
                               title=f"{ticker} – Cumulative Return",
                               yaxis_title="Growth of $1", height=320)
            st.plotly_chart(fig2, use_container_width=True)


    # ────────────────────────────────────────────────────────────────────────
    # TAB 2 – Candlestick
    # ────────────────────────────────────────────────────────────────────────
    with tab2:
        st.markdown("#### 🕯️ Candlestick Chart  (OHLC)")
        # Resample to reduce number of candles for readability
        resample_opt = st.selectbox("Aggregation", ["Daily", "Weekly", "Monthly"],
                                    index=0)
        freq_map = {"Daily": "D", "Weekly": "W", "Monthly": "ME"}
        freq = freq_map[resample_opt]

        if freq != "D":
            df_candle = df[["Open","High","Low","Close","Volume"]].resample(freq).agg({
                "Open": "first", "High": "max",
                "Low": "min", "Close": "last", "Volume": "sum"
            }).dropna()
        else:
            df_candle = df

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            row_heights=[0.75, 0.25], vertical_spacing=0.04)

        fig.add_trace(go.Candlestick(
            x=df_candle.index,
            open=df_candle["Open"], high=df_candle["High"],
            low=df_candle["Low"],   close=df_candle["Close"],
            name="OHLC",
            increasing_line_color=GREEN,
            decreasing_line_color=RED,
        ), row=1, col=1)

        colors_v = [GREEN if df_candle["Close"].iloc[i] >= df_candle["Open"].iloc[i]
                    else RED for i in range(len(df_candle))]
        fig.add_trace(go.Bar(
            x=df_candle.index, y=df_candle["Volume"] / 1e6,
            name="Volume (M)", marker_color=colors_v,
            opacity=0.6,
        ), row=2, col=1)

        fig.update_layout(**PLOTLY_LAYOUT,
                          title=f"{ticker} – Candlestick ({resample_opt})",
                          height=640, showlegend=False)
        fig.update_xaxes(rangeslider_visible=False)
        st.plotly_chart(fig, use_container_width=True)


    # ────────────────────────────────────────────────────────────────────────
    # TAB 3 – Returns
    # ────────────────────────────────────────────────────────────────────────
    with tab3:
        if "Daily_Return" in df.columns:
            ret = df["Daily_Return"].dropna()
            col_a, col_b = st.columns(2)

            with col_a:
                # Bar chart coloured by positive/negative
                colors_r = [GREEN if r >= 0 else RED for r in ret]
                fig3a = go.Figure(go.Bar(
                    x=ret.index, y=ret,
                    marker_color=colors_r, name="Daily Return",
                ))
                fig3a.update_layout(**PLOTLY_LAYOUT,
                                    title="Daily Returns Over Time",
                                    yaxis_title="Return (%)", height=380)
                st.plotly_chart(fig3a, use_container_width=True)

            with col_b:
                # Distribution histogram
                fig3b = go.Figure()
                fig3b.add_trace(go.Histogram(
                    x=ret, nbinsx=60, name="Returns",
                    marker_color=BLUE, opacity=0.75
                ))
                fig3b.add_vline(x=ret.mean(), line_dash="dash",
                                line_color=ORANGE,
                                annotation_text=f"Mean: {ret.mean():.2f}%",
                                annotation_position="top right")
                fig3b.update_layout(**PLOTLY_LAYOUT,
                                    title="Return Distribution",
                                    xaxis_title="Daily Return (%)",
                                    yaxis_title="Frequency", height=380)
                st.plotly_chart(fig3b, use_container_width=True)

            # Return stats
            st.markdown("##### 📌 Return Statistics")
            rc1, rc2, rc3, rc4 = st.columns(4)
            rc1.metric("Mean Daily Return", f"{ret.mean():.3f}%")
            rc2.metric("Std Dev",           f"{ret.std():.3f}%")
            rc3.metric("Best Day",          f"{ret.max():.2f}%")
            rc4.metric("Worst Day",         f"{ret.min():.2f}%")
        else:
            st.warning("Daily return data not available.")


    # ────────────────────────────────────────────────────────────────────────
    # TAB 4 – Volatility
    # ────────────────────────────────────────────────────────────────────────
    with tab4:
        vol_col = next((c for c in df.columns if "Volatility" in c), None)
        if vol_col:
            fig4 = go.Figure()
            fig4.add_trace(go.Scatter(
                x=df.index, y=df[vol_col],
                name="Annualised Volatility",
                line=dict(color=ORANGE, width=2),
                fill="tozeroy", fillcolor="rgba(249,115,22,0.12)"
            ))
            avg = df[vol_col].mean()
            fig4.add_hline(y=avg, line_dash="dot", line_color="#94A3B8",
                           annotation_text=f"Avg: {avg:.1%}")
            fig4.update_layout(**PLOTLY_LAYOUT,
                               title=f"{ticker} – Rolling {vol_window}-Day Annualised Volatility",
                               yaxis_title="Volatility", height=420,
                               yaxis_tickformat=".0%")
            st.plotly_chart(fig4, use_container_width=True)

            vc1, vc2, vc3 = st.columns(3)
            vc1.metric("Avg Volatility",  f"{df[vol_col].mean():.1%}")
            vc2.metric("Max Volatility",  f"{df[vol_col].max():.1%}")
            vc3.metric("Min Volatility",  f"{df[vol_col].min():.1%}")
        else:
            st.warning("Volatility data not available.")


    # ────────────────────────────────────────────────────────────────────────
    # TAB 5 – Volume
    # ────────────────────────────────────────────────────────────────────────
    with tab5:
        if "Volume" in df.columns:
            colors_vol = [GREEN if df["Close"].iloc[i] >= df["Close"].iloc[i-1]
                          else RED for i in range(len(df))]
            fig5 = go.Figure(go.Bar(
                x=df.index, y=df["Volume"] / 1e6,
                marker_color=colors_vol, opacity=0.8, name="Volume (M)"
            ))
            avg_vol = df["Volume"].mean() / 1e6
            fig5.add_hline(y=avg_vol, line_dash="dot", line_color="#94A3B8",
                           annotation_text=f"Avg: {avg_vol:.1f}M")
            fig5.update_layout(**PLOTLY_LAYOUT,
                               title=f"{ticker} – Daily Volume",
                               yaxis_title="Volume (Millions)", height=420)
            st.plotly_chart(fig5, use_container_width=True)

            vol1, vol2 = st.columns(2)
            vol1.metric("Avg Volume",  f"{df['Volume'].mean()/1e6:.1f}M")
            vol2.metric("Max Volume",  f"{df['Volume'].max()/1e6:.1f}M")
        else:
            st.warning("Volume data not available.")


    # ────────────────────────────────────────────────────────────────────────
    # TAB 6 – Data & Reports
    # ────────────────────────────────────────────────────────────────────────
    with tab6:
        st.markdown("#### 📋 Price Statistics")
        stat_df = pd.DataFrame(list(stats.items()),
                               columns=["Metric", "Value"])
        st.dataframe(stat_df, use_container_width=True, hide_index=True)

        st.markdown("#### 📄 Raw Data Preview (last 20 rows)")
        display_cols = ["Open", "High", "Low", "Close", "Volume",
                        "Daily_Return", "Cumulative_Return"]
        show_cols = [c for c in display_cols if c in df.columns]
        st.dataframe(df[show_cols].tail(20).round(4),
                     use_container_width=True)

        st.markdown("#### 📥 Download Reports")
        dl1, dl2 = st.columns(2)

        # CSV download
        csv_buf = io.StringIO()
        df.round(4).to_csv(csv_buf)
        dl1.download_button(
            label="⬇ Download CSV Analysis",
            data=csv_buf.getvalue(),
            file_name=f"{ticker}_analysis.csv",
            mime="text/csv",
            use_container_width=True,
        )

        # JSON summary download
        import json
        summary_json = json.dumps({
            "ticker":     ticker,
            "statistics": {k: str(v) for k, v in stats.items()},
            "risk": {"sharpe": sharpe, "max_drawdown": max_dd},
            "disclaimer": "Educational purposes only. Not financial advice."
        }, indent=4)
        dl2.download_button(
            label="⬇ Download JSON Summary",
            data=summary_json,
            file_name=f"{ticker}_summary.json",
            mime="application/json",
            use_container_width=True,
        )

else:
    # ── Welcome screen ─────────────────────────────────────────────────────
    st.markdown("""
    <div style='text-align:center; padding: 60px 20px;'>
      <div style='font-size:5rem; margin-bottom:16px;'>📈</div>
      <h2 style='color:#60A5FA;font-size:1.8rem;'>Welcome to Stock Market Data Analyzer</h2>
      <p style='color:#94A3B8;font-size:1.05rem;max-width:520px;margin:0 auto;'>
        Configure your analysis settings in the sidebar and click
        <strong style='color:#F1F5F9;'>🚀 Run Analysis</strong> to get started.
      </p>
      <br>
      <div style='display:flex;justify-content:center;gap:20px;flex-wrap:wrap;margin-top:12px;'>
        <div style='background:#1E293B;border:1px solid #334155;border-radius:10px;
                    padding:16px 24px;min-width:160px;text-align:center;'>
          <div style='font-size:1.8rem;'>🌐</div>
          <div style='color:#60A5FA;font-weight:600;margin-top:6px;'>Live Data</div>
          <div style='color:#64748B;font-size:0.82rem;'>Yahoo Finance API</div>
        </div>
        <div style='background:#1E293B;border:1px solid #334155;border-radius:10px;
                    padding:16px 24px;min-width:160px;text-align:center;'>
          <div style='font-size:1.8rem;'>📁</div>
          <div style='color:#60A5FA;font-weight:600;margin-top:6px;'>CSV Upload</div>
          <div style='color:#64748B;font-size:0.82rem;'>Your own data</div>
        </div>
        <div style='background:#1E293B;border:1px solid #334155;border-radius:10px;
                    padding:16px 24px;min-width:160px;text-align:center;'>
          <div style='font-size:1.8rem;'>🧪</div>
          <div style='color:#60A5FA;font-weight:600;margin-top:6px;'>Sample Demo</div>
          <div style='color:#64748B;font-size:0.82rem;'>Offline testing</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
