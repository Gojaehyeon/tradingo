import logging
from typing import Optional

import ccxt
import pandas as pd

from .base import ExchangeBase

logger = logging.getLogger("tradingo.binance")


class BinanceClient(ExchangeBase):
    """Read-only Binance client for kimchi premium comparison."""

    def __init__(self):
        self._exchange = ccxt.binance({"enableRateLimit": True})
        logger.info("Binance client initialized (read-only)")

    def get_balance(self, currency: str = "KRW") -> float:
        raise NotImplementedError("Binance client is read-only")

    def get_current_price(self, market: str) -> float:
        try:
            ticker = self._exchange.fetch_ticker(market)
            return float(ticker["last"])
        except Exception as e:
            logger.error(f"Failed to get Binance price for {market}: {e}")
            return 0.0

    def get_ohlcv(
        self, market: str, interval: str = "1h", count: int = 200
    ) -> pd.DataFrame:
        try:
            ohlcv = self._exchange.fetch_ohlcv(market, timeframe=interval, limit=count)
            df = pd.DataFrame(
                ohlcv, columns=["datetime", "open", "high", "low", "close", "volume"]
            )
            df["datetime"] = pd.to_datetime(df["datetime"], unit="ms")
            return df
        except Exception as e:
            logger.error(f"Failed to get Binance OHLCV for {market}: {e}")
            return pd.DataFrame()

    def buy_market(self, market: str, amount_krw: float) -> Optional[dict]:
        raise NotImplementedError("Binance client is read-only")

    def sell_market(self, market: str, volume: float) -> Optional[dict]:
        raise NotImplementedError("Binance client is read-only")

    def get_position(self, currency: str) -> Optional[dict]:
        raise NotImplementedError("Binance client is read-only")
