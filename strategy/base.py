from abc import ABC, abstractmethod
from enum import Enum
from typing import Tuple

import pandas as pd


class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class StrategyBase(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    def analyze(self, df: pd.DataFrame, **kwargs) -> Tuple[Signal, str]:
        """Return (signal, reason) tuple."""
        ...
