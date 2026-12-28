#!/usr/bin/env python3
"""Penutupan harian IHSG (^JKSE) dan USD/IDR (IDR=X) dari Yahoo Finance untuk dasbor Orbit Pasar.

Hasil: data/sosmed/pasar.json = [{date, ihsg, ihsg_chg_pct, usdidr}] untuk 10 hari bursa terakhir yang sudah
selesai (IHSG hari ini baru dipakai setelah pukul 16.20 WIB, kurs hari ini tidak dipakai). Angka kosong ditulis null, tidak diisi tebakan.
Bila Yahoo gagal, berkas lama dibiarkan dan skrip keluar dengan kode 1. Hanya pustaka standar.

Pakai: python3 scripts/update_sosmed_pasar.py [--days 10] [--dry]
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "sosmed", "pasar.json")
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
HOSTS = ["query1.finance.yahoo.com", "query2.finance.yahoo.com"]


def fetch(symbol):
    last = None
    for host in HOSTS:
        url = f"https://{host}/v8/finance/chart/{symbol}?interval=1d&range=1mo&includePrePost=false"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.load(r)
            res = (d.get("chart", {}).get("result") or [None])[0]
            if res:
                return res
            last = str(d.get("chart", {}).get("error"))
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
    raise RuntimeError(f"{symbol}: {last}")


def closes(res, batas):
    """{tanggal WIB: penutupan} sebelum tanggal batas, tanpa nilai kosong."""
    ts = res.get("timestamp") or []
    cl = ((res.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
    out = {}
    for t, c in zip(ts, cl):
        if c is None:
            continue
        d = datetime.fromtimestamp(t, WIB).strftime("%Y-%m-%d")
        if d < batas:
            out[d] = float(c)
    return out


def build(ihsg, fx, days):
    dates = sorted(ihsg)
    rows = []
    for i, d in enumerate(dates):
        prev = ihsg[dates[i - 1]] if i else None
        rows.append({
            "date": d,
            "ihsg": round(ihsg[d], 2),
            "ihsg_chg_pct": round((ihsg[d] / prev - 1) * 100, 2) if prev else None,
            "usdidr": round(fx[d]) if d in fx else None,
        })
    return rows[-days:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=10)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    now = datetime.now(WIB)
    today = now.strftime("%Y-%m-%d")
    tutup = now.hour * 60 + now.minute >= 16 * 60 + 20  # bursa sudah tutup: IHSG hari ini ikut
    try:
        ihsg = closes(fetch("%5EJKSE"), (now + timedelta(days=1)).strftime("%Y-%m-%d") if tutup else today)
        fx = closes(fetch("IDR%3DX"), today)
    except Exception as e:  # noqa: BLE001
        print("GAGAL:", e, file=sys.stderr)
        return 1
    rows = build(ihsg, fx, a.days)
    if len(rows) < 5 or not all(isinstance(r["ihsg"], float) for r in rows):
        print("GAGAL: data IHSG terlalu sedikit", file=sys.stderr)
        return 1
    txt = json.dumps(rows, ensure_ascii=False, indent=1) + "\n"
    if a.dry:
        print(txt)
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(txt)
    # Waktu pembaruan data pasar (WIB), dibaca halaman untuk kartu "Data terakhir diperbarui".
    meta_path = os.path.join(os.path.dirname(OUT), "meta.json")
    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
    except (OSError, ValueError):
        meta = {}
    meta["pasar_updated"] = datetime.now(WIB).isoformat(timespec="seconds")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
        f.write("\n")
    print(f"{len(rows)} hari, {rows[0]['date']} sampai {rows[-1]['date']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
