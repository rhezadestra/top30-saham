#!/usr/bin/env python3
"""Ambil daftar semua saham tercatat di BEI (kode + nama) ke data/emiten.json untuk autocomplete.

Sumber utama: API publik idx.co.id. Cadangan: daftar sektor stockanalysis.com. Hanya pustaka standar.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "emiten.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Referer": "https://www.idx.co.id/id/data-pasar/data-saham/daftar-saham/"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def from_idx():
    d = json.loads(get("https://www.idx.co.id/primary/StockData/GetSecuritiesStock?start=0&length=9999&code=&sector=&board=&language=id-id"))
    rows = d.get("data") or []
    return [{"k": r["Code"].strip(), "n": r["Name"].strip(), "p": r.get("ListingBoard", "")} for r in rows if r.get("Code")]


def from_stockanalysis():
    html = get("https://stockanalysis.com/list/indonesia-stock-exchange/", "text/html")
    out = []
    for k, n in re.findall(r'/quote/idx/([A-Z0-9]{4})/[^"]*"[^>]*>[^<]*</a></td><td[^>]*>([^<]+)</td>', html):
        out.append({"k": k, "n": n.strip()})
    return out


def main():
    for name, fn in (("idx", from_idx), ("stockanalysis", from_stockanalysis)):
        try:
            rows = fn()
            print(name, len(rows))
            if len(rows) > 500:
                rows = sorted({r["k"]: r for r in rows}.values(), key=lambda r: r["k"])
                json.dump({"updated": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "source": name, "items": rows},
                          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
                return
        except Exception as e:  # noqa: BLE001
            print(name, "gagal:", type(e).__name__, e)
    sys.exit(1)


if __name__ == "__main__":
    main()
