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
    out = {}
    # Data halaman tertanam sebagai objek JS: {s:"idx/BBCA",n:"Bank Central Asia Tbk.",...} (format bisa berubah; coba beberapa pola)
    for pat in (r'\bs:"(?:idx/)?([A-Z0-9]{4})",n:"([^"]+)"', r'"s":"(?:idx/)?([A-Z0-9]{4})","n":"([^"]+)"',
                r'/quote/idx/([A-Z0-9]{4})/?"[^>]*>(?:[^<]*)</a>\s*</td>\s*<td[^>]*>([^<]+)</td>'):
        for k, n in re.findall(pat, html):
            out.setdefault(k, {"k": k, "n": n.strip()})
        if len(out) > 500:
            break
    ks = sorted(out)
    print("sa rentang:", ks[:3], ks[-3:], "total:", re.findall(r'(?:resultsCount|count|total)[":]+(\d+)', html)[:5], "api:", sorted(set(re.findall(r'/api/[a-zA-Z0-9/_?=&.-]+', html)))[:10])
    if len(out) < 500:
        i = html.find("BBCA")
        print("contoh:", len(html), html[max(0, i - 300):i + 300].replace("\n", " ") if i >= 0 else html[:600])
    return list(out.values())


def from_tradingview():
    body = json.dumps({"filter": [{"left": "type", "operation": "in_range", "right": ["stock", "dr", "fund"]}],
                       "markets": ["indonesia"], "symbols": {"query": {"types": []}, "tickers": []},
                       "columns": ["name", "description", "type", "exchange"], "sort": {"sortBy": "name", "sortOrder": "asc"},
                       "range": [0, 3000]}).encode()
    req = urllib.request.Request("https://scanner.tradingview.com/indonesia/scan", data=body,
                                 headers={"User-Agent": UA, "Content-Type": "application/json", "Origin": "https://www.tradingview.com"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    out = []
    for row in d.get("data", []):
        name, desc, typ, exch = row["d"]
        if exch == "IDX" and re.fullmatch(r"[A-Z]{4}", name or "") and typ == "stock":
            out.append({"k": name, "n": (desc or "").strip()})
    print("tradingview total", d.get("totalCount"))
    return out


def main():
    for name, fn in (("idx", from_idx), ("tradingview", from_tradingview), ("stockanalysis", from_stockanalysis)):
        try:
            rows = fn()
            print(name, len(rows))
            if len(rows) > 800:
                rows = sorted({r["k"]: r for r in rows}.values(), key=lambda r: r["k"])
                json.dump({"updated": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "source": name, "items": rows},
                          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
                return
        except Exception as e:  # noqa: BLE001
            print(name, "gagal:", type(e).__name__, e)
    sys.exit(1)


if __name__ == "__main__":
    main()
