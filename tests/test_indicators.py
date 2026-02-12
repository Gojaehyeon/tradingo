import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import pandas as pd
import pytest

from indicators.technical import calc_rsi, calc_macd, calc_bollinger_bands


@pytest.fixture
def sample_close():
    np.random.seed(42)
    base = 50000000.0
    returns = np.random.randn(100) * 0.02
    prices = [base]
    for r in returns:
        prices.append(prices[-1] * (1 + r))
    return pd.Series(prices)


class TestRSI:
    def test_rsi_range(self, sample_close):
        rsi = calc_rsi(sample_close)
        valid = rsi.dropna()
        assert (valid >= 0).all() and (valid <= 100).all()

    def test_rsi_length(self, sample_close):
        rsi = calc_rsi(sample_close)
        assert len(rsi) == len(sample_close)

    def test_rsi_uptrend(self):
        prices = pd.Series(list(range(100, 200)))
        rsi = calc_rsi(prices)
        assert rsi.iloc[-1] > 50

    def test_rsi_downtrend(self):
        prices = pd.Series(list(range(200, 100, -1)))
        rsi = calc_rsi(prices)
        assert rsi.iloc[-1] < 50


class TestMACD:
    def test_macd_output_shape(self, sample_close):
        macd_line, signal_line, histogram = calc_macd(sample_close)
        assert len(macd_line) == len(sample_close)
        assert len(signal_line) == len(sample_close)
        assert len(histogram) == len(sample_close)

    def test_histogram_is_diff(self, sample_close):
        macd_line, signal_line, histogram = calc_macd(sample_close)
        diff = macd_line - signal_line
        np.testing.assert_array_almost_equal(histogram.values, diff.values)


class TestBollingerBands:
    def test_bands_order(self, sample_close):
        upper, middle, lower = calc_bollinger_bands(sample_close)
        valid_idx = upper.dropna().index
        assert (upper[valid_idx] >= middle[valid_idx]).all()
        assert (middle[valid_idx] >= lower[valid_idx]).all()

    def test_middle_is_sma(self, sample_close):
        upper, middle, lower = calc_bollinger_bands(sample_close, period=20)
        sma = sample_close.rolling(20).mean()
        pd.testing.assert_series_equal(middle, sma, check_names=False)
