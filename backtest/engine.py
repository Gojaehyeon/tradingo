import logging
from dataclasses import dataclass, field

import pandas as pd

from strategy.base import Signal, StrategyBase

logger = logging.getLogger("tradingo.backtest")


@dataclass
class BacktestResult:
    initial_capital: float = 0.0
    final_capital: float = 0.0
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    total_return_pct: float = 0.0
    max_drawdown_pct: float = 0.0
    trades: list = field(default_factory=list)


def run_backtest(
    df: pd.DataFrame,
    strategy: StrategyBase,
    initial_capital: float = 1_000_000.0,
    trade_amount: float = 100_000.0,
) -> BacktestResult:
    result = BacktestResult(initial_capital=initial_capital)
    cash = initial_capital
    position = 0.0
    avg_price = 0.0
    peak_value = initial_capital

    min_rows = 26
    if len(df) < min_rows:
        result.final_capital = initial_capital
        return result

    for i in range(min_rows, len(df)):
        window = df.iloc[: i + 1].copy()
        signal, reason = strategy.analyze(window)
        price = float(df["close"].iloc[i])
        dt = df["datetime"].iloc[i] if "datetime" in df.columns else i

        if signal == Signal.BUY and cash >= trade_amount:
            volume = trade_amount / price
            position += volume
            cash -= trade_amount
            avg_price = price if avg_price == 0 else (avg_price + price) / 2
            result.trades.append(
                {"datetime": dt, "side": "buy", "price": price, "volume": volume}
            )

        elif signal == Signal.SELL and position > 0:
            sell_value = position * price
            pnl = sell_value - (position * avg_price)
            cash += sell_value
            if pnl > 0:
                result.winning_trades += 1
            else:
                result.losing_trades += 1
            result.trades.append(
                {"datetime": dt, "side": "sell", "price": price, "volume": position}
            )
            position = 0.0
            avg_price = 0.0

        # Track drawdown
        current_value = cash + position * price
        peak_value = max(peak_value, current_value)
        drawdown = ((peak_value - current_value) / peak_value) * 100
        result.max_drawdown_pct = max(result.max_drawdown_pct, drawdown)

    # Final valuation
    last_price = float(df["close"].iloc[-1])
    result.final_capital = cash + position * last_price
    result.total_trades = len(result.trades)
    result.total_return_pct = (
        (result.final_capital - initial_capital) / initial_capital
    ) * 100

    return result
