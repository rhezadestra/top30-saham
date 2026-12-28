#!/usr/bin/env python3
"""Ubah hasil scripts/idx_dokumen_extract.js menjadi data/dokumen/KODE.json (satu berkas per emiten).
Pakai: python3 scripts/dokumen_merge.py --in <berkas halaman 1> [<halaman 2> ...] [--t0 <ms>]    |  --ulang (kelompokkan ulang berkas yang ada)
Pengelompokan hanya memakai judul pengumuman; yang tidak jelas masuk "lain"."""
import argparse, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "dokumen")
# (kelompok, pola) - urutan menentukan: yang cocok pertama dipakai.
ATURAN = [
    ("bursa", r"^penjelasan atas (permintaan|volatilitas|pemberitaan|pengumuman)"),
    ("pubex", r"public expose"),
    ("milik", r"registrasi pemegang efek|perubahan kepemilikan|pengalihan saham pemegang|pengendali(an)? (perseroan|baru|atas)|dalam pengendalian|tender wajib|mandatory tender|tentang pengambilalihan$"),
    ("dividen", r"dividen"),
    ("lapkeu", r"laporan keuangan|realisasi proyeksi keuangan|(hasil|capaian|pencapaian|penyampaian|pertahankan).*(kinerja|produksi)|^hasil (kinerja|[1-4]q)|^kinerja (fy|operasional)|pendapatan usaha|laba (bersih|ptba)|pra-?penjualan|marketing sales|pertumbuhan ebitda|^capaian "),
    ("tahunan", r"laporan (tahunan|keberlanjutan)"),
    ("transaksi", r"transaksi ?(-|–)? ?(transaksi )?(afiliasi|material)|(perubahan|penambahan) kegiatan usaha|pern?yertaan modal"),
    ("utang", r"\brupo\b|\brupsu\b|pemegang (obligasi|sukuk)|obligasi|sukuk|pemeringkatan|pelunasan efek|efek bersifat utang|fasilitas (kredit|pinjaman|pembiayaan)|perjanjian (kredit|fasilitas)|jaminan perusahaan|corporate guarantee|pembayaran utang|pinjaman"),
    ("aksi", r"buy ?back|pembelian kembali|hmetd|hak memesan|stock split|saham tambahan|(penambahan|pengurangan|peningkatan) modal|prospektus|penawaran umum|aksi korporasi|penggunaan dana|dematerialisasi|penggabungan usaha|saham hasil pembelian"),
    ("rups", r"\brups(t|lb|t & rupslb)?\b|rapat umum"),
    ("urus", r"pengurus|direksi|direktur|komisaris|komite|corporate secretary|internal audit|sekretaris perusahaan"),
    ("transaksi", r"akuisisi|divestasi|pengambilalihan|(jual beli|pembelian|penjualan).*(saham|aset|perusahaan)|penyertaan|anak (perusahaan|usaha)|patungan|pendirian|kontrak|perjanjian|likuidasi|kerja sama"),
]
ATURAN = [(k, re.compile(p)) for k, p in ATURAN]
# Surat rutin: tetap ada di tab Keterbukaan, tidak tampil di tab Penting.
RUTIN = re.compile(r"registrasi pemegang efek|bukti iklan|^rencana penyampaian laporan keuangan|^laporan (realisasi )?bulanan|alamat/nomor|newsletter|komite|internal audit|corporate secretary|saham hilang|"
                   r"^laporan penggunaan dana|(pemanggilan|panggilan|pemberitahuan|pengumuman|perubahan jadwal).*(rups|rapat umum|rupo)|^rencana penyelenggaraan public expose|pemenuhan kewajiban public expose|"
                   r"anggaran dasar|pinjam pakai|pencatatan saham tambahan")
LAIN_RUTIN = re.compile(r"siaran pers|jalin kerja sama")


def kelompok(j):
    s = re.sub(r"\((koreksi|publish)\)", "", j.lower()); s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^(keterbukaan )?informasi atau fakta material lainnya ?-? ?", "", s) or s
    k = next((k for k, p in ATURAN if p.search(s)), "lain")
    return k, 0 if RUTIN.search(s) or (k in ("lain", "transaksi") and LAIN_RUTIN.search(s)) else 1


def baca(f):
    """Satu halaman hasil: teks di antara <<< dan >>>; berkas boleh JSON keluaran tool atau teks biasa."""
    t = open(f, encoding="utf-8").read()
    if t.lstrip().startswith("["): t = "\n".join(x.get("text", "") for x in json.loads(t))
    m = re.search(r"<<<(.*?)>>>", t, re.S)
    if not m: sys.exit("GAGAL: penanda halaman hilang di " + f)
    return m[1]


