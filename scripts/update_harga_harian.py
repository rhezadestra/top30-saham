#!/usr/bin/env python3
"""Harga penutupan harian ±45 hari bursa untuk grafik STOCKNEWS -> data/harga_harian.json (Yahoo Finance).
Hanya mengambil bila data belum memuat hari bursa terakhir (dicek lewat BBCA dan IHSG), jadi aman dijalankan berulang."""
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

WIB = timezone(timedelta(hours=7))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, "data", f)
OUT, N = D("harga_harian.json"), 45


def ambil(k):
    s = "%5EJKSE" if k == "IHSG" else k + ".JK"
    for n in range(3):
        for h in ("query1", "query2"):
            try:
                q = urllib.request.Request(f"https://{h}.finance.yahoo.com/v8/finance/chart/{s}?interval=1d&range=4mo", headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(q, timeout=20) as f:
                    r = json.load(f)["chart"]["result"][0]
                c = r["indicators"]["quote"][0].get("close") or []
                now = datetime.now(WIB)
                out = {}
                for t, x in zip(r.get("timestamp") or [], c):
                    d = datetime.fromtimestamp(t, WIB)
                    if x is None or (d.date() == now.date() and now.hour * 60 + now.minute < 16 * 60 + 20):
                        continue                          # hari ini belum tutup
                    out[d.strftime("%Y-%m-%d")] = round(x) if x >= 100 else round(x, 2)
                return k, out
            except Exception:  # noqa: BLE001
                time.sleep(0.6 + n)
    return k, {}


def main():
    K = [x["k"] for x in json.load(open(D("emiten.json"), encoding="utf-8"))["items"]]
    try:
        lama = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        lama = {}
    acuan = {}
    for k in ("IHSG", "BBCA"):
        acuan.update(ambil(k)[1])
    if not acuan:
        sys.exit("Yahoo tidak menjawab; data lama dipertahankan")
    if lama.get("t") and lama["t"][-1] >= max(acuan):
        return print("sudah terbaru:", lama["t"][-1])
    with ThreadPoolExecutor(6) as ex:
        H = dict(ex.map(ambil, ["IHSG"] + K))
    ada = {k: v for k, v in H.items() if v}
    if len(ada) < 0.7 * len(K):
        sys.exit(f"hanya {len(ada)} emiten terbaca; data lama dipertahankan")
    T = sorted({d for v in ada.values() for d in v if d in acuan})[-N:]
    J = lambda o: json.dumps(o, separators=(",", ":"))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"updated":"%s","source":"Yahoo Finance (penutupan harian)","t":%s,"items":{\n' % (datetime.now(WIB).isoformat(timespec="seconds"), J(T)))
        f.write(",\n".join(J(k) + ":" + J([v.get(d) for d in T]) for k, v in sorted(ada.items())) + "\n}}\n")
    print(len(ada), "emiten,", T[0], "s/d", T[-1])


if __name__ == "__main__":
    main()
