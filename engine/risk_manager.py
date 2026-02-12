import logging

from exchange.base import ExchangeBase

logger = logging.getLogger("tradingo.risk")


class RiskManager:
    def __init__(
        self,
        exchange: ExchangeBase,
        stop_loss_pct: float = 3.0,
        max_position_pct: float = 50.0,
    ):
        self._exchange = exchange
        self._stop_loss_pct = stop_loss_pct
        self._max_position_pct = max_position_pct

    def check_stop_loss(self, market: str) -> bool:
        currency = market.split("-")[1]
        position = self._exchange.get_position(currency)
        if not position or position["balance"] <= 0:
            return False

        current_price = self._exchange.get_current_price(market)
        avg_price = position["avg_buy_price"]
        if avg_price <= 0:
            return False

        loss_pct = ((current_price - avg_price) / avg_price) * 100
        if loss_pct < -self._stop_loss_pct:
            logger.warning(
                f"Stop loss triggered: {loss_pct:.2f}% (threshold: -{self._stop_loss_pct}%)"
            )
            return True
        return False

    def can_buy(self, market: str, amount_krw: float) -> bool:
        krw_balance = self._exchange.get_balance("KRW")
        if krw_balance < amount_krw:
            logger.info(f"Insufficient KRW balance: {krw_balance:.0f} < {amount_krw:.0f}")
            return False

        currency = market.split("-")[1]
        position = self._exchange.get_position(currency)
        current_price = self._exchange.get_current_price(market)

        total_assets = krw_balance
        if position and current_price > 0:
            total_assets += position["balance"] * current_price

        if total_assets <= 0:
            return False

        current_position_value = 0.0
        if position and current_price > 0:
            current_position_value = position["balance"] * current_price

        position_pct = (current_position_value / total_assets) * 100
        if position_pct >= self._max_position_pct:
            logger.info(
                f"Max position reached: {position_pct:.1f}% >= {self._max_position_pct}%"
            )
            return False

        return True

    def get_sell_volume(self, market: str) -> float:
        currency = market.split("-")[1]
        position = self._exchange.get_position(currency)
        if not position:
            return 0.0
        return position["balance"]
