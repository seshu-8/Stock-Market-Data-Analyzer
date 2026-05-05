# 📤 GitHub Upload Guide

## Step 1: Create GitHub Repository
1. Go to https://github.com and log in.
2. Click **"New"** (green button).
3. **Repository name:** `Stock-Market-Data-Analyzer`
4. **Description:** `Python project: Fetch, clean, analyse & visualise stock market data using yfinance, pandas, matplotlib, seaborn, plotly & streamlit.`
5. Set to **Public**.
6. ✅ Check **"Add a README file"** → **NO** (we have our own).
7. Click **"Create repository"**.

---

## Step 2: Connect Local Folder

Open terminal in your project folder:

```bash
cd Stock-Market-Data-Analyzer

git init
git add .
git commit -m "feat: initial commit - Stock Market Data Analyzer"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Stock-Market-Data-Analyzer.git
git push -u origin main
```

---

## Step 3: Day-wise Commits

```bash
# Day 1
git add requirements.txt .gitignore
git commit -m "feat: project setup, venv config, and dependencies"

# Day 2
git add src/data_fetcher.py data/
git commit -m "feat: add yfinance data fetcher with CSV fallback"

# Day 3
git add src/data_cleaner.py notebooks/
git commit -m "feat: data cleaning pipeline and EDA notebook"

# Day 4
git add src/analyzer.py
git commit -m "feat: returns, moving averages, volatility, sharpe, drawdown"

# Day 5
git add src/visualizer.py outputs/
git commit -m "feat: matplotlib and seaborn chart generation"

# Day 6
git add dashboard.py src/report_generator.py README.md docs/
git commit -m "feat: streamlit dashboard, PDF/JSON reports, README complete"
```

---

## Step 4: Add GitHub Topics (Tags)

On your GitHub repo page → ⚙️ Settings → About section:
Click **Topics** and add:
```
python  stock-market  data-analysis  pandas  yfinance
matplotlib  streamlit  plotly  fintech  portfolio-project
financial-analysis  data-visualization  beginner-friendly
```

---

## Step 5: Upload Screenshots

After running the project, screenshot and upload:
- `images/01_project_folder.png`
- `images/02_dashboard_home.png`
- `images/03_price_chart.png`
- `images/04_candlestick.png`
- `images/05_returns.png`
- `images/06_volatility.png`
- `images/07_terminal_output.png`

```bash
git add images/
git commit -m "docs: add project screenshots"
git push
```

---

## Best Repository Name
`Stock-Market-Data-Analyzer`

## Best Description
`📈 Python project to fetch, clean, analyse and visualise stock data using yfinance, pandas, matplotlib, seaborn, plotly & streamlit. Includes Sharpe ratio, moving averages, volatility, and PDF reports.`
