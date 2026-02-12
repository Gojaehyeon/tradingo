import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import pandas as pd
import pytest

from backtest.engine import run_backtest
from strategy.technical import TechnicalStrategy


def make_ohlcv(closes):
    return pd.DataFrame(
        {
            "datetime": pd.date_range("2024-01-01", periods=len(closes), freq="h"),
            "open": closes,
            "high": [c * 1.01 for c in closes],
            "low": [c * 0.99 for c in closes],
            "close": closes,
            "volume": [100.0] * len(closes),
        }
    )


class TestBacktest:
    def test_backtest_runs(self):
        np.random.seed(42)
        base = 50_000_000.0
        closes = [base]
        for _ in range(99):
            closes.append(closes[-1] * (1 + np.random.randn() * 0.02))

        df = make_ohlcv(closes)
        strategy = TechnicalStrategy()
        result = run_backtest(df, strategy, initial_capital=1_000_000, trade_amount=100_000)

        assert result.initial_capital == 1_000_000
        assert result.final_capital > 0
        assert result.total_return_pct != 0 or result.total_trades == 0

    def test_backtest_insufficient_data(self):
        closes = [50_000_000.0] * 10
        df = make_ohlcv(closes)
        strategy = TechnicalStrategy()
        result = run_backtest(df, strategy)
        assert result.final_capital == result.initial_capital

    def test_backtest_flat_market(self):
        closes = [50_000_000.0] * 100
        df = make_ohlcv(closes)
        strategy = TechnicalStrategy()
        result = run_backtest(df, strategy)
        # Flat market should have few/no trades
        assert result.final_capital == result.initial_capital

    def test_max_drawdown_non_negative(self):
        np.random.seed(123)
        closes = [50_000_000.0]
        for _ in range(99):
            closes.append(closes[-1] * (1 + np.random.randn() * 0.03))
        df = make_ohlcv(closes)
        strategy = TechnicalStrategy()
        result = run_backtest(df, strategy)
        assert result.max_drawdown_pct >= 0
