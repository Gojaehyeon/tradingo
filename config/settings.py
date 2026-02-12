import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Settings:
    # Upbit API
    upbit_access_key: str = ""
    upbit_secret_key: str = ""

    # Trading
    trade_market: str = "KRW-BTC"
    trade_amount_krw: float = 5000.0
    trade_interval_seconds: int = 60

    # Risk Management
    stop_loss_pct: float = 3.0
    max_position_pct: float = 50.0

    # Kimchi Premium
    kimchi_premium_threshold: float = 5.0

    # Logging
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, env_path: str = ".env") -> "Settings":
        load_dotenv(env_path)
        return cls(
            upbit_access_key=os.getenv("UPBIT_ACCESS_KEY", ""),
            upbit_secret_key=os.getenv("UPBIT_SECRET_KEY", ""),
            trade_market=os.getenv("TRADE_MARKET", "KRW-BTC"),
            trade_amount_krw=float(os.getenv("TRADE_AMOUNT_KRW", "5000")),
            trade_interval_seconds=int(os.getenv("TRADE_INTERVAL_SECONDS", "60")),
            stop_loss_pct=float(os.getenv("STOP_LOSS_PCT", "3.0")),
            max_position_pct=float(os.getenv("MAX_POSITION_PCT", "50.0")),
            kimchi_premium_threshold=float(
                os.getenv("KIMCHI_PREMIUM_THRESHOLD", "5.0")
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
