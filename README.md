# 📈 Stock Market Data Analyzer

> **A complete Python project for fetching, cleaning, analysing, and visualising stock market data — built as a GitHub portfolio proof-of-work.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io)
[![yfinance](https://img.shields.io/badge/Data-Yahoo%20Finance-purple)](https://pypi.org/project/yfinance/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 🚀 Live Demo

```bash
streamlit run dashboard.py
```

---

## 📌 Problem Statement

Investors, analysts, and finance teams need to understand:
- How a stock has **moved over time**
- Whether the stock is **trending up or down**
- How **risky** the stock is compared to its return
- Whether the **current price** is above or below key moving averages

This project automates that entire workflow using free public data.

---

## 🏭 Industry Relevance

| Role | How This Project Helps |
|---|---|
| **Python Developer** | Modular code, OOP-ready, production structure |
| **Data Analyst** | EDA, statistical summaries, chart generation |
| **Financial Analyst** | Sharpe ratio, drawdown, volatility, trend analysis |
| **Business Analyst** | Insights reports, KPI dashboards |
| **FinTech Developer** | API integration, automated reporting |

---

## ✨ Features

- 📥 **Live data** via Yahoo Finance (`yfinance`)
- 📁 **CSV fallback** for offline use
- 🧹 **Data cleaning** — null handling, deduplication, type enforcement
- 📊 **Moving averages** — SMA 20/50/200 and EMA 12/26
- 💹 **Returns analysis** — daily, cumulative, distribution
- ⚡ **Volatility analysis** — rolling annualised std dev
- 📐 **Risk metrics** — Sharpe Ratio, Max Drawdown
- 🎨 **5 publication-quality charts** per stock
- 🌐 **Interactive Streamlit dashboard** with Plotly charts
- 📄 **Auto-generated reports** — TXT, CSV, JSON, PDF

---

## 🛠 Tech Stack

| Tool | Purpose |
|---|---|
| `Python 3.9+` | Core language |
| `yfinance` | Stock data fetching |
| `pandas` | Data manipulation |
| `numpy` | Numerical analysis |
| `matplotlib + seaborn` | Static charts |
| `plotly` | Interactive charts |
| `streamlit` | Web dashboard |
| `fpdf2` | PDF report generation |

---

## 📁 Folder Structure

```
Stock-Market-Data-Analyzer/
│
├── data/                   # Raw & cached CSV data
├── notebooks/              # Jupyter notebooks for exploration
├── src/
│   ├── __init__.py
│   ├── data_fetcher.py     # Yahoo Finance + CSV loader
│   ├── data_cleaner.py     # Data validation & cleaning
│   ├── analyzer.py         # Returns, MAs, volatility, risk
│   ├── visualizer.py       # Matplotlib/Seaborn charts
│   └── report_generator.py # TXT, CSV, JSON, PDF reports
├── outputs/                # Generated charts (PNG)
├── reports/                # Analysis reports
├── images/                 # Screenshots for README
├── docs/                   # Documentation
│
├── main.py                 # CLI entry point
├── dashboard.py            # Streamlit dashboard
├── generate_sample_data.py # Offline demo data generator
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/Stock-Market-Data-Analyzer.git
cd Stock-Market-Data-Analyzer
```

### 2. Create virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run

### Option A — CLI Analysis (live data)
```bash
python main.py --ticker AAPL --start 2022-01-01 --end 2024-01-01
```

### Option B — Offline Demo (no internet needed)
```bash
python main.py --sample
```

### Option C — Your own CSV
```bash
python main.py --csv data/my_stock.csv --ticker MYSTOCK
```

### Option D — Interactive Dashboard
```bash
streamlit run dashboard.py
```

---

## 📊 Sample Output

### Closing Price + Moving Averages
> Line chart with SMA 20, 50, 200 overlaid on daily close price.

### Cumulative Return
> Shows growth of $1 invested on the first day — green for gains, red for losses.

### Daily Return Distribution
> Histogram + KDE showing the shape of daily price movements.

### Rolling Volatility
> Annualised 20-day rolling volatility — shows when the stock was most/least risky.

### Volume Chart
> Daily volume bars coloured green (up day) or red (down day).

---

## 📐 Analysis Workflow

```
Stock Ticker Input
      │
      ▼
Data Fetching (yfinance / CSV)
      │
      ▼
Data Cleaning (nulls, duplicates, dtypes)
      │
      ▼
Financial Analysis
  ├── Daily Returns
  ├── Cumulative Returns
  ├── SMA / EMA
  ├── Volatility
  ├── Sharpe Ratio
  └── Max Drawdown
      │
      ▼
Visualisation (Matplotlib + Plotly)
      │
      ▼
Report Generation (TXT / CSV / JSON / PDF)
```

---

## 🎓 Learning Outcomes

After completing this project you will know how to:

1. Fetch financial data from a public API
2. Clean and validate time-series data with `pandas`
3. Calculate financial metrics (returns, volatility, Sharpe, drawdown)
4. Build professional data visualisations with `matplotlib` and `plotly`
5. Build an interactive web dashboard with `streamlit`
6. Structure a Python project for GitHub
7. Auto-generate reports in multiple formats

---

## ⚠️ Disclaimer

> **This project is for EDUCATIONAL PURPOSES ONLY.**
> It does NOT constitute investment advice, financial advice, or any recommendation to buy or sell any security.
> Past performance does not guarantee future results.
> Always consult a qualified financial advisor before making investment decisions.

---

## 👤 Author

**Your Name**  
Python Course Project | [GitHub](https://github.com/seshu-8) | [LinkedIn](https://www.linkedin.com/in/seshu-babu-konijeti-74968b2b9?utm_source=share_via&utm_content=profile&utm_medium=member_android)

---

## 📄 License

MIT License — free to use, modify, and share for educational purposes.
