#!/usr/bin/env python3
"""Harga penutupan harian ±45 hari bursa untuk grafik STOCKNEWS -> data/harga_harian.json (Yahoo Finance).
Hanya mengambil bila data belum memuat hari bursa terakhir (dicek lewat BBCA dan IHSG), jadi aman dijalankan berulang.
Kunci "fin" = angka bisnis ringkas tiap emiten untuk panel saham, dari data/fundamental/angka.json (TradingView), ditumpangkan di sini supaya ikut diunggah rutin:
  [kuartal terakhir, jumlah saham (juta), pendapatan 8 kuartal, laba bersih 8 kuartal, arus kas bebas 4 kuartal, 4 kuartal sebelumnya, utang, kas, modal, ROE %]; uang dalam Rp miliar."""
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


def fin():
    try:
        I = json.load(open(D("fundamental/angka.json"), encoding="utf-8"))["items"]
    except (OSError, ValueError, KeyError):
        return None
    m = lambda v: None if v is None else (round(v / 1e3) if abs(v) >= 1e5 else round(v / 1e3, 1))
    out = {}
    for k, x in sorted(I.items()):
        Q = x.get("Q") or {}
        r, n, f, u = (Q.get(c) or [] for c in "rnfd")
        t4 = lambda a: round(sum(a) / 1e3) if len(a) == 4 and None not in a else None
        if not x.get("s") and not r:
            continue
        out[k] = [x.get("q"), x.get("s"), [m(v) for v in r[-8:]], [m(v) for v in n[-8:]], t4(f[-4:]), t4(f[-8:-4]), m(u[-1]) if u else None, m(x.get("m")), m(x.get("k")), x.get("roe")]
    return out


def tulis(updated, T, items, F):
    J = lambda o: json.dumps(o, separators=(",", ":"))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"updated":"%s","source":"Yahoo Finance (penutupan harian)","t":%s,"items":{\n' % (updated, J(T)))
        f.write(",\n".join(J(k) + ":" + J(v) for k, v in sorted(items.items())))
        f.write("\n}" + (',"fin":{\n' + ",\n".join(J(k) + ":" + J(v) for k, v in F.items()) + "\n}" if F else "") + "}\n")


def main():
    K = [x["k"] for x in json.load(open(D("emiten.json"), encoding="utf-8"))["items"]]
    try:
        lama = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        lama = {}
    F = fin() or lama.get("fin")
    if lama.get("items") and F != lama.get("fin"):
        tulis(lama["updated"], lama["t"], lama["items"], F)
        print("angka bisnis diperbarui:", len(F), "emiten")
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
    tulis(datetime.now(WIB).isoformat(timespec="seconds"), T, {k: [v.get(d) for d in T] for k, v in ada.items()}, F)
    print(len(ada), "emiten,", T[0], "s/d", T[-1])


if __name__ == "__main__":
    main()
