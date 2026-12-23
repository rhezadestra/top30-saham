#!/usr/bin/env python3
"""Validasi dan tulis data cuitan Orbit Pasar (data/sosmed/cuitan.json).

Masukan (--in): berkas JSON berisi daftar cuitan yang sudah dinilai, tiap item:
  id (string angka, ID cuitan X), url, topic, region ("Indonesia"|"Global"), emotion, tone (-1|0|1),
  summary (ringkasan buatan sendiri, bukan salinan, bahasa Indonesia), summary_en (ringkasan yang sama dalam bahasa Inggris), likes, reposts, replies, akun (boleh kosong/tidak ada).
Skrip mengisi posted (tanggal WIB dari ID cuitan, bukan dari tebakan), captured (hari ini), membuang duplikat,
cuitan di luar jendela 7 hari (hari ini dan 6 hari sebelumnya), dan membatasi 12 cuitan per tema (interaksi tertinggi).
Bila hasil tidak lolos pemeriksaan, berkas lama tidak diubah dan skrip keluar dengan kode 1.

Mode cepat (--gabung): masukan hanya cuitan hari ini dan kemarin. Cuitan lama yang masih di dalam jendela 7 hari
dipertahankan beserta tanggal pengambilannya (captured); cuitan dengan ID yang sama diganti angka barunya. Tiap tema
menyisakan sampai 4 tempat untuk cuitan yang belum tersimpan, sisanya diisi interaksi tertinggi.

Pakai: python3 scripts/sosmed_build.py --in /tmp/judged.json [--gabung] [--dry]
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "sosmed", "cuitan.json")
WIB = timezone(timedelta(hours=7))
TOPICS = {
    "Jual asing & panik": "Indonesia",
    "Rupiah & arus modal": "Indonesia",
    "Rebound & beli murah": "Indonesia",
    "Gelembung AI": "Global",
    "Fed & suku bunga": "Global",
    "Geopolitik & minyak": "Global",
    "Komoditas strategis": ("Indonesia", "Global"),  # batu bara, nikel, sawit, emas, tembaga
}
PER_TOPIC = 12
NEW_SLOTS = 4  # mode --gabung: tempat per tema untuk cuitan yang belum tersimpan
MIN_TOPICS = 4


def snowflake_date(i):
    ms = (int(i) >> 22) + 1288834974657
    return datetime.fromtimestamp(ms / 1000, WIB).strftime("%Y-%m-%d")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--gabung", action="store_true")
    a = ap.parse_args()
    raw = json.load(open(a.src, encoding="utf-8"))
    today = datetime.now(WIB).date()
    lo = (today - timedelta(days=6)).strftime("%Y-%m-%d")
    hi = today.strftime("%Y-%m-%d")
    seen, rows, drop = set(), [], []
    for p in raw:
        pid = str(p.get("id", ""))
        why = None
        if not re.fullmatch(r"\d{15,20}", pid):
            why = "id bukan angka ID cuitan"
        elif pid in seen:
            why = "duplikat"
        elif p.get("topic") not in TOPICS:
            why = "tema tidak dikenal"
        elif p.get("region") not in ((TOPICS[p["topic"]],) if isinstance(TOPICS[p["topic"]], str) else TOPICS[p["topic"]]):
            why = "wilayah tidak cocok dengan tema"
        elif p.get("tone") not in (-1, 0, 1):
            why = "nada harus -1, 0, atau 1"
        elif not str(p.get("summary", "")).strip() or not str(p.get("summary_en", "")).strip() or not str(p.get("emotion", "")).strip():
            why = "ringkasan (summary / summary_en) atau emosi kosong"
        elif not re.fullmatch(rf"https://x\.com/[A-Za-z0-9_]+/status/{pid}|https://x\.com/i/status/{pid}", str(p.get("url", ""))):
            why = "url tidak cocok dengan id"
        elif not all(isinstance(p.get(k), int) and p[k] >= 0 for k in ("likes", "reposts", "replies")):
            why = "angka interaksi tidak valid"
        if why is None:
            d = snowflake_date(pid)
            if not (lo <= d <= hi):
                why = f"tanggal {d} di luar jendela 7 hari {lo}..{hi}"
        if why:
            drop.append((pid, why))
            continue
        seen.add(pid)
        q = {k: p[k] for k in ("id", "url", "topic", "region", "emotion", "tone", "summary", "summary_en")}
        q.update(posted=d, likes=p["likes"], reposts=p["reposts"], replies=p["replies"], captured=hi)
        if str(p.get("akun") or "").strip():
            q["akun"] = str(p["akun"]).strip()
        rows.append(q)
    eng = lambda r: r["likes"] + r["reposts"] + r["replies"]
    old_ids = set()
    if a.gabung:
        if not rows:
            print("GAGAL: tidak ada cuitan baru yang lolos; berkas lama tidak diubah", file=sys.stderr)
            return 1
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
        old_ids = {r["id"] for r in old}
        print("baru:", sum(1 for r in rows if r["id"] not in old_ids), "diperbarui angkanya:", sum(1 for r in rows if r["id"] in old_ids),
              "lewat 7 hari:", sum(1 for r in old if r["posted"] < lo))
        rows += [r for r in old if r["id"] not in seen and lo <= r["posted"] <= hi]
    final = []
    for t in TOPICS:
        mine = sorted([r for r in rows if r["topic"] == t], key=eng, reverse=True)
        fresh = [r for r in mine if r["id"] not in old_ids][:NEW_SLOTS] if a.gabung else []
        keep = fresh + [r for r in mine if r not in fresh][:PER_TOPIC - len(fresh)]
        final += sorted(keep, key=eng, reverse=True)
    got = {r["topic"] for r in final}
    for pid, why in drop:
        print("dibuang", pid, why, file=sys.stderr)
    if len(got) < MIN_TOPICS:
        print(f"GAGAL: hanya {len(got)} tema berisi cuitan (minimal {MIN_TOPICS}); berkas lama tidak diubah", file=sys.stderr)
        return 1
    print({t: sum(1 for r in final if r["topic"] == t) for t in TOPICS}, "total", len(final))
    if not a.dry:
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(final, f, ensure_ascii=False, indent=1)
            f.write("\n")
        # Waktu pembaruan (WIB) untuk kartu "Data terakhir diperbarui" di halaman.
        meta_path = os.path.join(os.path.dirname(OUT), "meta.json")
        try:
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
        except (OSError, ValueError):
            meta = {}
        meta["cuitan_updated"] = datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
