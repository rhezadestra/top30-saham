#!/usr/bin/env python3
"""Kabar pagi untuk watchlist: mencetak pesan pendek dari data yang sudah ada di repo. Tanpa jaringan, tanpa AI.

Pakai: python3 scripts/kabar_pagi.py --wl BBCA,ADRO [--riset] [--kini 2026-12-30T08:09]
--riset  watchlist belum tersimpan di kartu: pakai saham yang punya riset, dan beri tahu di baris terakhir.
Watchlist hanya diterima sebagai argumen dan TIDAK ditulis ke repo (repo ini publik).
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIB = timezone(timedelta(hours=7))
BLN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
HARI = "Senin Selasa Rabu Kamis Jumat Sabtu Minggu".split()
PUTUS = re.compile(r"\s+(hari ini|selasa|rabu|kamis|jumat|senin).*$", re.I)


def muat(p):
    try:
        return json.load(open(os.path.join(ROOT, "data", p), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def pendek(t, n=96):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n:
        return t
    a = t[:n]
    return a[:max(a.rfind(" "), n - 14)].rstrip(" ,:;-") + "…"


def main():
    A = sys.argv
    kini = datetime.fromisoformat(A[A.index("--kini") + 1]).replace(tzinfo=WIB) if "--kini" in A else datetime.now(WIB)
    W = [k for k in re.findall(r"[A-Z]{4}", (A[A.index("--wl") + 1] if "--wl" in A else "").upper())]
    R = muat("riset/index.json").get("items") or []
    if "--riset" in A or not W:
        W = [r["kode"] for r in R]
    S = set(W)
    h, bsk = kini.date().isoformat(), (kini.date() + timedelta(days=1)).isoformat()
    L = []

    # 1. agenda hari ini dan besok: saham watchlist dulu, lalu data ekonomi
    ag, ada, jd = [], set(), set()
    for x in muat("live.json").get("agenda") or []:
        if x.get("d") in (h, bsk) and x.get("k") in S:
            n = re.sub(r"^\s*" + x["k"] + r"\b[:,]?\s*", "", x.get("n") or "")
            q = (x["d"], x["k"], n.lower())
            if n and q not in ada:
                ada.add(q)
                jd |= {x["k"]} if x.get("j") in ("cum", "bayar") else set()
                ag.append((x["d"], {"cum": 0, "rups": 1}.get(x.get("j"), 2), x["k"], n))
    for d, _, k, n in sorted(ag)[:4]:
        L.append(f"{'Hari ini' if d == h else 'Besok'}, {k}: {pendek(n, 80)}")
    M = muat("macro_live.json")
    mk = [x["name"] for g in ("id", "global") for x in (M.get(g) or {}).get("calendar") or [] if x.get("date") == h]
    if mk:
        L.append("Rilis hari ini: " + ", ".join(mk[:3]))

    # 2. harga penutupan terakhir: gerak 3% ke atas
    H = muat("harga_harian.json")
    T = H.get("t") or []
    if T and (kini.date() - datetime.fromisoformat(T[-1]).date()).days <= 4:
        g = []
        for k in W:
            c = (H.get("items") or {}).get(k) or []
            if len(c) > 1 and c[-1] and c[-2]:
                p = (c[-1] / c[-2] - 1) * 100
                if abs(p) >= 3:
                    g.append((abs(p), f"{k} {'+' if p > 0 else '−'}{abs(p):.1f}%".replace(".", ",")))
        if g:
            d = datetime.fromisoformat(T[-1])
            L.append(f"Bergerak tajam {d.day} {BLN[d.month - 1]}: " + ", ".join(x for _, x in sorted(g, reverse=True)[:4]) + (f", dan {len(g) - 4} lainnya" if len(g) > 4 else ""))

    # 3. berita sejak penutupan bursa terakhir (label kinerja, aksi korporasi, regulasi)
    N = muat("stocknews.json")
    batas = kini.replace(hour=16, minute=0, second=0, microsecond=0) - timedelta(days=1)
    while batas.weekday() > 4:
        batas -= timedelta(days=1)
    br, lihat = [], set()
    for k in W:
        for lab, ix in (N.get("ev") or {}).get(k) or []:
            if lab not in "KAR":
                continue
            X = [N["news"][i] for i in ix if i < len(N["news"]) and batas.timestamp() <= N["news"][i][0] * 60 <= kini.timestamp()]
            if X:
                m = {x[1] for x in X}
                j = max(X, key=lambda x: x[0])
                if j[2] not in lihat and not (k in jd and re.search(r"dividen", j[2], re.I)):  # sudah disebut di agenda
                    lihat.add(j[2])
                    br.append((len(m), j[0], k, j[2], N["media"][j[1]][0]))
    sudah = set()
    for _, _, k, j, m in sorted(br, reverse=True):
        if k in sudah or len(sudah) > 3:  # satu berita per saham, paling banyak empat
            continue
        sudah.add(k)
        L.append(f"{k}: {pendek(j)} ({m})")

    # 4. perubahan pemilik, hanya pada hari data barunya masuk
    B = muat("beranda.json")
    if B.get("kup") and kini - datetime.fromisoformat(B["kup"]) < timedelta(hours=26):
        pm = [(x[1] == "catat", -x[2], k, x[3]) for k in W for x in ((B.get("own") or {}).get(k) or [])[:1]]
        for _, _, k, t in sorted(pm)[:2]:
            L.append(f"Pemilik {k}: {pendek(t)}")

    # 5. pantauan tesis: meleset atau baru jatuh tempo
    for i, o in (muat("riset/pantau.json").get("r") or {}).items():
        if o["k"] not in S:
            continue
        for n, v in o["e"].items():
            if v["s"] == "no" and v["d"] >= (kini.date() - timedelta(days=2)).isoformat():
                L.append(f"Riset {o['k']}: {pendek(n, 60)} meleset")
    for r in R:
        if r["kode"] in S:
            for e in (r.get("ix") or {}).get("e") or []:
                q = re.search(r"\b(\d{1,2}) (" + "|".join(BLN) + r")[a-z]* (\d{4})\b", e[1] or "")
                if q and f"{q[3]}-{BLN.index(q[2]) + 1:02d}-{int(q[1]):02d}" == h and e[2] == h[:7]:
                    L.append(f"Agenda riset hari ini, {r['kode']}: {pendek(e[0], 80)}")

    if not L:
        print("KOSONG")
        return
    print(f"Kabar pagi {HARI[kini.weekday()]}, {kini.day} {BLN[kini.month - 1]}")
    for x in L[:9]:
        print("- " + x)
    if "--riset" in A:
        print("Watchlist belum tersimpan di kartu, jadi ini memakai saham yang punya riset. Buka kartu Destranomic sekali supaya watchlist-mu terbaca.")


if __name__ == "__main__":
    main()
