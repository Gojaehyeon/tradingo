import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path("tradingo.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    market TEXT NOT NULL,
    side TEXT NOT NULL,
    price REAL NOT NULL,
    volume REAL NOT NULL,
    amount_krw REAL NOT NULL,
    strategy TEXT,
    reason TEXT
);

CREATE TABLE IF NOT EXISTS ohlcv_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    market TEXT NOT NULL,
    datetime TEXT NOT NULL,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume REAL,
    UNIQUE(market, datetime)
);

CREATE TABLE IF NOT EXISTS positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    market TEXT NOT NULL UNIQUE,
    avg_buy_price REAL NOT NULL,
    volume REAL NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    path = db_path or str(DB_PATH)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    conn = get_connection(db_path)
    conn.executescript(SCHEMA)
    conn.close()
