"""RSI + MACD trading strategy.

Mean-reversion entry (RSI oversold) confirmed by trend (MACD bullish),
adapted from the SIG x UNSW Algothon strategy to a single price series.
"""
import numpy as np
import pandas as pd


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Wilder's RSI."""
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(50.0)


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    """MACD line and signal line from EMAs."""
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    return macd_line, signal_line


def generate_positions(
    close: pd.Series,
    rsi_period: int = 14,
    rsi_oversold: float = 30,
    rsi_overbought: float = 70,
    macd_fast: int = 12,
    macd_slow: int = 26,
    macd_signal: int = 9,
    allow_short: bool = False,
):
    """Return a position series (1 long / 0 flat / -1 short) plus indicators.

    Entry long when RSI is oversold AND MACD is above its signal (trend confirm).
    Exit when RSI is overbought OR MACD turns bearish. Positions are forward-filled
    so a trade is held until an exit condition fires.
    """
    r = rsi(close, rsi_period)
    macd_line, signal_line = macd(close, macd_fast, macd_slow, macd_signal)

    bullish = (r < rsi_oversold) & (macd_line > signal_line)
    bearish = (r > rsi_overbought) | (macd_line < signal_line)

    sig = pd.Series(np.nan, index=close.index)
    sig[bullish] = 1.0
    if allow_short:
        strong_bear = (r > rsi_overbought) & (macd_line < signal_line)
        sig[strong_bear] = -1.0
        sig[(~bullish) & (~strong_bear) & bearish] = 0.0
    else:
        sig[bearish] = 0.0

    positions = sig.ffill().fillna(0.0)
    return positions, r, macd_line, signal_line
