# 🎤 Interview Preparation Guide
## Stock Market Data Analyzer – Python Project

---

### Q1. Explain your project.

**HR Answer:**
"I built a Stock Market Data Analyzer — a Python application that automatically fetches stock price data from Yahoo Finance, cleans it, performs financial analysis, generates professional charts, and produces summary reports. It includes an interactive web dashboard built with Streamlit. The goal was to demonstrate my Python skills in a real-world finance context, which is highly relevant for Python Developer, Data Analyst, and FinTech roles."

**Technical Answer:**
"The project follows a modular architecture with five core modules: `data_fetcher.py` handles API calls to Yahoo Finance via `yfinance`, `data_cleaner.py` performs validation and null-handling on the OHLCV dataframe, `analyzer.py` calculates daily/cumulative returns, SMA/EMA moving averages, rolling volatility, Sharpe ratio, and max drawdown. `visualizer.py` generates publication-quality charts using `matplotlib` and `seaborn`, and `report_generator.py` outputs TXT, CSV, JSON, and PDF reports. The `dashboard.py` file is a Streamlit app using Plotly for interactive candlestick and time-series charts."

---

### Q2. What is a Moving Average and why is it used in stock analysis?

**Answer:**
A Moving Average smooths out price data by calculating the average of a rolling window of past closing prices. It reduces noise and makes trends easier to see.
- **SMA 20** — short-term trend (4 weeks)
- **SMA 50** — medium-term trend (~2 months)
- **SMA 200** — long-term trend (~1 year)

When price crosses above SMA 200, traders call it a "Golden Cross" — a bullish signal. When it crosses below, it's called a "Death Cross" — bearish.

In Python: `df["SMA_50"] = df["Close"].rolling(window=50).mean()`

---

### Q3. What is the Sharpe Ratio?

**Answer:**
The Sharpe Ratio measures **risk-adjusted return** — how much extra return you get per unit of risk taken.

Formula:  
`Sharpe = (Mean Daily Return - Risk Free Rate) / Std Dev of Returns × √252`

- Sharpe > 1 → Good
- Sharpe > 2 → Very good
- Sharpe < 0 → You would have been better off in a savings account

It's widely used by portfolio managers and quant analysts to compare investments.

---

### Q4. What is Volatility in finance?

**Answer:**
Volatility measures how much a stock's price fluctuates. High volatility means high risk — the price can swing dramatically up or down.

I calculated **rolling 20-day annualised volatility**:
`Volatility = Rolling_Std(Daily_Returns, 20) × √252`

Multiplying by √252 annualises it, because there are approximately 252 trading days in a year.

High-growth tech stocks typically have volatility of 30–60%. Blue-chip stocks like Apple are around 20–30%.

---

### Q5. How did you fetch stock data without a paid terminal?

**Answer:**
I used `yfinance`, an open-source Python library that wraps Yahoo Finance's public API. It provides free access to historical OHLCV (Open, High, Low, Close, Volume) data for most publicly listed stocks globally.

```python
import yfinance as yf
df = yf.download("AAPL", start="2022-01-01", end="2024-01-01", auto_adjust=True)
```

For offline fallback, the project also loads data from local CSV files — making it resilient in environments without internet access.

---

### Q6. How did you handle missing data?

**Answer:**
I built a dedicated `data_cleaner.py` module. The cleaning pipeline:
1. Validates required columns (Open, High, Low, Close, Volume)
2. Drops fully null rows with `dropna(how='all')`
3. Forward-fills minor gaps using `ffill()` — appropriate for financial time series where weekend/holiday data is simply missing
4. Removes duplicated date indices
5. Enforces numeric dtypes using `pd.to_numeric(errors='coerce')`
6. Validates price logic (removes rows where High < Low or Close < 0)

---

### Q7. What is Maximum Drawdown?

**Answer:**
Maximum Drawdown (MDD) measures the **largest peak-to-trough decline** in the portfolio's value. It answers: "What was the worst loss an investor could have experienced?"

```python
rolling_max = cumulative_return.cummax()
drawdown    = (cumulative_return - rolling_max) / rolling_max * 100
max_dd      = drawdown.min()
```

If MDD = -35%, that means at some point the stock fell 35% from its previous peak. Risk managers use MDD to assess worst-case loss scenarios.

---

### Q8. How did you build the interactive dashboard?

**Answer:**
I used **Streamlit** as the web framework and **Plotly** for interactive charts. Streamlit lets you build data apps purely in Python — no HTML/CSS/JS required (though I did add custom CSS for styling).

The dashboard features:
- Sidebar controls for ticker, date range, and MA settings
- 6 analysis tabs: Price Chart, Candlestick, Returns, Volatility, Volume, Data & Reports
- Real-time KPI metrics (Sharpe, Drawdown, Total Return)
- CSV and JSON download buttons
- Fully responsive dark-mode design

---

### Q9. What is the difference between SMA and EMA?

**Answer:**
- **SMA (Simple Moving Average):** Gives equal weight to all periods in the window. Slower to react. `df["Close"].rolling(20).mean()`
- **EMA (Exponential Moving Average):** Gives more weight to recent prices. Faster to react to new information. `df["Close"].ewm(span=20, adjust=False).mean()`

EMA is preferred by traders for short-term signals because it reacts faster to recent price moves. SMA is better for long-term trend analysis.

MACD (Moving Average Convergence Divergence) = EMA_12 - EMA_26, which I also implemented.

---

### Q10. What would you improve or add next?

**Answer:**
1. **Fundamental data** — P/E ratio, earnings per share via `yfinance` `.info` endpoint
2. **Multi-stock comparison** — compare portfolio of 5 stocks on the same chart
3. **Correlation heatmap** — show which stocks move together
4. **Machine learning** — LSTM or Prophet model for price trend forecasting
5. **Alerts system** — email/SMS when price crosses a moving average
6. **Live streaming prices** — WebSocket feed for real-time updates
7. **Deployment** — deploy Streamlit dashboard on Streamlit Cloud or AWS EC2

---

## 📅 Day-Wise Proof Plan (GitHub Commits)

| Day | Task | Commit Message |
|---|---|---|
| Day 1 | Setup project, venv, install libraries | `feat: project setup and dependencies` |
| Day 2 | Build data_fetcher.py, test yfinance | `feat: add stock data fetching module` |
| Day 3 | Build data_cleaner.py, EDA in notebook | `feat: data cleaning and EDA` |
| Day 4 | Build analyzer.py with all metrics | `feat: returns, MA, volatility analysis` |
| Day 5 | Build visualizer.py and all charts | `feat: add chart generation module` |
| Day 6 | Build dashboard.py, report gen, README | `feat: streamlit dashboard and reports` |

---

*⚠️ This document is for educational and interview preparation purposes only.*
