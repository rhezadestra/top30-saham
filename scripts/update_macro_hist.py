#!/usr/bin/env python3
"""Riwayat NYATA untuk grafik Macroeconomy (5 tahun) -> data/macro_hist.json.

Sumber publik tanpa API key (dijalankan di GitHub Actions, bukan di browser):
  - Yahoo Finance chart API (harian): kurs, DXY, Brent, VIX, UST 10Y, CPO, batubara
  - FRED (St. Louis Fed) CSV: Fed Funds upper, UST 10Y, US CPI, Brent, serta seri bulanan
    Indonesia/IMF (CPI, cadangan devisa, neraca dagang, yield obligasi, PDB, harga komoditas)
Setiap kunci mencoba beberapa kandidat; kandidat yang gagal atau datanya basi (> 200 hari) dilewati.
Hanya pustaka standar Python.
"""
import csv
import io
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "macro_hist.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
START = (date.today() - timedelta(days=5 * 366)).isoformat()
STALE_DAYS = 200


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def yahoo(sym):
    for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
        try:
            d = json.loads(get(f"https://{host}/v8/finance/chart/{urllib.request.quote(sym)}?interval=1d&range=5y"))
            res = d["chart"]["result"][0]
            ts, cl = res["timestamp"], res["indicators"]["quote"][0]["close"]
            off = res.get("meta", {}).get("gmtoffset", 0)
            pts = {}
            for t, c in zip(ts, cl):
                if c is not None:
                    pts[datetime.fromtimestamp(t + off, timezone.utc).date().isoformat()] = c
            return sorted(pts.items())
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"yahoo {sym}: {last}")


def fred(sid):
    txt = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={(date.today() - timedelta(days=6 * 366)).isoformat()}")
    rows = list(csv.reader(io.StringIO(txt)))
    out = []
    for r in rows[1:]:
        if len(r) >= 2 and r[1] not in ("", "."):
            try:
                out.append((r[0], float(r[1])))
            except ValueError:
                pass
    if not out:
        raise RuntimeError(f"fred {sid}: kosong")
    return out


def yoy(pts, lag):
    m = dict(pts)
    keys = [k for k, _ in pts]
    out = []
    for i, k in enumerate(keys):
        if i >= lag and m[keys[i - lag]]:
            out.append((k, (m[k] / m[keys[i - lag]] - 1) * 100))
    return out


def monthly_end(pts):
    last = {}
    for d, v in pts:
        last[d[:7]] = (d, v)
    return [last[k] for k in sorted(last)]


# kunci -> daftar kandidat: (jenis, id, transform, freq, sumber, url)
Y = lambda s: f"https://finance.yahoo.com/quote/{s}"  # noqa: E731
F = lambda s: f"https://fred.stlouisfed.org/series/{s}"  # noqa: E731
CAND = {
    # ---------- Indonesia ----------
    "kurs": [("y", "IDR=X", None, "d", "Yahoo Finance", Y("IDR=X")), ("f", "CCUSMA02IDM618N", None, "m", "FRED / OECD", F("CCUSMA02IDM618N"))],
    "ihk": [("f", "IDNCPIALLMINMEI", "yoy12", "m", "FRED / OECD", F("IDNCPIALLMINMEI"))],
    "cadev": [("f", "TRESEGIDM052N", "bn_from_mn", "m", "FRED / IMF", F("TRESEGIDM052N"))],
    "nd": [("f", "XTNTVA01IDM667S", "bn", "m", "FRED / OECD", F("XTNTVA01IDM667S")), ("f", "XTNTVA01IDM664S", "bn", "m", "FRED / OECD", F("XTNTVA01IDM664S"))],
    "sbn10": [("f", "IRLTLT01IDM156N", None, "m", "FRED / OECD", F("IRLTLT01IDM156N"))],
    "pdb": [("f", "NGDPRSAXDCIDQ", "yoy4", "q", "FRED / IMF", F("NGDPRSAXDCIDQ")), ("f", "NAEXKP01IDQ657S", None, "q", "FRED / OECD", F("NAEXKP01IDQ657S"))],
    "birate": [("f", "INTDSRIDM193N", None, "m", "FRED / IMF", F("INTDSRIDM193N"))],
    # ---------- Global ----------
    "ffr": [("f", "DFEDTARU", "monthly", "m", "FRED / Federal Reserve", F("DFEDTARU"))],
    "ust": [("f", "DGS10", None, "d", "FRED / US Treasury", F("DGS10")), ("y", "^TNX", None, "d", "Yahoo Finance", Y("^TNX"))],
    "dxy": [("y", "DX-Y.NYB", None, "d", "Yahoo Finance (ICE)", Y("DX-Y.NYB"))],
    "vix": [("y", "^VIX", None, "d", "Yahoo Finance (Cboe)", Y("^VIX"))],
    "brent": [("y", "BZ=F", None, "d", "Yahoo Finance (ICE)", Y("BZ=F")), ("f", "DCOILBRENTEU", None, "d", "FRED / EIA", F("DCOILBRENTEU"))],
    "coal": [("y", "MTF=F", None, "d", "Yahoo Finance (ICE Newcastle)", Y("MTF=F")), ("f", "PCOALAUUSDM", None, "m", "FRED / IMF (Australian coal)", F("PCOALAUUSDM"))],
    "cpo": [("y", "FCPO.KL", None, "d", "Yahoo Finance (Bursa Malaysia)", Y("FCPO.KL")), ("f", "PPOILUSDM", None, "m", "FRED / IMF (US$/ton)", F("PPOILUSDM"))],
    "nikel": [("f", "PNICKUSDM", None, "m", "FRED / IMF (LME)", F("PNICKUSDM"))],
    "cpius": [("f", "CPIAUCSL", "yoy12", "m", "FRED / BLS", F("CPIAUCSL"))],
}


def run_one(kind, sid, tf):
    pts = yahoo(sid) if kind == "y" else fred(sid)
    if tf == "yoy12":
        pts = yoy(pts, 12)
    elif tf == "yoy4":
        pts = yoy(pts, 4)
    elif tf == "bn_from_mn":
        pts = [(d, v / 1000) for d, v in pts]
    elif tf == "bn":
        pts = [(d, v / 1e9) for d, v in pts]
    elif tf == "monthly":
        pts = monthly_end(pts)
    pts = [(d, round(v, 4)) for d, v in pts if d >= START]
    if len(pts) < 2:
        raise RuntimeError("titik < 2")
    age = (date.today() - date.fromisoformat(pts[-1][0][:10])).days
    if age > STALE_DAYS:
        raise RuntimeError(f"basi: titik terakhir {pts[-1][0]}")
    return pts


def main():
    only = set(sys.argv[1:])
    out = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "series": {}, "log": {}}
    for key, cands in CAND.items():
        if only and key not in only:
            continue
        log = []
        for kind, sid, tf, freq, src, url in cands:
            try:
                pts = run_one(kind, sid, tf)
                out["series"][key] = {"freq": freq, "source": src, "url": url, "id": sid, "points": pts}
                log.append(f"OK {sid} n={len(pts)} last={pts[-1]}")
                break
            except Exception as e:  # noqa: BLE001
                log.append(f"GAGAL {sid}: {e}")
        out["log"][key] = log
        print(key, " | ".join(log), flush=True)
    if not out["series"]:
        print("Tidak ada seri berhasil")
        return 1
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("OK", len(out["series"]), "seri ->", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
