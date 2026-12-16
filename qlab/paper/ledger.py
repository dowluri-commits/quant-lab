"""SQLite persistence: the bot can stop and resume at any time without losing state."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS positions (
    perp TEXT PRIMARY KEY, spot TEXT, scale REAL, qty REAL, spot_qty REAL,
    spot_entry REAL, perp_entry REAL, margin REAL, ref_mark REAL,
    opened_ms INTEGER, last_funding_ms INTEGER, last_check_ms INTEGER, signal REAL);
CREATE TABLE IF NOT EXISTS fills (
    id INTEGER PRIMARY KEY, ts_ms INTEGER, perp TEXT, market TEXT, symbol TEXT, side TEXT,
    qty REAL, vwap REAL, mid REAL, fee REAL, slippage_bps REAL, reason TEXT);
CREATE TABLE IF NOT EXISTS funding (
    id INTEGER PRIMARY KEY, ts_ms INTEGER, perp TEXT, rate REAL, mark REAL, amount REAL,
    UNIQUE(perp, ts_ms));
CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, ts_ms INTEGER, kind TEXT, perp TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS equity (ts_ms INTEGER PRIMARY KEY, equity REAL, cash REAL, n_pairs INTEGER, detail TEXT);
CREATE TABLE IF NOT EXISTS round_trips (
    id INTEGER PRIMARY KEY, perp TEXT, opened_ms INTEGER, closed_ms INTEGER, reason TEXT,
    notional REAL, funding REAL, basis_pnl REAL, fees REAL, slippage REAL, net REAL);
"""


@dataclass
class Position:
    perp: str
    spot: str
    scale: float
    qty: float            # perp contracts (short)
    spot_qty: float       # spot units held (= qty * scale)
    spot_entry: float     # spot vwap per spot unit
    perp_entry: float     # perp vwap per contract
    margin: float         # isolated margin posted, incl. funding credited
    ref_mark: float       # mark at last margin top-up (alarm reference)
    opened_ms: int
    last_funding_ms: int
    last_check_ms: int
    signal: float

    def margin_balance(self, mark: float) -> float:
        return self.margin + self.qty * (self.perp_entry - mark)

    def liq_price(self, mmr: float) -> float:
        return (self.margin + self.qty * self.perp_entry) / (self.qty * (1 + mmr))


class Ledger:
    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.executescript(SCHEMA)
        self.db.commit()

    # key/value state
    def get(self, key: str, default=None):
        row = self.db.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def set(self, key: str, value) -> None:
        self.db.execute("INSERT OR REPLACE INTO kv VALUES (?, ?)", (key, json.dumps(value)))

    # positions
    def positions(self) -> dict[str, Position]:
        cols = [f for f in Position.__dataclass_fields__]
        rows = self.db.execute(f"SELECT {', '.join(cols)} FROM positions").fetchall()
        return {r[0]: Position(*r) for r in rows}

    def save_position(self, p: Position) -> None:
        d = asdict(p)
        self.db.execute(f"INSERT OR REPLACE INTO positions ({', '.join(d)}) VALUES ({', '.join('?' * len(d))})",
                        tuple(d.values()))

    def delete_position(self, perp: str) -> None:
        self.db.execute("DELETE FROM positions WHERE perp=?", (perp,))

    # journals
    def add_fill(self, perp: str, f, reason: str) -> None:
        self.db.execute("INSERT INTO fills (ts_ms, perp, market, symbol, side, qty, vwap, mid, fee, slippage_bps, reason)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                        (f.ts_ms, perp, f.market, f.symbol, f.side, f.qty, f.vwap, f.mid, f.fee, f.slippage_bps, reason))

    def add_funding(self, perp: str, ts_ms: int, rate: float, mark: float, amount: float) -> bool:
        cur = self.db.execute("INSERT OR IGNORE INTO funding (ts_ms, perp, rate, mark, amount) VALUES (?,?,?,?,?)",
                              (ts_ms, perp, rate, mark, amount))
        return cur.rowcount > 0

    def add_event(self, ts_ms: int, kind: str, perp: str | None, **detail) -> None:
        self.db.execute("INSERT INTO events (ts_ms, kind, perp, detail) VALUES (?,?,?,?)",
                        (ts_ms, kind, perp, json.dumps(detail)))

    def add_equity(self, ts_ms: int, equity: float, cash: float, n_pairs: int, **detail) -> None:
        self.db.execute("INSERT OR REPLACE INTO equity VALUES (?,?,?,?,?)",
                        (ts_ms, equity, cash, n_pairs, json.dumps(detail)))

    def add_round_trip(self, **rt) -> None:
        self.db.execute(f"INSERT INTO round_trips ({', '.join(rt)}) VALUES ({', '.join('?' * len(rt))})",
                        tuple(rt.values()))

    def commit(self) -> None:
        self.db.commit()
