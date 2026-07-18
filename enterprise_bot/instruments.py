"""NSE/BSE instrument master.

Maps trading symbols (e.g. ``RELIANCE``) to Upstox instrument keys
(e.g. ``NSE_EQ|INE002A01018``).  Loads from the exchange "complete" JSON
dumps published by Upstox; a local ``NSE.json.gz``/``BSE.json.gz`` is used
when present, otherwise the file is downloaded and cached.
"""

from __future__ import annotations

import gzip
import json
import logging
import os
from dataclasses import dataclass

import requests

log = logging.getLogger(__name__)

INSTRUMENT_URLS = {
    "NSE": "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz",
    "BSE": "https://assets.upstox.com/market-quote/instruments/exchange/BSE.json.gz",
}


@dataclass(frozen=True)
class Instrument:
    symbol: str
    name: str
    instrument_key: str
    exchange: str
    tick_size: float
    lot_size: int
    isin: str


class InstrumentMaster:
    def __init__(self, data_dir: str = "."):
        self.data_dir = data_dir
        self._by_symbol: dict[str, Instrument] = {}
        self._loaded_exchanges: set[str] = set()

    def _local_path(self, exchange: str) -> str:
        return os.path.join(self.data_dir, f"{exchange}.json.gz")

    def _download(self, exchange: str) -> str:
        url = INSTRUMENT_URLS[exchange]
        path = self._local_path(exchange)
        log.info("Downloading %s instrument master from %s", exchange, url)
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        with open(path, "wb") as f:
            f.write(resp.content)
        return path

    def load(self, exchange: str) -> None:
        """Load the equity segment of an exchange into the lookup table."""
        exchange = exchange.upper()
        if exchange in self._loaded_exchanges:
            return
        if exchange not in INSTRUMENT_URLS:
            raise ValueError(f"Unsupported exchange: {exchange}")

        path = self._local_path(exchange)
        if not os.path.exists(path):
            path = self._download(exchange)

        with gzip.open(path, "rt", encoding="utf-8") as f:
            records = json.load(f)

        segment = f"{exchange}_EQ"
        count = 0
        for rec in records:
            if rec.get("segment") != segment or rec.get("instrument_type") != "EQ":
                continue
            sym = rec.get("trading_symbol", "").upper()
            if not sym:
                continue
            inst = Instrument(
                symbol=sym,
                name=rec.get("name", ""),
                instrument_key=rec["instrument_key"],
                exchange=exchange,
                tick_size=float(rec.get("tick_size", 5.0)) / 100.0,  # paise -> rupees
                lot_size=int(rec.get("lot_size", 1)),
                isin=rec.get("isin", ""),
            )
            # NSE takes priority if the same symbol trades on both exchanges
            if sym not in self._by_symbol or exchange == "NSE":
                self._by_symbol[sym] = inst
            count += 1
        self._loaded_exchanges.add(exchange)
        log.info("Loaded %d %s equities", count, exchange)

    def get(self, symbol: str) -> Instrument | None:
        return self._by_symbol.get(symbol.upper())

    def resolve(self, symbols: list[str]) -> tuple[dict[str, Instrument], list[str]]:
        """Split symbols into (resolved instruments, unknown symbols)."""
        found: dict[str, Instrument] = {}
        missing: list[str] = []
        for sym in symbols:
            inst = self.get(sym)
            if inst:
                found[inst.symbol] = inst
            else:
                missing.append(sym.upper())
        return found, missing
