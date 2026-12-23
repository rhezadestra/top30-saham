#!/usr/bin/env python3
"""Ambil market cap (Rp) emiten di data/grup.json dari TradingView scanner ke data/mcap.json.

Hanya pustaka standar. Dijalankan oleh .github/workflows/mcap.yml.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRUP = os.path.join(ROOT, "data", "grup.json")
OUT = os.path.join(ROOT, "data", "mcap.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def main():
    g = json.load(open(GRUP, encoding="utf-8"))
    tks = sorted({e["ticker"] for x in g["grup"] for e in x["emiten"]})
    body = json.dumps({"symbols": {"query": {"types": []}, "tickers": ["IDX:" + t for t in tks]},
                       "columns": ["name", "market_cap_basic", "close", "currency"], "range": [0, len(tks) + 20]}).encode()
    req = urllib.request.Request("https://scanner.tradingview.com/indonesia/scan", data=body,
                                 headers={"User-Agent": UA, "Content-Type": "application/json", "Origin": "https://www.tradingview.com"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    items = {}
    for row in d.get("data", []):
        name, mc, close, cur = row["d"]
        if name in tks and mc and (cur in (None, "IDR")):
            items[name] = {"mcap": round(float(mc)), "harga": close}
    miss = [t for t in tks if t not in items]
    print("diperoleh", len(items), "dari", len(tks), "tanpa data:", miss)
    if len(items) < len(tks) * 0.5:
        sys.exit("terlalu sedikit data, tidak ditulis")
    json.dump({"updated": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "source": "TradingView (market_cap_basic, IDR)",
               "items": items}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
