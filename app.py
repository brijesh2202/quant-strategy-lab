"""Quant Strategy Lab — interactive RSI+MACD backtester on live market data.

Run locally:   streamlit run app.py
Deploy free:   push to GitHub -> share.streamlit.io -> point at app.py
"""
import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from plotly.subplots import make_subplots

from backtest import run_backtest, summary
from strategy import generate_positions

st.set_page_config(page_title="Quant Strategy Lab", page_icon="📈", layout="wide")


@st.cache_data(ttl=3600, show_spinner=False)
def load_data(ticker: str, start: dt.date, end: dt.date) -> pd.DataFrame:
    df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df


st.title("📈 Quant Strategy Lab")
st.caption("Backtest an RSI + MACD strategy on live market data. Adjust parameters and re-run instantly.")

with st.sidebar:
    st.header("Market")
    ticker = st.text_input("Ticker", value="AAPL").strip().upper()
    today = dt.date.today()
    start = st.date_input("Start", value=today - dt.timedelta(days=365 * 3))
    end = st.date_input("End", value=today)

    st.header("RSI")
    rsi_period = st.slider("RSI period", 5, 40, 14)
    rsi_oversold = st.slider("Oversold", 5, 45, 30)
    rsi_overbought = st.slider("Overbought", 55, 95, 70)

    st.header("MACD")
    macd_fast = st.slider("Fast EMA", 5, 20, 12)
    macd_slow = st.slider("Slow EMA", 21, 40, 26)
    macd_signal = st.slider("Signal EMA", 5, 15, 9)

    st.header("Costs")
    commission_bps = st.slider("Commission (bps)", 0, 20, 5)
    allow_short = st.checkbox("Allow shorts", value=False)

if not ticker:
    st.info("Enter a ticker to begin.")
    st.stop()

data = load_data(ticker, start, end)
if data is None or data.empty or "Close" not in data:
    st.error(f"No data for '{ticker}' in that range. Check the symbol (e.g. AAPL, MSFT, BHP.AX).")
    st.stop()

close = data["Close"].dropna()
positions, r, macd_line, signal_line = generate_positions(
    close, rsi_period, rsi_oversold, rsi_overbought,
    macd_fast, macd_slow, macd_signal, allow_short,
)
bt = run_backtest(close, positions, commission_rate=commission_bps / 10000)
m = summary(bt)

# --- metric cards ---
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Strategy return", f"{m['total_return']*100:.1f}%", f"{(m['total_return']-m['buyhold_return'])*100:+.1f}% vs B&H")
c2.metric("Sharpe", f"{m['sharpe']:.2f}")
c3.metric("Max drawdown", f"{m['max_drawdown']*100:.1f}%")
c4.metric("Win rate", f"{m['win_rate']*100:.0f}%")
c5.metric("Trades", f"{m['n_trades']}")

# --- price + signals + equity ---
entries = bt.index[positions.diff() > 0]
exits = bt.index[positions.diff() < 0]

fig = make_subplots(
    rows=2, cols=1, shared_xaxes=True, row_heights=[0.6, 0.4], vertical_spacing=0.06,
    subplot_titles=(f"{ticker} price & signals", "Equity curve vs buy & hold"),
)
fig.add_trace(go.Scatter(x=bt.index, y=bt["close"], name="Close", line=dict(color="#1f77b4")), row=1, col=1)
fig.add_trace(go.Scatter(x=entries, y=close.reindex(entries), name="Buy", mode="markers",
                         marker=dict(color="#2ca02c", symbol="triangle-up", size=10)), row=1, col=1)
fig.add_trace(go.Scatter(x=exits, y=close.reindex(exits), name="Sell", mode="markers",
                         marker=dict(color="#d62728", symbol="triangle-down", size=10)), row=1, col=1)
fig.add_trace(go.Scatter(x=bt.index, y=bt["equity"], name="Strategy", line=dict(color="#2ca02c")), row=2, col=1)
fig.add_trace(go.Scatter(x=bt.index, y=bt["buyhold"], name="Buy & hold", line=dict(color="#888", dash="dash")), row=2, col=1)
fig.update_layout(height=640, margin=dict(t=40, l=10, r=10, b=10), legend=dict(orientation="h"))
st.plotly_chart(fig, use_container_width=True)

with st.expander("How it works"):
    st.markdown(
        "- **Entry:** RSI below the oversold level **and** MACD above its signal line (trend confirmation).\n"
        "- **Exit:** RSI above the overbought level **or** MACD crosses below its signal line.\n"
        "- Positions are lagged one day to avoid look-ahead; commission is charged on turnover.\n"
        "- Built on the same RSI+MACD logic from the SIG x UNSW Algothon strategy."
    )
st.caption("Educational backtest only — not investment advice. Past performance does not predict future results.")
