import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
import pandas as pd

from engine.risk_manager import RiskManager
from exchange.base import ExchangeBase


class MockExchange(ExchangeBase):
    def __init__(self, balance=1_000_000, price=50_000_000, position=None):
        self._balance = balance
        self._price = price
        self._position = position

    def get_balance(self, currency="KRW"):
        return self._balance

    def get_current_price(self, market):
        return self._price

    def get_ohlcv(self, market, interval="minute60", count=200):
        return pd.DataFrame()

    def buy_market(self, market, amount_krw):
        return {}

    def sell_market(self, market, volume):
        return {}

    def get_position(self, currency):
        return self._position


class TestRiskManager:
    def test_can_buy_with_enough_balance(self):
        exchange = MockExchange(balance=1_000_000)
        rm = RiskManager(exchange, max_position_pct=50.0)
        assert rm.can_buy("KRW-BTC", 100_000) is True

    def test_cannot_buy_insufficient_balance(self):
        exchange = MockExchange(balance=1_000)
        rm = RiskManager(exchange)
        assert rm.can_buy("KRW-BTC", 100_000) is False

    def test_cannot_buy_max_position_reached(self):
        exchange = MockExchange(
            balance=100_000,
            price=50_000_000,
            position={"currency": "BTC", "balance": 0.01, "avg_buy_price": 50_000_000},
        )
        rm = RiskManager(exchange, max_position_pct=50.0)
        # position value = 0.01 * 50M = 500K, total = 600K, pct = 83%
        assert rm.can_buy("KRW-BTC", 100_000) is False

    def test_stop_loss_triggered(self):
        exchange = MockExchange(
            price=48_000_000,
            position={"currency": "BTC", "balance": 0.001, "avg_buy_price": 50_000_000},
        )
        rm = RiskManager(exchange, stop_loss_pct=3.0)
        # loss = (48M - 50M) / 50M = -4%
        assert rm.check_stop_loss("KRW-BTC") is True

    def test_stop_loss_not_triggered(self):
        exchange = MockExchange(
            price=49_500_000,
            position={"currency": "BTC", "balance": 0.001, "avg_buy_price": 50_000_000},
        )
        rm = RiskManager(exchange, stop_loss_pct=3.0)
        # loss = -1%
        assert rm.check_stop_loss("KRW-BTC") is False

    def test_no_stop_loss_without_position(self):
        exchange = MockExchange(price=48_000_000, position=None)
        rm = RiskManager(exchange, stop_loss_pct=3.0)
        assert rm.check_stop_loss("KRW-BTC") is False

    def test_get_sell_volume(self):
        exchange = MockExchange(
            position={"currency": "BTC", "balance": 0.005, "avg_buy_price": 50_000_000}
        )
        rm = RiskManager(exchange)
        assert rm.get_sell_volume("KRW-BTC") == 0.005

    def test_get_sell_volume_no_position(self):
        exchange = MockExchange(position=None)
        rm = RiskManager(exchange)
        assert rm.get_sell_volume("KRW-BTC") == 0.0