def tulis(kode, d):
    os.makedirs(OUT, exist_ok=True)
    json.dump(d, open(os.path.join(OUT, kode + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--in", dest="src", nargs="+"); ap.add_argument("--t0", type=int, default=0); ap.add_argument("--ulang", action="store_true"); a = ap.parse_args()
    if a.ulang:
        for f in sorted(glob.glob(OUT + "/*.json")):
            d = json.load(open(f, encoding="utf-8"))
            for r in d["info"]: r[2], r[3] = kelompok(r[1])
            tulis(d["kode"], d)
        return print("OK dikelompokkan ulang")
    t = "".join(baca(f) for f in a.src); m = re.search(r"^HDR¦(\d+)¦([A-Z0-9 ]+)¦(\d{4}-\d\d-\d\d)\n(.*?)\nEND", t, re.S)
    if not m: sys.exit("GAGAL: masukan tidak lengkap (HDR/END hilang)")
    L = [x.split("¦") for x in m[4].split("\n") if x[:2] in ("A¦", "F¦", "R¦")]
    if len(L) != int(m[1]): sys.exit("GAGAL: jumlah baris %d != HDR %s" % (len(L), m[1]))
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))); okA = re.compile(r"^\d{6}/[^\s\"<>]+\.pdf$", re.I); okF = re.compile(r"^(ListedCompanies|NewsAndAnnouncement)/[^\s\"<>]+\.(pdf|xlsx)$", re.I)
    for kode in m[2].split():
        if not re.fullmatch(r"[A-Z0-9]{4}", kode): sys.exit("GAGAL: kode " + kode)
        info, lap = [], {"F": {}, "R": {}}
        for r in L:
            if r[1] != kode: continue
            if r[0] == "A":
                u, x = r[4].split(), r[5].split()
                if not all(okA.match(p) for p in u + x): sys.exit("GAGAL: tautan pengumuman tidak sah " + kode)
                k, p = kelompok(r[3]); info.append([r[2], r[3], k, p, u, x])
            else:
                f = []
                for e in r[6].split():
                    c = e.split("|"); u = c[0][1:] if e[0] == "@" else r[5] + c[0]
                    if not okF.match(u): sys.exit("GAGAL: tautan laporan tidak sah " + kode)
                    f.append([c[1], int(c[2]), u] if e[0] == "@" else [c[0], int(c[1])])
                g = lap[r[0]].setdefault((int(r[2]), r[3]), {"d": r[4], "dir": r[5], "f": []}); g["f"] += [x if g["dir"] == r[5] or len(x) == 3 else [x[0], x[1], r[5] + x[0]] for x in f]; g["d"] = max(g["d"], r[4])
        if not info and not lap["F"]: sys.exit("GAGAL: tidak ada data untuk " + kode)
        info.sort(key=lambda r: r[0], reverse=True); URUT = {"audit": 4, "tw3": 3, "tw2": 2, "tw1": 1}
        rapi = lambda g: [[y, p, v["d"], v["dir"], v["f"]] for (y, p), v in sorted(g.items(), key=lambda e: (e[0][0], URUT[e[0][1]]), reverse=True)]
        tulis(kode, {"kode": kode, "t0": a.t0, "updated": m[3], "checked_at": now.isoformat(timespec="seconds"), "sumber": "IDX GetAnnouncement + GetFinancialReport", "info": info, "keu": rapi(lap["F"]), "thn": rapi(lap["R"])})
        # Samakan juga data public expose yang dipakai halaman lain.
        pf = os.path.join(ROOT, "data", "presentasi.json")
        if os.path.exists(pf):
            P = json.load(open(pf, encoding="utf-8")); M, H = [], []
            for tgl, j, _, _, u, x in info:
                if not (u or x) or not all(re.fullmatch(r"\d{6}/[\w\-.]+\.pdf", z) for z in u + x): continue
                ty = ("I" if re.search("insidentil", j, re.I) else "T") + ("1" if "KOREKSI" in j.upper() else "0")
                if re.search("materi public expose", j, re.I): M.append([tgl, ty, x or u, u if x else []])
                elif re.search("laporan hasil public expose", j, re.I): H.append([tgl, "L" + ty, u or x[:1], x if u else x[1:]])
            for key, v in (("items", M), ("laporan", H)):
                if v: P.setdefault(key, {})[kode] = v
            json.dump(P, open(pf, "w", encoding="utf-8"), separators=(",", ":"))
        print("OK %s: %d keterbukaan (%d penting), %d laporan keuangan, %d laporan tahunan" % (kode, len(info), sum(r[3] for r in info), len(lap["F"]), len(lap["R"])))


if __name__ == "__main__":
    main()
