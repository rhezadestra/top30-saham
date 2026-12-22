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


def laporan():
    """Tanggal akhir periode laporan keuangan terbaru tiap emiten yang punya riset format 2 -> {"RAJA": "2026-09-30"}.
    Dipakai aplikasi untuk menandai riset yang sudah tertinggal. Gagal di sini tidak mengganggu market cap."""
    try:
        d = os.path.join(ROOT, "data", "riset")
        ks = sorted({x["kode"] for x in json.load(open(os.path.join(d, "index.json"), encoding="utf-8"))["items"]
                     if json.load(open(os.path.join(d, x["id"] + ".json"), encoding="utf-8")).get("hitung")})
        if not ks:
            return {}
        body = json.dumps({"symbols": {"query": {"types": []}, "tickers": ["IDX:" + k for k in ks]}, "columns": ["name", "fiscal_period_end_fq"]}).encode()
        req = urllib.request.Request("https://scanner.tradingview.com/indonesia/scan", data=body,
                                     headers={"User-Agent": UA, "Content-Type": "application/json", "Origin": "https://www.tradingview.com"})
        with urllib.request.urlopen(req, timeout=30) as r:
            rows = json.load(r).get("data", [])
        out = {n: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d") for n, t in (x["d"] for x in rows) if n in ks and isinstance(t, (int, float)) and t > 1.5e9}
        print("periode laporan:", out)
        return out
    except Exception as e:  # noqa: BLE001
        print("periode laporan tidak terbaca:", e)
        return {}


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
    lk = laporan()
    json.dump({"updated": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "source": "TradingView (market_cap_basic, IDR)",
               **({"lk": lk} if lk else {}), "items": items}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
