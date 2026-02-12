from abc import ABC, abstractmethod
from typing import Optional

import pandas as pd


class ExchangeBase(ABC):
    @abstractmethod
    def get_balance(self, currency: str = "KRW") -> float:
        ...

    @abstractmethod
    def get_current_price(self, market: str) -> float:
        ...

    @abstractmethod
    def get_ohlcv(
        self, market: str, interval: str = "minute60", count: int = 200
    ) -> pd.DataFrame:
        ...

    @abstractmethod
    def buy_market(self, market: str, amount_krw: float) -> Optional[dict]:
        ...

    @abstractmethod
    def sell_market(self, market: str, volume: float) -> Optional[dict]:
        ...

    @abstractmethod
    def get_position(self, currency: str) -> Optional[dict]:
        ...
