"""SQLite state for the FX paper bot. Stop and resume at any time."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS closes (day TEXT, pair TEXT, bid REAL, ask REAL, PRIMARY KEY (day, pair));
CREATE TABLE IF NOT EXISTS fills (
    id INTEGER PRIMARY KEY, day TEXT, ccy TEXT, pair TEXT, side TEXT, units REAL, price REAL,
    usd_notional REAL, cost_usd REAL, model_cost_usd REAL, reason TEXT);
CREATE TABLE IF NOT EXISTS daily (
    day TEXT PRIMARY KEY, equity REAL, shadow_equity REAL, price_pnl REAL, carry_pnl REAL,
    markup REAL, costs REAL, gross REAL, in_market INTEGER, event TEXT, detail TEXT);
"""


class FxLedger:
    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.executescript(SCHEMA)
        self.db.commit()

    def get(self, key, default=None):
        row = self.db.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def set(self, key, value):
        self.db.execute("INSERT OR REPLACE INTO kv VALUES (?, ?)", (key, json.dumps(value)))

    def save_closes(self, day: str, closes: dict[str, tuple[float, float]]):
        self.db.executemany("INSERT OR REPLACE INTO closes VALUES (?, ?, ?, ?)",
                            [(day, p, b, a) for p, (b, a) in closes.items()])

    def closes(self) -> pd.DataFrame:
        """Wide frame: index day (str, sorted), columns (pair, 'bid'|'ask')."""
        df = pd.read_sql("SELECT * FROM closes", self.db)
        if df.empty:
            return pd.DataFrame()
        w = df.pivot(index="day", columns="pair", values=["bid", "ask"]).swaplevel(axis=1).sort_index(axis=1)
        return w.sort_index()

    def add_fill(self, **f):
        self.db.execute(f"INSERT INTO fills ({', '.join(f)}) VALUES ({', '.join('?' * len(f))})", tuple(f.values()))

    def add_daily(self, **d):
        d["detail"] = json.dumps(d.get("detail", {}))
        self.db.execute(f"INSERT OR REPLACE INTO daily ({', '.join(d)}) VALUES ({', '.join('?' * len(d))})",
                        tuple(d.values()))

    def daily(self) -> pd.DataFrame:
        return pd.read_sql("SELECT * FROM daily ORDER BY day", self.db)

    def fills(self) -> pd.DataFrame:
        return pd.read_sql("SELECT * FROM fills ORDER BY id", self.db)

    def commit(self):
        self.db.commit()
