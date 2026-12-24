#!/usr/bin/env python3
"""Pemeriksa mutu laporan riset (docs/riset_tugas.md). Pakai: python3 scripts/riset_mutu.py ID [ID ...]

Bila laporan sudah ada di repo (mode PERBARUI), versi lama menjadi pembanding: isi, subjudul, dan sumber tidak boleh berkurang.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import riset_angka  # noqa: E402
import riset_infografis as ri  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URUT = ["laporan", "kinerja", "redflag", "moat", "valuasi", "katalis", "manajemen", "debat", "pemula", "kepemilikan", "tesis", "angka", "harapan", "industri", "pantau"]
MIN = {"angka": 450, "harapan": 450, "industri": 350, "pantau": 400}
WAJIB = {"kinerja": ["Apa yang menggerakkan laba", "Janji vs kenyataan"], "moat": ["Bukti di angka"], "katalis": ["Tiga yang paling menentukan"], "manajemen": ["Rekam janji", "Ke mana uangnya pergi"],
         "pemula": ["Salah paham yang sering terjadi", "Kamus kecil"], "tesis": ["11.1", "11.2", "11.3", "11.4", "11.5"], "angka": ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6"],
         "harapan": ["13.1", "13.2", "13.3", "13.4", "13.5"], "industri": ["14.1", "14.2", "14.3", "14.4", "14.5"], "pantau": ["15.1", "15.2", "15.3", "15.4", "15.5"],
         "perubahan": ["Angka yang berubah", "Skor dan status", "Peristiwa penting", "Koreksi laporan lama"]}
ISIAN = re.compile(r"perlu dicermati|prospek (?:yang )?cerah|di tengah ketidakpastian|patut dicermati|layak dikoleksi|menarik untuk dikoleksi", re.I)
SARAN = re.compile(r"(?<!bukan )(?<!tanpa )(?<!tidak )\b(?:rekomendasi (?:kami|laporan ini)|kami (?:me)?rekomendasi\w*|sebaiknya (?:beli|jual|tahan)|target harga (?:kami|laporan ini))", re.I)
kata = lambda s: len(re.sub(r"\[\d+\]|[|#*-]", " ", s).split())
judul = lambda md: [re.sub(r"\W+", " ", h).strip().lower() for h in re.findall(r"(?m)^#{1,6}\s+(.*)$", md)]


def lama(i):
    for ref in ("FETCH_HEAD", "HEAD"):
        q = subprocess.run(["git", "show", f"{ref}:data/riset/{i}.json"], cwd=ROOT, capture_output=True, text=True)
        if q.returncode == 0:
            r = json.loads(q.stdout)
            # versi yang dibandingkan = versi terakhir sebelum tulisan ini
            return r
    return None


def periksa(r, o=None):
    e, w = [], []
    S = {s["id"]: s for s in r["sections"]}
    ids = [s["id"] for s in r["sections"]]
    if ids[:15] != URUT or (len(ids) > 15 and ids[15:] != ["perubahan"]):
        e.append(f"urutan bagian salah: {ids}")
    if r.get("updated") and "perubahan" not in S:
        e.append("mode PERBARUI wajib punya bagian perubahan")
    for k, s in S.items():
        md = s["md"]
        if not re.match(r"\s*(?:###[^\n]*\n+)?\s*\*\*Intinya:\*\*", md):
            e.append(f"{k}: belum dibuka dengan **Intinya:**")
        for h in WAJIB.get(k, []):
            if not any(h.lower() in x.lower() for x in re.findall(r"(?m)^#{1,6}\s+(.*)$", md)):
                e.append(f"{k}: subjudul \"{h}\" tidak ada")
        if kata(md) < MIN.get(k, 0):
            e.append(f"{k}: {kata(md)} kata, minimal {MIN[k]}")
        if ISIAN.search(md):
            e.append(f"{k}: kalimat pengisi \"{ISIAN.search(md).group()}\"")
        if SARAN.search(md):
            e.append(f"{k}: terbaca seperti saran: \"{SARAN.search(md).group()}\"")
        for t in re.findall(r"(?m)(?:^\|.*\n?)+", md):
            n = {len(q.strip().strip("|").split("|")) for q in t.strip().split("\n")}
            if len(n) > 1:
                e.append(f"{k}: jumlah kolom tabel tidak sama: {t[:70]!r}")
    # sumber
    ns = [x.get("n") for x in r["sumber"]]
    if ns != list(range(1, len(ns) + 1)):
        e.append("nomor sumber harus urut 1..n")
    teks = json.dumps([r["sections"], r["takeaways"], r.get("wawasan"), r["ringkas"]], ensure_ascii=False)
    C = {int(x) for g in re.findall(r"\[(\d{1,3}(?:\s*[,;]\s*\d{1,3})*)\](?!\()", teks) for x in re.findall(r"\d+", g)}
    if C - set(ns):
        e.append(f"nomor sumber tidak ada di daftar: {sorted(C - set(ns))}")
    if len(set(ns) - C) > 4:
        w.append(f"sumber tidak pernah dikutip: {sorted(set(ns) - C)}")
    if any(not str(x.get("url", "")).startswith("https://") for x in r["sumber"]):
        e.append("ada url sumber yang bukan https")
    # wawasan, takeaways, pembanding
    W = r.get("wawasan") or []
    if not 3 <= len(W) <= 5 or any(not str(x.get(k, "")).strip() for x in W for k in ("judul", "isi", "bukti", "salah")):
        e.append("wawasan harus 3-5 butir dengan judul, isi, bukti, salah")
    if any(len(x.get("judul", "")) > 100 for x in W):
        e.append("judul wawasan lebih dari 100 karakter")
    if any(not re.search(r"\[\d+\]|Asumsi", x.get("bukti", "")) for x in W):
        e.append("bukti wawasan tanpa sumber atau hitungan")
    if not 6 <= len(r["takeaways"]) <= 7:
        e.append("takeaways harus 6-7 butir")
    P = r.get("pembanding") or []
    if len(P) < 3 or any(not riset_angka.ambil(p) for p in P):
        e.append("pembanding harus berisi minimal 3 kode BEI yang ada datanya")
    if "5.6" not in r.get("model", ""):
        e.append("model harus Claude Opus 5.6")
    # tabel kunci
    baris = lambda k, pat: next((len(t.strip().split("\n")) - 2 for t in re.findall(r"(?m)(?:^\|.*\n?)+", S.get(k, {}).get("md", "")) if re.search(pat, t.split("\n")[0], re.I)), 0)
    for k, pat, n in (("kinerja", r"metrik", 8), ("redflag", r"temuan|kekhawatiran", 7), ("katalis", r"katalis", 8), ("harapan", r"penggerak", 4), ("harapan", r"keadaan", 3), ("pantau", r"indikator", 6), ("pantau", r"perkiraan", 5), ("industri", r"aturan", 2), ("tesis", r"pilar", 6)):
        if baris(k, pat) < n:
            e.append(f"{k}: tabel \"{pat}\" {baris(k, pat)} baris, minimal {n}")
    if S.get("debat") and len(re.findall(r"\*\*Bukti saat ini lebih mendukung:?\*\*", S["debat"]["md"])) < 5:
        e.append("debat: tiap topik perlu tanggapan dan **Bukti saat ini lebih mendukung:**")
    # harga di cover harus cocok dengan data pasar terakhir
    x = riset_angka.ambil(r["kode"]) or {}
    m = re.search(r"[\d.]+", str(((r.get("cover") or {}).get("harga") or {}).get("nilai", "")))
    if m and x.get("close") and abs(float(m.group().replace(".", "")) / x["close"] - 1) > .06:
        e.append(f"harga di cover {m.group()} jauh dari harga pasar terakhir {x['close']:.0f}")
    m = re.search(r"([\d]+(?:,\d+)?)x", str(((r.get("cover") or {}).get("valuasi") or {}).get("pe", "")))
    if m and x.get("price_earnings_ttm") and abs(float(m.group(1).replace(",", ".")) / x["price_earnings_ttm"] - 1) > .25:
        w.append(f"P/E di cover {m.group(1)}x berbeda jauh dari data {x['price_earnings_ttm']:.1f}x; pastikan ada penjelasannya")
    # tidak boleh berkurang dari versi lama
    if o:
        for s in o["sections"]:
            if s["id"] == "perubahan":
                continue
            a, b = kata(s["md"]), kata(S.get(s["id"], {}).get("md", ""))
            if b < a * .97:
                e.append(f"{s['id']}: isi berkurang dari {a} menjadi {b} kata")
            h = set(judul(S.get(s["id"], {}).get("md", "")))
            for j in judul(s["md"]):
                if j not in h:
                    w.append(f"{s['id']}: subjudul lama \"{j}\" tidak ada lagi; pastikan isinya tetap ada")
        if len(r["sumber"]) < len(o["sumber"]):
            e.append(f"sumber berkurang dari {len(o['sumber'])} menjadi {len(r['sumber'])}")
        ta, tb = (sum(kata(s["md"]) for s in q["sections"]) for q in (o, r))
        if len(o["sections"]) < 15 and tb < ta * 1.35:
            e.append(f"total {ta} -> {tb} kata; bagian baru seharusnya menambah minimal 35%")
    G = {g["id"] for g in r.get("infografis") or []}
    for g in ("ringkas", "alur", "tahunan", "kuartalan", "harga", "sens"):
        if g not in G:
            (w if g in ("tahunan", "kuartalan", "harga") else e).append(f"grafik {g} tidak ada (jalankan riset_infografis.py derive)")
    return e + ri.check(r), w


if __name__ == "__main__":
    buruk = 0
    for i in sys.argv[1:]:
        r = json.load(open(os.path.join(ROOT, "data", "riset", i + ".json"), encoding="utf-8"))
        o = lama(i)
        if o and o.get("updated") == r.get("updated") and o.get("sections") == r.get("sections"):
            o = None
        e, w = periksa(r, o)
        print(i, "LULUS" if not e else "BELUM LULUS", "|", sum(kata(s["md"]) for s in r["sections"]), "kata" + (f" (lama {sum(kata(s['md']) for s in o['sections'])})" if o else ""), "|", len(r["sumber"]), "sumber |", len(r.get("infografis") or []), "grafik")
        for x in e:
            print("  - HARUS:", x)
        for x in w:
            print("  - cek:", x)
        buruk += bool(e)
    sys.exit(1 if buruk else 0)
