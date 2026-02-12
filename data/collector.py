import logging

import pandas as pd

from data.database import get_connection
from exchange.base import ExchangeBase

logger = logging.getLogger("tradingo.collector")


class OHLCVCollector:
    def __init__(self, exchange: ExchangeBase):
        self._exchange = exchange

    def fetch_and_cache(
        self, market: str, interval: str = "minute60", count: int = 200
    ) -> pd.DataFrame:
        df = self._exchange.get_ohlcv(market, interval=interval, count=count)
        if df.empty:
            return df

        self._save_to_db(market, df)
        return df

    def _save_to_db(self, market: str, df: pd.DataFrame) -> None:
        try:
            conn = get_connection()
            for _, row in df.iterrows():
                conn.execute(
                    "INSERT OR REPLACE INTO ohlcv_cache "
                    "(market, datetime, open, high, low, close, volume) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        market,
                        str(row["datetime"]),
                        row["open"],
                        row["high"],
                        row["low"],
                        row["close"],
                        row["volume"],
                    ),
                )
            conn.commit()
            conn.close()
            logger.debug(f"Cached {len(df)} OHLCV rows for {market}")
        except Exception as e:
            logger.error(f"Failed to cache OHLCV: {e}")

    def load_from_db(
        self, market: str, limit: int = 200
    ) -> pd.DataFrame:
        conn = get_connection()
        rows = conn.execute(
            "SELECT datetime, open, high, low, close, volume "
            "FROM ohlcv_cache WHERE market = ? "
            "ORDER BY datetime DESC LIMIT ?",
            (market, limit),
        ).fetchall()
        conn.close()

        if not rows:
            return pd.DataFrame()

        df = pd.DataFrame([dict(r) for r in rows])
        df["datetime"] = pd.to_datetime(df["datetime"])
        df = df.sort_values("datetime").reset_index(drop=True)
        return df
