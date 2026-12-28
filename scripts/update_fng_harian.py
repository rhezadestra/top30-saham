#!/usr/bin/env python3
"""Seri harian untuk Indonesia Macro Fear & Greed: data/fng/harian.json (dijalankan GitHub Actions, tanpa token).

Isi: {"updated", "s": {kunci: {"n", "src", "url", "p": [[tanggal, nilai], ...]}}}
  kurs   USD/IDR            Yahoo Finance IDR=X
  ust    US Treasury 10Y    Yahoo Finance ^TNX
  dxy    indeks dolar       Yahoo Finance DX-Y.NYB
  vix    VIX                Yahoo Finance ^VIX
  hy     spread obligasi berisiko AS (OAS, %)   FRED BAMLH0A0HYM2
  sbn10  yield SBN 10 tahun TradingView TVC:ID10Y (hanya nilai terakhir; riwayat dari data/fng/riwayat.json)
Seri yang gagal diambil dibiarkan seperti semula. Tidak ada angka tebakan. Hanya pustaka standar.
Pakai: python3 scripts/update_fng_harian.py
"""
import csv
import io
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "fng", "harian.json")
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BATAS = 1300  # titik per seri (sekitar 5 tahun)
YAHOO = {
    "kurs": ("IDR=X", "USD/IDR", 0, (8000, 40000)),
    "ust": ("%5ETNX", "US Treasury 10Y", 3, (0.2, 20)),
    "dxy": ("DX-Y.NYB", "DXY", 2, (60, 180)),
    "vix": ("%5EVIX", "VIX", 2, (5, 150)),
}


def get(url, data=None, headers=None, t=30):
    r = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(r, timeout=t) as f:
        return f.read()


def yahoo(sym, dec, lim):
    err = None
    for h in ("query1", "query2"):
        try:
            j = json.loads(get(f"https://{h}.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=5y&includePrePost=false"))
            r = j["chart"]["result"][0]
            off = r["meta"].get("gmtoffset") or 0
            out = {}
            for ts, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
                if c is None or not (lim[0] <= c <= lim[1]):
                    continue
                d = datetime.fromtimestamp(ts + off, timezone.utc)
                if d.weekday() < 5:
                    out[d.strftime("%Y-%m-%d")] = round(c, dec) if dec else round(c)
            if len(out) > 100:
                return out
            err = f"hanya {len(out)} titik"
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
    raise RuntimeError(err)


def fred(seri):
    out = {}
    teks = None
    for ua in ("destranomic-bot/1.0 (+https://github.com/rhezadestra/top30-saham)", "python-urllib/3"):
        try:
            teks = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={seri}", headers={"User-Agent": ua, "Accept": "text/csv"}, t=40).decode()
            break
        except Exception as e:  # noqa: BLE001
            salah = f"{type(e).__name__}: {e}"
    if teks is None:
        raise RuntimeError(salah)
    for row in csv.reader(io.StringIO(teks)):
        try:
            datetime.strptime(row[0], "%Y-%m-%d")
            out[row[0]] = float(row[1])
        except (ValueError, IndexError):
            continue
    if len(out) < 100:
        raise RuntimeError(f"hanya {len(out)} titik")
    return out


def tradingview(sym):
    q = urllib.parse.urlencode({"symbol": sym, "fields": "close,update_mode,time", "no_404": "true"})
    j = json.loads(get("https://scanner.tradingview.com/symbol?" + q, headers={"Origin": "https://www.tradingview.com"}))
    c = j.get("close")
    if not c:
        raise RuntimeError(f"kosong: {j}")
    now = datetime.now(WIB)
    if j.get("time"):
        d = datetime.fromtimestamp(j["time"], WIB)
    else:
        d = now if now.hour >= 17 else now - timedelta(days=1)
    while d.weekday() > 4:
        d -= timedelta(days=1)
    return {d.strftime("%Y-%m-%d"): round(float(c), 3)}


def main():
    try:
        lama = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        lama = {"s": {}}
    S, gagal = dict(lama.get("s") or {}), {}

    def isi(k, nama, src, url, f, ganti):
        try:
            baru = f()
        except Exception as e:  # noqa: BLE001
            gagal[k] = str(e)[:200]
            return
        p = {} if ganti else {d: v for d, v in (S.get(k) or {}).get("p", [])}
        p.update(baru)
        S[k] = {"n": nama, "src": src, "url": url, "p": [[d, p[d]] for d in sorted(p)][-BATAS:]}

    for k, (sym, nama, dec, lim) in YAHOO.items():
        isi(k, nama, "Yahoo Finance", "https://finance.yahoo.com/quote/" + sym + "/", lambda s=sym, d=dec, l=lim: yahoo(s, d, l), True)
    isi("hy", "US high yield OAS", "ICE BofA lewat FRED", "https://fred.stlouisfed.org/series/BAMLH0A0HYM2", lambda: fred("BAMLH0A0HYM2"), True)
    isi("sbn10", "SBN 10Y", "TradingView (TVC:ID10Y)", "https://www.tradingview.com/symbols/TVC-ID10Y/", lambda: tradingview("TVC:ID10Y"), False)
    for k, v in S.items():
        print(k, len(v["p"]), v["p"][0], v["p"][-1])
    if gagal:
        print("GAGAL:", gagal)
    if len(gagal) >= 6:
        sys.exit("semua gagal, berkas tidak ditulis")
    if S == lama.get("s"):
        print("tidak ada perubahan")
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"updated": datetime.now(WIB).isoformat(timespec="seconds"), "gagal": gagal, "s": S}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
