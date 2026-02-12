import logging
from typing import Tuple

import pandas as pd

from exchange.binance_client import BinanceClient
from exchange.forex import get_usd_krw_rate
from .base import Signal, StrategyBase

logger = logging.getLogger("tradingo.strategy.kimchi")


class KimchiPremiumStrategy(StrategyBase):
    def __init__(self, threshold: float = 5.0):
        self._threshold = threshold
        self._binance = BinanceClient()

    @property
    def name(self) -> str:
        return "kimchi"

    def calc_premium(self, upbit_price_krw: float) -> Tuple[float, float]:
        binance_price_usd = self._binance.get_current_price("BTC/USDT")
        usd_krw = get_usd_krw_rate()

        if binance_price_usd <= 0 or usd_krw <= 0:
            return 0.0, 0.0

        binance_price_krw = binance_price_usd * usd_krw
        premium = ((upbit_price_krw - binance_price_krw) / binance_price_krw) * 100
        return premium, binance_price_krw

    def analyze(self, df: pd.DataFrame, **kwargs) -> Tuple[Signal, str]:
        if df.empty:
            return Signal.HOLD, "No data"

        upbit_price = float(df["close"].iloc[-1])
        premium, binance_krw = self.calc_premium(upbit_price)

        reason = (
            f"Kimchi premium: {premium:.2f}% "
            f"(Upbit: {upbit_price:,.0f} / Binance(KRW): {binance_krw:,.0f})"
        )
        logger.info(reason)

        if premium > self._threshold:
            return Signal.SELL, f"Premium high ({premium:.2f}%>{self._threshold}%): {reason}"
        elif premium < -self._threshold:
            return Signal.BUY, f"Premium low ({premium:.2f}%<-{self._threshold}%): {reason}"

        return Signal.HOLD, reason
