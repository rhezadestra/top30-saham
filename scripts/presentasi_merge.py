#!/usr/bin/env python3
"""Gabungkan hasil scripts/idx_presentasi_extract.js ke data/presentasi.json.
Pakai: python3 scripts/presentasi_merge.py --diff /tmp/pres_diff.txt --t0 <ms> [--out data/presentasi.json]
Baris diff: HDR|n|dari|sampai, lalu "M|KODE|tgl|T0|utama|lampiran" (materi) / "L|..." (laporan hasil), lalu END."""
import argparse, json, re, sys, datetime as dt

ap = argparse.ArgumentParser()
ap.add_argument("--diff", required=True); ap.add_argument("--t0", type=int, default=0); ap.add_argument("--out", default="data/presentasi.json")
a = ap.parse_args()
PDF = re.compile(r"^\d{6}/[\w\-.]+\.pdf$")
text = open(a.diff, encoding="utf-8").read()
if "\nEND" not in text or not text.lstrip().startswith("HDR|"): sys.exit("GAGAL: diff tidak lengkap (HDR/END hilang)")
lines = [l for l in text.split("\n") if l[:2] in ("M|", "L|")]
hdr = text.split("\n", 1)[0].split("|")
if len(lines) != int(hdr[1]): sys.exit("GAGAL: jumlah baris %d != HDR %s" % (len(lines), hdr[1]))
d = json.load(open(a.out, encoding="utf-8"))
now = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
cut = (now.date() - dt.timedelta(days=366)).isoformat()
mat, rep = d.setdefault("items", {}), d.setdefault("laporan", {})
new_m = new_l = 0
for l in lines:
    k, kode, tgl, ty, main, lamp = l.split("|")
    main, lamp = main.split(), lamp.split()
    if not re.fullmatch(r"[A-Z0-9]{4}", kode) or not all(PDF.match(x) for x in main + lamp) or not (main + lamp): continue
    if k == "M":
        row, tgt = [tgl, ty, lamp if lamp else main, main if lamp else []], mat
    else:
        row, tgt = [tgl, "L" + ty, main if main else lamp[:1], lamp if main else lamp[1:]], rep
    if row in tgt.setdefault(kode, []): continue
    tgt[kode].append(row)
    if k == "M": new_m += 1
    else: new_l += 1
for g in (mat, rep):
    for kode in list(g):
        g[kode] = sorted([r for r in g[kode] if r[0] >= cut], key=lambda r: r[0], reverse=True)
        if not g[kode]: del g[kode]
d["updated"] = now.date().isoformat(); d["checked_at"] = now.isoformat(timespec="seconds"); d["t0"] = a.t0
json.dump(d, open(a.out, "w", encoding="utf-8"), separators=(",", ":"))
print("OK baru: materi %d, laporan hasil %d | total emiten materi %d, laporan %d | updated %s" % (new_m, new_l, len(mat), len(rep), d["updated"]))
