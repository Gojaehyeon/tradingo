import logging
import time

from config.settings import Settings
from data.database import init_db
from exchange.upbit_client import UpbitClient
from strategy.base import Signal, StrategyBase
from strategy.technical import TechnicalStrategy
from strategy.kimchi_premium import KimchiPremiumStrategy
from utils.notifications import notify
from .order_manager import OrderManager
from .risk_manager import RiskManager

logger = logging.getLogger("tradingo.trader")


def create_strategy(name: str, settings: Settings) -> StrategyBase:
    if name == "technical":
        return TechnicalStrategy()
    elif name == "kimchi":
        return KimchiPremiumStrategy(threshold=settings.kimchi_premium_threshold)
    else:
        raise ValueError(f"Unknown strategy: {name}")


def run_trading_loop(strategy_name: str, settings: Settings) -> None:
    init_db()

    exchange = UpbitClient(settings.upbit_access_key, settings.upbit_secret_key)
    strategy = create_strategy(strategy_name, settings)
    order_mgr = OrderManager(exchange)
    risk_mgr = RiskManager(
        exchange,
        stop_loss_pct=settings.stop_loss_pct,
        max_position_pct=settings.max_position_pct,
    )

    market = settings.trade_market
    amount = settings.trade_amount_krw
    interval = settings.trade_interval_seconds

    logger.info(f"Starting trading loop: strategy={strategy_name}, market={market}")
    notify(f"Trading bot started: {strategy_name} on {market}")

    try:
        while True:
            try:
                _tick(exchange, strategy, order_mgr, risk_mgr, market, amount)
            except Exception as e:
                logger.error(f"Tick error: {e}", exc_info=True)

            time.sleep(interval)
    except KeyboardInterrupt:
        logger.info("Trading loop stopped by user")
        notify("Trading bot stopped")


def _tick(
    exchange: UpbitClient,
    strategy: StrategyBase,
    order_mgr: OrderManager,
    risk_mgr: RiskManager,
    market: str,
    amount: float,
) -> None:
    # Check stop loss first
    if risk_mgr.check_stop_loss(market):
        volume = risk_mgr.get_sell_volume(market)
        if volume > 0:
            logger.warning(f"Stop loss sell: {volume}")
            order_mgr.execute_sell(market, volume, strategy.name, "stop_loss")
            notify(f"Stop loss triggered for {market}")
        return

    # Get OHLCV and analyze
    df = exchange.get_ohlcv(market, interval="minute60", count=200)
    if df.empty:
        logger.warning("No OHLCV data")
        return

    signal, reason = strategy.analyze(df)
    logger.info(f"Signal: {signal.value} | {reason}")

    if signal == Signal.BUY:
        if risk_mgr.can_buy(market, amount):
            order_mgr.execute_buy(market, amount, strategy.name, reason)
            notify(f"BUY {market}: {reason}")
        else:
            logger.info("Buy blocked by risk manager")
    elif signal == Signal.SELL:
        volume = risk_mgr.get_sell_volume(market)
        if volume > 0:
            order_mgr.execute_sell(market, volume, strategy.name, reason)
            notify(f"SELL {market}: {reason}")
        else:
            logger.info("No position to sell")
