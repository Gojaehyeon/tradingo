import logging
import time
from typing import Optional

import pandas as pd
import pyupbit

from .base import ExchangeBase

logger = logging.getLogger("tradingo.upbit")

MAX_RETRIES = 3
RETRY_DELAY = 1.0


def _retry(func):
    def wrapper(*args, **kwargs):
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.warning(f"{func.__name__} attempt {attempt} failed: {e}")
                if attempt == MAX_RETRIES:
                    raise
                time.sleep(RETRY_DELAY * attempt)

    return wrapper


class UpbitClient(ExchangeBase):
    def __init__(self, access_key: str, secret_key: str):
        self._upbit = None
        if access_key and secret_key:
            self._upbit = pyupbit.Upbit(access_key, secret_key)
            logger.info("Upbit client initialized with API keys")
        else:
            logger.warning("Upbit client initialized without API keys (read-only)")

    @_retry
    def get_balance(self, currency: str = "KRW") -> float:
        if not self._upbit:
            return 0.0
        balance = self._upbit.get_balance(currency)
        return float(balance) if balance else 0.0

    @_retry
    def get_current_price(self, market: str) -> float:
        price = pyupbit.get_current_price(market)
        return float(price) if price else 0.0

    @_retry
    def get_ohlcv(
        self, market: str, interval: str = "minute60", count: int = 200
    ) -> pd.DataFrame:
        df = pyupbit.get_ohlcv(market, interval=interval, count=count)
        if df is None or df.empty:
            return pd.DataFrame()
        df = df.reset_index()
        df.columns = ["datetime", "open", "high", "low", "close", "volume", "value"]
        return df

    @_retry
    def buy_market(self, market: str, amount_krw: float) -> Optional[dict]:
        if not self._upbit:
            logger.error("Cannot buy: no API keys")
            return None
        result = self._upbit.buy_market_order(market, amount_krw)
        logger.info(f"Buy order: {market} {amount_krw} KRW -> {result}")
        return result

    @_retry
    def sell_market(self, market: str, volume: float) -> Optional[dict]:
        if not self._upbit:
            logger.error("Cannot sell: no API keys")
            return None
        result = self._upbit.sell_market_order(market, volume)
        logger.info(f"Sell order: {market} {volume} -> {result}")
        return result

    @_retry
    def get_position(self, currency: str) -> Optional[dict]:
        if not self._upbit:
            return None
        balances = self._upbit.get_balances()
        for b in balances:
            if b["currency"] == currency:
                return {
                    "currency": currency,
                    "balance": float(b["balance"]),
                    "avg_buy_price": float(b["avg_buy_price"]),
                }
        return None
