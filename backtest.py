"""Vectorized backtest + performance metrics for a position series."""
import numpy as np
import pandas as pd

TRADING_DAYS = 252


def run_backtest(close: pd.Series, positions: pd.Series, commission_rate: float = 0.0005) -> pd.DataFrame:
    """Apply positions to returns, charge commission on turnover, build equity curves.

    Position is lagged one day (enter at next open) to avoid look-ahead bias.
    """
    asset_ret = close.pct_change().fillna(0.0)
    pos_prev = positions.shift(1).fillna(0.0)
    gross = pos_prev * asset_ret
    turnover = positions.diff().abs().fillna(0.0)
    cost = turnover * commission_rate
    net = gross - cost
    return pd.DataFrame(
        {
            "close": close,
            "position": positions,
            "asset_ret": asset_ret,
            "strat_ret": net,
            "equity": (1 + net).cumprod(),
            "buyhold": (1 + asset_ret).cumprod(),
        }
    )


def sharpe(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    r = returns.dropna()
    if len(r) == 0 or r.std() == 0:
        return 0.0
    return float(np.sqrt(periods) * r.mean() / r.std())


def max_drawdown(equity: pd.Series) -> float:
    if len(equity) == 0:
        return 0.0
    dd = equity / equity.cummax() - 1
    return float(dd.min())


def trade_stats(df: pd.DataFrame):
    """Count closed trades and win rate from in-market streaks."""
    pos = df["position"].values
    rets = df["strat_ret"].values
    trades, in_trade, cur = [], False, 0.0
    for i in range(len(pos)):
        if pos[i] != 0 and not in_trade:
            in_trade, cur = True, 0.0
        if in_trade:
            cur += rets[i]
        if pos[i] == 0 and in_trade:
            trades.append(cur)
            in_trade = False
    if in_trade:
        trades.append(cur)
    n = len(trades)
    wins = sum(1 for t in trades if t > 0)
    return n, (wins / n if n else 0.0)


def summary(df: pd.DataFrame) -> dict:
    if len(df) == 0:
        return {k: 0.0 for k in ("total_return", "buyhold_return", "sharpe", "max_drawdown", "n_trades", "win_rate")}
    n_trades, win_rate = trade_stats(df)
    return {
        "total_return": float(df["equity"].iloc[-1] - 1),
        "buyhold_return": float(df["buyhold"].iloc[-1] - 1),
        "sharpe": sharpe(df["strat_ret"]),
        "max_drawdown": max_drawdown(df["equity"]),
        "n_trades": n_trades,
        "win_rate": win_rate,
    }
