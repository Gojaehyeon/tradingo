import logging
from datetime import datetime, timezone
from typing import List, Optional

from data.database import get_connection
from exchange.base import ExchangeBase

logger = logging.getLogger("tradingo.order_manager")


class OrderManager:
    def __init__(self, exchange: ExchangeBase):
        self._exchange = exchange

    def execute_buy(
        self, market: str, amount_krw: float, strategy: str = "", reason: str = ""
    ) -> Optional[dict]:
        price = self._exchange.get_current_price(market)
        if price <= 0:
            logger.error(f"Invalid price for {market}")
            return None

        result = self._exchange.buy_market(market, amount_krw)
        if result:
            volume = amount_krw / price
            self._record_trade(market, "buy", price, volume, amount_krw, strategy, reason)
        return result

    def execute_sell(
        self, market: str, volume: float, strategy: str = "", reason: str = ""
    ) -> Optional[dict]:
        price = self._exchange.get_current_price(market)
        if price <= 0:
            logger.error(f"Invalid price for {market}")
            return None

        result = self._exchange.sell_market(market, volume)
        if result:
            amount_krw = price * volume
            self._record_trade(market, "sell", price, volume, amount_krw, strategy, reason)
        return result

    def _record_trade(
        self,
        market: str,
        side: str,
        price: float,
        volume: float,
        amount_krw: float,
        strategy: str,
        reason: str,
    ) -> None:
        try:
            conn = get_connection()
            conn.execute(
                "INSERT INTO trades (timestamp, market, side, price, volume, amount_krw, strategy, reason) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    datetime.now(timezone.utc).isoformat(),
                    market,
                    side,
                    price,
                    volume,
                    amount_krw,
                    strategy,
                    reason,
                ),
            )
            conn.commit()
            conn.close()
            logger.info(f"Recorded {side} trade: {market} {volume}@{price}")
        except Exception as e:
            logger.error(f"Failed to record trade: {e}")

    def get_trade_history(self, limit: int = 20) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM trades ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
