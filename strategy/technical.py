import logging
from typing import Tuple

import pandas as pd

from indicators.technical import calc_rsi, calc_macd, calc_bollinger_bands
from .base import Signal, StrategyBase

logger = logging.getLogger("tradingo.strategy.technical")

RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70


class TechnicalStrategy(StrategyBase):
    @property
    def name(self) -> str:
        return "technical"

    def analyze(self, df: pd.DataFrame, **kwargs) -> Tuple[Signal, str]:
        if len(df) < 26:
            return Signal.HOLD, "Not enough data"

        close = df["close"]
        rsi = calc_rsi(close)
        macd_line, signal_line, histogram = calc_macd(close)
        upper, middle, lower = calc_bollinger_bands(close)

        latest = len(df) - 1
        cur_rsi = rsi.iloc[latest]
        cur_macd = macd_line.iloc[latest]
        cur_signal = signal_line.iloc[latest]
        cur_hist = histogram.iloc[latest]
        prev_hist = histogram.iloc[latest - 1]
        cur_close = close.iloc[latest]
        cur_lower = lower.iloc[latest]
        cur_upper = upper.iloc[latest]

        buy_votes = 0
        sell_votes = 0
        reasons = []

        # RSI
        if cur_rsi < RSI_OVERSOLD:
            buy_votes += 1
            reasons.append(f"RSI={cur_rsi:.1f}<{RSI_OVERSOLD}")
        elif cur_rsi > RSI_OVERBOUGHT:
            sell_votes += 1
            reasons.append(f"RSI={cur_rsi:.1f}>{RSI_OVERBOUGHT}")

        # MACD crossover
        if cur_hist > 0 and prev_hist <= 0:
            buy_votes += 1
            reasons.append("MACD bullish crossover")
        elif cur_hist < 0 and prev_hist >= 0:
            sell_votes += 1
            reasons.append("MACD bearish crossover")

        # Bollinger Bands
        if cur_close <= cur_lower:
            buy_votes += 1
            reasons.append(f"Price({cur_close:.0f})<=BB_lower({cur_lower:.0f})")
        elif cur_close >= cur_upper:
            sell_votes += 1
            reasons.append(f"Price({cur_close:.0f})>=BB_upper({cur_upper:.0f})")

        reason_str = "; ".join(reasons) if reasons else "No signal"

        if buy_votes >= 2:
            logger.info(f"BUY signal: {reason_str}")
            return Signal.BUY, reason_str
        elif sell_votes >= 2:
            logger.info(f"SELL signal: {reason_str}")
            return Signal.SELL, reason_str

        return Signal.HOLD, reason_str
