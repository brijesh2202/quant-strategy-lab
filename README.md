# 📈 Quant Strategy Lab

Interactive web app that backtests an **RSI + MACD** trading strategy on **live market data** for any ticker. Adjust strategy parameters with sliders and instantly see equity curve, Sharpe, max drawdown, win rate, and trade signals — benchmarked against buy-and-hold.

**Live demo:** _<paste your Streamlit Cloud URL here>_

![screenshot](screenshot.png)

## What it does
- Pulls historical OHLC data for any ticker via `yfinance` (AAPL, MSFT, BHP.AX, ...).
- Runs an RSI mean-reversion + MACD trend-confirmation strategy (adapted from the SIG x UNSW Algothon).
- Lags positions one day (no look-ahead) and charges commission on turnover.
- Reports total return vs buy-and-hold, Sharpe, max drawdown, win rate, and number of trades.
- Plots price with buy/sell markers and a strategy-vs-buy-and-hold equity curve.

## Tech
Python · Streamlit · yfinance · Pandas · NumPy · Plotly

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy free (Streamlit Community Cloud)
1. Push this folder to a public GitHub repo.
2. Go to https://share.streamlit.io → **New app** → select the repo, branch, and `app.py`.
3. Deploy. Copy the public URL into the **Live demo** line above and onto your resume.

## Files
- `strategy.py` — RSI, MACD, and signal/position generation.
- `backtest.py` — vectorized backtest, Sharpe, max drawdown, trade stats.
- `app.py` — Streamlit UI, charts, metric cards.

## Resume bullet (fill in real numbers from your run)
> **Quant Strategy Lab (live app)** — Python, Streamlit, yfinance, Plotly: Built and deployed an interactive backtesting web app that runs an RSI+MACD strategy on live market data for any ticker, reporting Sharpe, max drawdown, and win rate vs buy-and-hold with adjustable parameters. *Live: <url>*

---
*Educational backtest only — not investment advice.*
