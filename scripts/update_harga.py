#!/usr/bin/env python3
"""Ambil harga intraday emiten yang paling banyak diberitakan dari Yahoo Finance.

Emiten dipilih dari data/live.json (jumlah artikel 24 jam). Hasil ditulis ke data/harga.json.
Data Yahoo untuk BEI tertunda sekitar 10 menit. Hanya pustaka standar Python.

Pakai: python3 scripts/update_harga.py [--limit 12] [--test KODE ...]
"""
import argparse
import json
import os
import time
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(ROOT, "data", "live.json")
OUT = os.path.join(ROOT, "data", "harga.json")
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
HOSTS = ["query1.finance.yahoo.com", "query2.finance.yahoo.com"]


def fetch(code, interval="5m", rng="1d", symbol=None):
    last = None
    for host in HOSTS:
        sym = symbol or f"{code}.JK"
        url = f"https://{host}/v8/finance/chart/{sym}?interval={interval}&range={rng}&includePrePost=false"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                d = json.load(r)
            res = (d.get("chart", {}).get("result") or [None])[0]
            if not res:
                last = "kosong: " + str(d.get("chart", {}).get("error"))
                continue
            return res, None
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
    return None, last


CBOE_HIST = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"


def get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def fetch_vix(days=63):
    """VIX: penutupan harian resmi dari Cboe (VIX_History.csv) + harga terkini dari Yahoo ^VIX
    (tertunda ±15 menit). Jika Cboe gagal, riwayat harian juga dari Yahoo.
    Hasil: {price, prev, pct, asof, t[], c[], source}."""
    errs, t, c = [], [], []
    try:
        rows = [ln.split(",") for ln in get(CBOE_HIST).strip().splitlines()[1:]]
        for r in rows[-days:]:
            m, d, y = (int(x) for x in r[0].split("/"))
            t.append(int(datetime(y, m, d, 16, 0, tzinfo=timezone(timedelta(hours=-5))).timestamp()))
            c.append(round(float(r[4]), 2))
    except Exception as e:  # noqa: BLE001
        errs.append(f"cboe: {type(e).__name__}: {e}")
        t, c = [], []
    res, err = fetch("VIX", interval="1d", rng="3mo", symbol="%5EVIX")
    price = pct = asof = None
    if res:
        meta = res.get("meta", {})
        price, pct = meta.get("regularMarketPrice"), meta.get("regularMarketChangePercent")
        if meta.get("regularMarketTime"):
            asof = datetime.fromtimestamp(meta["regularMarketTime"], WIB).isoformat(timespec="seconds")
        if len(c) < 2:
            row = parse(res)
            if row:
                t, c = row["t"], row["c"]
    else:
        errs.append(f"yahoo: {err}")
    if price is None and len(c) >= 2:
        price, pct = c[-1], round((c[-1] - c[-2]) / c[-2] * 100, 2)
        asof = datetime.fromtimestamp(t[-1], WIB).isoformat(timespec="seconds")
    if len(c) < 2 or price is None:
        return None, "; ".join(errs) or "tanpa data"
    prev = round(price / (1 + pct / 100), 2) if pct is not None else None
    src = ("Cboe" if not any(x.startswith("cboe") for x in errs) else "Yahoo Finance") + " (harian) + Yahoo Finance (terkini, tertunda ±15 menit)"
    return {"price": round(float(price), 2), "prev": prev, "pct": round(float(pct), 2) if pct is not None else None,
            "asof": asof, "t": t, "c": c, "source": src}, None


def parse(res):
    meta = res.get("meta", {})
    ts = res.get("timestamp") or []
    q = ((res.get("indicators") or {}).get("quote") or [{}])[0]
    pts = [(t, q["close"][i], q.get("high", [None] * len(ts))[i], q.get("low", [None] * len(ts))[i])
           for i, t in enumerate(ts) if q.get("close") and q["close"][i] is not None]
    if not pts:
        return None
    price = meta.get("regularMarketPrice") or pts[-1][1]
    prev = meta.get("chartPreviousClose") or meta.get("previousClose")
    return {
        "price": price,
        "prev": prev,
        "pct": round((price - prev) / prev * 100, 2) if prev else None,
        "high": meta.get("regularMarketDayHigh"),
        "low": meta.get("regularMarketDayLow"),
        "volume": meta.get("regularMarketVolume"),
        "asof": datetime.fromtimestamp(meta.get("regularMarketTime") or pts[-1][0], WIB).isoformat(timespec="seconds"),
        "t": [p[0] for p in pts],
        "c": [round(p[1], 2) for p in pts],
        "open": next((o for o in (q.get("open") or []) if o is not None), None),
    }


def pick(limit):
    try:
        live = json.load(open(LIVE, encoding="utf-8"))
    except (OSError, ValueError):
        return []
    cnt = Counter()
    for t in live.get("topics", []):
        for k in t.get("tickers", []):
            cnt[k] += len(t.get("sources", []))
    return [k for k, _ in cnt.most_common(limit)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--test", nargs="*")
    args = ap.parse_args()
    # Ambil kandidat lebih banyak; kode yang tidak ada di Yahoo dilewati sampai terkumpul --limit emiten.
    codes = args.test or pick(args.limit * 2)
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    out, errs = {}, {}
    for code in codes:
        if not args.test and len(out) >= args.limit:
            break
        res, err = fetch(code)
        row = parse(res) if res else None
        if row:
            out[code] = row
        else:
            errs[code] = err or "tanpa data"
            if code in old.get("tickers", {}) and len(out) < args.limit:
                out[code] = old["tickers"][code]  # pertahankan data lama jika gagal sekali
        time.sleep(0.4)
    # Indeks volatilitas CBOE (VIX) untuk tab Psychology: sumber utama Cboe (resmi), cadangan Yahoo.
    vix, verr = fetch_vix()
    if not vix:
        vix = old.get("vix")
        errs["^VIX"] = verr
    # Indeks Harga Saham Gabungan (IHSG), simbol Yahoo ^JKSE, intraday 5 menit.
    ires, ierr = fetch(None, symbol="^JKSE")
    ihsg = parse(ires) if ires else None
    if not ihsg:
        ihsg = old.get("ihsg")
        errs["^JKSE"] = ierr or "tanpa data"
    payload = {"updated": datetime.now(WIB).isoformat(timespec="seconds"), "source": "Yahoo Finance (tertunda ±10 menit)",
               "ok": len(out) - sum(1 for c in errs if c in out), "errors": errs, "tickers": out}
    if vix:
        payload["vix"] = vix
    if ihsg:
        payload["ihsg"] = ihsg
        print("  IHSG", ihsg["price"], ihsg["pct"], len(ihsg["c"]), "titik")
    if vix:
        print("  VIX", vix["price"], vix["pct"], len(vix["c"]), "hari, per", vix["asof"])
    print(f"harga: {payload['ok']}/{len(codes)} berhasil", {k: v for k, v in list(errs.items())[:3]})
    for k, v in list(out.items())[:3]:
        print(" ", k, v["price"], v["pct"], len(v["c"]), "titik, per", v["asof"])
    if args.test is None and payload["ok"]:
        same = json.dumps([old.get("tickers"), old.get("vix"), old.get("ihsg")], sort_keys=True) == json.dumps([out, vix, ihsg], sort_keys=True)
        if not same:
            with open(OUT, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
