#!/usr/bin/env python3
"""Simpan ringkasan AI ke data/ringkasan.json setelah diperiksa. Hanya menambah atau mengganti id yang dikirim; "merge" dan item lain tidak disentuh.

Masukan: daftar objek JSON
  {"id": "12 hex dari live.json",
   "points": ["2-4 kalimat"],
   "kenapa": "1-2 kalimat: kenapa penting dan siapa yang terdampak, hanya dari isi artikel",
   "kena": ["KODE", ...],                                  # emiten yang DISEBUT artikel terdampak, boleh kosong
   "nilai": {"rp": 929490000000, "apa": "nilai kontrak", "kode": "WEGE", "banding": "pendapatan"},   # boleh tidak ada
   "agenda": [{"d": "2027-01-15", "j": "bayar", "k": "BBRI", "n": "Dividen interim dibayar"}]}       # boleh kosong

Aplikasi sendiri yang menghitung nilai dibanding pendapatan atau laba 12 bulan, atau nilai pasar emiten; jangan menghitungnya di sini.
Pakai: python3 scripts/ringkasan_simpan.py --in /tmp/ringkas.json
"""
import argparse
import json
import os
import re
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import berita_inti as B  # noqa: E402
from update_live import WIB  # noqa: E402

SARAN = re.compile(r"layak (beli|dikoleksi|koleksi)|sebaiknya (beli|jual|hindari)|rekomendasi (beli|jual|buy|sell)|akumulasi beli|target harga (kami|saya)|saatnya (beli|jual|masuk)", re.I)
JENIS = {c for c, *_ in B.JENIS} | {"lain"}
BANDING = {"pendapatan", "laba", "pasar"}
bersih = lambda s: re.sub(r"\s+", " ", str(s or "")).strip().lstrip("-•– ").strip()


def periksa(x, topik, kode, hari):
    """Kembalikan (item, catatan). Bagian yang tidak lolos dibuang, bukan ditebak."""
    cat, it = [], {}
    P = [bersih(p) for p in x.get("points") or [] if bersih(p)]
    if not 2 <= len(P) <= 4:
        return None, ["points harus 2-4 kalimat"]
    if any(len(p) > 260 for p in P):
        cat.append("ada poin lebih dari 260 huruf")
    it["points"] = P
    k = bersih(x.get("kenapa"))
    if k and SARAN.search(k):
        cat.append("kenapa dibuang: berisi saran transaksi")
    elif k and 30 <= len(k) <= 320:
        it["kenapa"] = k
    elif k:
        cat.append("kenapa dibuang: panjang harus 30-320 huruf")
    kn = [c for c in dict.fromkeys(x.get("kena") or []) if c in kode][:8]
    if kn:
        it["kena"] = kn
    n = x.get("nilai")
    if isinstance(n, dict):
        rp, apa, kd = n.get("rp"), bersih(n.get("apa")), n.get("kode")
        if isinstance(rp, (int, float)) and not isinstance(rp, bool) and 1e8 <= rp <= 2e15 and 3 <= len(apa) <= 60 and kd in kode:
            it["nilai"] = {"rp": int(rp), "apa": apa, "kode": kd, "banding": n.get("banding") if n.get("banding") in BANDING else "pendapatan"}
        else:
            cat.append("nilai dibuang: rp, apa, atau kode tidak sah")
    A = []
    for g in x.get("agenda") or []:
        try:
            d = date.fromisoformat(g["d"])
        except (KeyError, TypeError, ValueError):
            cat.append("agenda dibuang: tanggal tidak sah")
            continue
        nm = bersih(g.get("n"))
        if hari - timedelta(days=1) <= d <= hari + timedelta(days=400) and 3 <= len(nm) <= 110:
            A.append({"d": d.isoformat(), "j": g.get("j") if g.get("j") in JENIS else "lain", "k": g["k"] if g.get("k") in kode else "", "n": nm})
        else:
            cat.append("agenda dibuang: di luar rentang atau tanpa nama")
    if A:
        it["agenda"] = A[:6]
    return it, cat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="masuk", required=True)
    a = ap.parse_args()
    now = datetime.now(WIB).replace(microsecond=0)
    live, R = B.load("live.json", {"topics": [], "agenda": []}), B.load("ringkasan.json", None)
    if R is None:
        sys.exit("data/ringkasan.json tidak terbaca; tidak ada yang ditulis")
    T = {t["id"]: t for t in live["topics"]}
    B.kenali([{"title": s["title"]} for t in live["topics"] for s in t["sources"]])
    kode, ok = B.pencocok().kode | B.KENAL, 0
    with open(a.masuk, encoding="utf-8") as f:
        masuk = json.load(f)
    for x in masuk if isinstance(masuk, list) else [masuk]:
        t = T.get(x.get("id"))
        if not t:
            print("LEWAT", x.get("id"), "tidak ada di live.json")
            continue
        it, cat = periksa(x, t, kode, now.date())
        for c in cat:
            print("CATATAN", x["id"], c)
        if not it:
            print("LEWAT", x["id"])
            continue
        R["items"][x["id"]] = {"title": t["title"], "at": now.isoformat(), "urls": [s["url"] for s in t["sources"]], **it}
        ok += 1
        print("SIMPAN", x["id"], t["title"][:70], "| kenapa" if "kenapa" in it else "", "| nilai" if "nilai" in it else "", "| agenda " + str(len(it.get("agenda", []))))
    if not ok:
        sys.exit("tidak ada ringkasan yang disimpan")
    R["updated"] = now.isoformat()
    tmp = B.D("ringkasan.json") + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    os.replace(tmp, B.D("ringkasan.json"))
    print("tersimpan", ok)


if __name__ == "__main__":
    main()
