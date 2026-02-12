import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import pandas as pd
import pytest

from strategy.base import Signal
from strategy.technical import TechnicalStrategy


@pytest.fixture
def strategy():
    return TechnicalStrategy()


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


class TestTechnicalStrategy:
    def test_hold_on_insufficient_data(self, strategy):
        df = make_ohlcv([50000000.0] * 10)
        signal, reason = strategy.analyze(df)
        assert signal == Signal.HOLD
        assert "Not enough data" in reason

    def test_returns_valid_signal(self, strategy):
        np.random.seed(42)
        base = 50000000.0
        closes = [base]
        for _ in range(99):
            closes.append(closes[-1] * (1 + np.random.randn() * 0.02))
        df = make_ohlcv(closes)
        signal, reason = strategy.analyze(df)
        assert signal in (Signal.BUY, Signal.SELL, Signal.HOLD)
        assert isinstance(reason, str)

    def test_name(self, strategy):
        assert strategy.name == "technical"

    def test_strong_downtrend_no_buy(self, strategy):
        closes = [50000000.0 * (0.98**i) for i in range(100)]
        df = make_ohlcv(closes)
        signal, _ = strategy.analyze(df)
        assert signal != Signal.BUY
