#!/usr/bin/env python3
"""IDX Fear & Greed Index: hitung sub-indeks, komposit, dan zona dari skor indikator.

Pemakaian: python3 scripts/fng_compute.py [data/fng.json]

Skrip ini membaca skor tiap indikator (yang ditetapkan analis sesuai aturan), lalu:
- sub-indeks = rata-rata skor indikator yang tersedia (score bukan null) di kelompoknya,
- komposit = 0,45 x Asing + 0,30 x Domestik + 0,25 x Ritel&Kripto,
- zona untuk tiap indikator, sub-indeks, dan komposit,
- validasi: setiap indikator bertanggal, bersumber, dan ber-URL https,
- riwayat ("history"): satu titik per tanggal data berisi skor komposit, sub-indeks, dan tiap
  indikator. Titik lama dipertahankan (diambil dari file ini atau dari versi terakhir di git).
Hasil ditulis kembali ke file yang sama.
"""
import json
import os
import re
import subprocess
import sys

ZONES = [(0, 19, "Ketakutan Ekstrem"), (20, 39, "Takut"), (40, 59, "Netral"), (60, 79, "Serakah"), (80, 100, "Serakah Ekstrem")]
WEIGHTS = {"asing": 0.45, "domestik": 0.30, "ritel_kripto": 0.25}


def zone(score):
    s = round(score)
    for lo, hi, name in ZONES:
        if lo <= s <= hi:
            return name
    raise ValueError(f"skor di luar 0-100: {score}")


def past(path, d):
    """Riwayat edisi sebelumnya: gabungan dari file kerja dan versi terakhir di git."""
    old = {}
    try:
        folder, name = os.path.split(os.path.abspath(path))
        out = subprocess.run(["git", "show", "HEAD:./" + name], cwd=folder, capture_output=True, text=True, timeout=20)
        old = json.loads(out.stdout) if out.returncode == 0 else {}
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    pts = {}
    for src in (old.get("history") or [], d.get("history") or []):
        for h in src:
            if isinstance(h, dict) and h.get("d") and h.get("i"):
                pts[h["d"]] = h
    return pts


def main(path):
    d = json.load(open(path, encoding="utf-8"))
    errors = []
    subs = {}
    for g in d["groups"]:
        vals = []
        for ind in g["indicators"]:
            sc = ind.get("score")
            if sc is None:
                ind["zone"] = None
                if (ind.get("value") or "").strip() == "":
                    ind["value"] = "data belum tersedia"
                continue
            if not (0 <= sc <= 100):
                errors.append(f"{ind['name']}: skor {sc} di luar 0-100")
                continue
            ind["zone"] = zone(sc)
            vals.append(sc)
            for k in ("value", "source", "url", "data_date", "reading", "rule"):
                if not ind.get(k):
                    errors.append(f"{ind['name']}: kolom '{k}' kosong")
            if ind.get("url") and not ind["url"].startswith("https://"):
                errors.append(f"{ind['name']}: url harus https")
            if ind.get("data_date") and not re.match(r"^\d{4}-\d{2}-\d{2}$", ind["data_date"]):
                errors.append(f"{ind['name']}: data_date harus YYYY-MM-DD")
        if not vals:
            errors.append(f"kelompok {g['key']}: tidak ada indikator bernilai")
            continue
        raw = sum(vals) / len(vals)
        g["score_raw"] = round(raw, 2)
        g["score"] = round(raw)
        g["zone"] = zone(raw)
        g["n_used"] = len(vals)
        subs[g["key"]] = raw
    if set(subs) != set(WEIGHTS):
        errors.append(f"kelompok tidak lengkap: {sorted(subs)}")
    if errors:
        print("GAGAL:\n- " + "\n- ".join(errors))
        sys.exit(1)
    comp = sum(WEIGHTS[k] * subs[k] for k in WEIGHTS)
    d["weights"] = WEIGHTS
    d["composite"] = {"score": round(comp), "score_raw": round(comp, 2), "zone": zone(comp)}
    if len(d.get("insight", [])) != 3:
        print("GAGAL: insight harus tepat 3 poin")
        sys.exit(1)
    pts = past(path, d)
    pts[d["as_of"]] = {
        "d": d["as_of"], "s": round(comp, 2), "g": {k: round(v, 2) for k, v in subs.items()},
        "i": {ind["name"]: ind["score"] for g in d["groups"] for ind in g["indicators"] if ind.get("score") is not None},
    }
    d["history"] = [pts[k] for k in sorted(pts)][-60:]
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK komposit {comp:.2f} -> {round(comp)} ({d['composite']['zone']}); " +
          ", ".join(f"{k} {subs[k]:.2f}" for k in WEIGHTS))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/fng.json")
