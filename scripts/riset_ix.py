#!/usr/bin/env python3
"""Isi kunci "ix" di data/riset/index.json: ringkasan kecil tiap laporan untuk halaman Research (peta, tabel, agenda).

Semua nilai disalin dari laporan itu sendiri (skor, cover, infografis). Tidak ada angka baru.
Dipanggil otomatis oleh riset_export.py; bisa juga dijalankan sendiri: python3 scripts/riset_ix.py
Aplikasi tetap jalan tanpa kunci ini (laporan penuh dibaca satu per satu), hanya lebih lambat.
"""
import json
import os

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "riset")


def ix(r):
    g = {x.get("id"): x for x in r.get("infografis") or [] if isinstance(x, dict)}
    s = r.get("skor") or {}
    rk = g.get("ringkas") or {}
    h = (r.get("cover") or {}).get("harga") or {}
    return {
        "s": [s.get("redflag"), s.get("manajemen"), s.get("orangdalam")],
        "t": [[x["n"], x["s"]] for x in rk.get("status") or [] if x.get("n") and x.get("s")],
        "k": [[x.get("label", ""), x.get("nilai", ""), x.get("catatan", "")] for x in rk.get("kpi") or []],
        "e": [[x["n"], x.get("w", ""), x["a"], x["b"], x.get("y", "")] for x in (g.get("katalis") or {}).get("rows") or []
              if x.get("n") and x.get("a") and x.get("b")],
        "h": [h.get("nilai", ""), h.get("tanggal", "")],
    }


def main():
    p = os.path.join(DIR, "index.json")
    d = json.load(open(p, encoding="utf-8"))
    n = 0
    for it in d.get("items") or []:
        f = os.path.join(DIR, it["id"] + ".json")
        if not os.path.exists(f):
            continue
        v = ix(json.load(open(f, encoding="utf-8")))
        if it.get("ix") != v:
            it["ix"] = v
            n += 1
    if n:
        with open(p + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
        os.replace(p + ".tmp", p)
    print("ix diperbarui:", n)


if __name__ == "__main__":
    main()
