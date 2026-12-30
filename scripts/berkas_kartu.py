#!/usr/bin/env python3
"""Daftar berkas data yang ditulis robot dan ditampilkan kartu Destranomic.

Mencetak satu baris JSON siap pakai untuk argumen `files` publish_files. Berkas yang tidak ada atau rusak dilewati dan
ditulis di stderr. index.html, cuitan, dan laporan riset sengaja tidak ada di sini: dipasang tugasnya masing-masing.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BERKAS = """harga live articles stocknews ringkasan harga_harian harga_mingguan fng mcap emiten alias_emiten beranda macro_live macro_global
komoditas peta web indeks fundamental/angka fundamental/shen riset/index riset/pantau sosmed/pasar""".split()

o = []
for b in BERKAS:
    p = os.path.join(ROOT, "data", b + ".json")
    if not os.path.exists(p):
        continue
    try:
        json.load(open(p, encoding="utf-8"))
        o.append({"as": f"data/{b}.json", "path": p})
    except ValueError as e:
        print("RUSAK, dilewati:", b, e, file=sys.stderr)
print(json.dumps(o))
h = json.load(open(os.path.join(ROOT, "data", "harga.json"), encoding="utf-8"))
print("IHSG", h["ihsg"]["price"], "pukul", h["ihsg"].get("asof") or h["updated"], file=sys.stderr)
