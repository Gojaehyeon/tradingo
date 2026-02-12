import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import click

from config.settings import Settings
from data.database import init_db
from utils.logger import setup_logger


@click.group()
def cli():
    """Tradingo - Bitcoin Trading Bot"""
    pass


@cli.command()
@click.option(
    "--strategy",
    type=click.Choice(["technical", "kimchi"]),
    default="technical",
    help="Trading strategy",
)
def run(strategy: str):
    """Start the trading bot."""
    settings = Settings.from_env()
    setup_logger(level=settings.log_level)

    if not settings.upbit_access_key or not settings.upbit_secret_key:
        click.echo("Error: UPBIT_ACCESS_KEY and UPBIT_SECRET_KEY must be set in .env")
        sys.exit(1)

    from engine.trader import run_trading_loop

    click.echo(f"Starting trading bot with '{strategy}' strategy...")
    click.echo(f"Market: {settings.trade_market}, Amount: {settings.trade_amount_krw} KRW")
    click.echo("Press Ctrl+C to stop.\n")
    run_trading_loop(strategy, settings)


@cli.command()
@click.option(
    "--strategy",
    type=click.Choice(["technical", "kimchi"]),
    default="technical",
    help="Strategy to backtest",
)
@click.option("--days", default=30, help="Number of days to backtest")
@click.option("--capital", default=1_000_000.0, help="Initial capital (KRW)")
def backtest(strategy: str, days: int, capital: float):
    """Run backtesting on historical data."""
    settings = Settings.from_env()
    setup_logger(level=settings.log_level)

    from exchange.upbit_client import UpbitClient
    from engine.trader import create_strategy
    from backtest.engine import run_backtest
    from backtest.report import print_report

    click.echo(f"Running backtest: strategy={strategy}, days={days}")

    exchange = UpbitClient("", "")
    count = days * 24  # hourly candles
    df = exchange.get_ohlcv(settings.trade_market, interval="minute60", count=min(count, 200))

    if df.empty:
        click.echo("Error: Could not fetch historical data")
        sys.exit(1)

    strat = create_strategy(strategy, settings)
    result = run_backtest(df, strat, initial_capital=capital, trade_amount=settings.trade_amount_krw)
    print_report(result)


@cli.command()
def status():
    """Show current balance and positions."""
    settings = Settings.from_env()
    setup_logger(level=settings.log_level)

    from exchange.upbit_client import UpbitClient

    exchange = UpbitClient(settings.upbit_access_key, settings.upbit_secret_key)
    market = settings.trade_market
    currency = market.split("-")[1]

    krw = exchange.get_balance("KRW")
    price = exchange.get_current_price(market)
    position = exchange.get_position(currency)

    click.echo(f"\n{'='*40}")
    click.echo(f"  Market: {market}")
    click.echo(f"  Current Price: {price:,.0f} KRW")
    click.echo(f"  KRW Balance: {krw:,.0f}")

    if position and position["balance"] > 0:
        value = position["balance"] * price
        pnl = ((price - position["avg_buy_price"]) / position["avg_buy_price"]) * 100
        click.echo(f"  {currency} Balance: {position['balance']:.8f}")
        click.echo(f"  Avg Buy Price: {position['avg_buy_price']:,.0f}")
        click.echo(f"  Position Value: {value:,.0f} KRW")
        click.echo(f"  P&L: {pnl:+.2f}%")
    else:
        click.echo(f"  {currency} Balance: 0")

    click.echo(f"{'='*40}\n")


@cli.command()
@click.option("--limit", default=20, help="Number of trades to show")
def history(limit: int):
    """Show trade history."""
    setup_logger()
    init_db()

    from engine.order_manager import OrderManager
    from exchange.upbit_client import UpbitClient

    exchange = UpbitClient("", "")
    mgr = OrderManager(exchange)
    trades = mgr.get_trade_history(limit=limit)

    if not trades:
        click.echo("No trade history found.")
        return

    click.echo(f"\n{'='*70}")
    click.echo(f"  {'Time':<22} {'Side':<6} {'Price':>12} {'Volume':>14} {'Strategy':<10}")
    click.echo(f"{'-'*70}")
    for t in trades:
        click.echo(
            f"  {t['timestamp']:<22} {t['side']:<6} "
            f"{t['price']:>12,.0f} {t['volume']:>14.8f} {t.get('strategy', ''):<10}"
        )
    click.echo(f"{'='*70}\n")


if __name__ == "__main__":
    cli()
