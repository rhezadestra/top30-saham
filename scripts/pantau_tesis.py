#!/usr/bin/env python3
"""Pantauan tesis: menandai tiap agenda di laporan riset "terjadi", "meleset", "perlu dicek", atau "belum". Tanpa token, tanpa jaringan.

Masukan
  data/riset/index.json        agenda (ix.e) dan pilar (ix.t) tiap laporan
  data/riset/pantau_ai.json    hasil pengecekan Claude (docs/pantau_tugas.md); selalu mengalahkan robot
  data/fundamental/angka.json  kuartal terakhir tiap emiten
  data/dokumen/KODE.json       dokumen IDX
  data/ksei/satu.json          periode kepemilikan terakhir
  data/stocknews.json          judul berita per saham
Keluaran: data/riset/pantau.json. Aturan lengkap: docs/pantau_tugas.md.

Robot hanya berani menulis "terjadi" bila buktinya data resmi (laporan keuangan atau laporan pemegang saham sudah terbit).
Berita yang mirip hanya dicatat sebagai "ada kabar", bukan bukti. "meleset" hanya boleh ditulis Claude dengan sumber.
Pakai: python3 scripts/pantau_tesis.py [--tanggal YYYY-MM-DD]
"""
import calendar
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
OUT = os.path.join(D, "riset", "pantau.json")
WIB = timezone(timedelta(hours=7))
BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BLE = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
IDX = "https://www.idx.co.id"
# kata yang terlalu umum untuk mencocokkan berita
UMUM = set("laporan keuangan kuartal semester tahun tahunan bulan bulanan saham emiten perusahaan mulai selesai target rencana kerja hingga sampai sejak pada untuk dari dengan setelah sebelum "
           "perkiraan asumsi akhir awal pertengahan sekitar berjalan beroperasi penuh periode batas masa baru lagi berikutnya kemungkinan keputusan persetujuan pembahasan realisasi hasil data harga nilai "
           "miliar triliun juta ribu persen desember januari februari maret april juni juli agustus september oktober november tahap ulang bisa akan sudah belum lewat dalam luar negeri kota nasional indonesia "
           "proyek kontrak produksi pasar dana utang pinjaman bank".split())
SINONIM = {"rups": "rups rupst rupslb", "rupslb": "rups rupslb", "buyback": "buyback", "rkab": "rkab", "dividen": "dividen", "msci": "msci", "ftse": "ftse", "lq45": "lq45", "obligasi": "obligasi", "sukuk": "sukuk",
           "smelter": "smelter", "akuisisi": "akuisisi caplok", "ipo": "ipo", "perdana": "ipo perdana", "rights": "rights hmetd", "divestasi": "divestasi"}


def muat(p, kosong=None):
    try:
        return json.load(open(os.path.join(D, p), encoding="utf-8"))
    except (OSError, ValueError):
        return kosong


def tg(s, en=False):
    y, m, d = s[:10].split("-")
    return f"{int(d)} {(BLE if en else BLN)[int(m) - 1]} {y}"


def ujung(e):
    """Hari terakhir jendela agenda: tanggal yang tertulis bila ada, selain itu akhir bulan."""
    y, m = map(int, e[3].split("-"))
    t = [(int(a), BLN.index(b) + 1, int(c) if c else None) for a, b, c in re.findall(r"(\d{1,2})\s*(" + "|".join(BLN) + r")[a-z]*(?:\s+(\d{4}))?", e[1] or "")]
    h = [a for a, b, c in t if b == m and (c is None or c == y) and 1 <= a <= 31]
    akhir = calendar.monthrange(y, m)[1]
    return date(y, m, min(max(h), akhir) if h else akhir)


def periode(n):
    """Periode laporan keuangan dari nama agenda, sebagai 'YYYY-MM' (bulan terakhir periode)."""
    if not re.search(r"laporan (keuangan|kuartal|semester|tahunan)|laba (kuartal|semester|9 bulan)|kinerja (kuartal|semester|tahunan)|\bFY ?20|\b[1-4]Q ?\d\d|\bQ[1-4]\b", n, re.I) or re.search(r"aktivitas|produksi|realisasi dana", n, re.I):
        return None
    y = re.findall(r"20\d\d", n)
    if not y:
        return None
    y = y[-1]
    for pola, b in ((r"kuartal IV|Q4|4Q", "12"), (r"kuartal III|Q3|3Q|9 bulan|9M", "09"), (r"semester I\b|kuartal II\b|Q2|2Q|1H", "06"), (r"kuartal I\b|Q1|1Q", "03"), (r"keuangan|tahunan|FY", "12")):
        if re.search(pola, n):
            return f"{y}-{b}"
    return None


def milik(n):
    return bool(re.search(r"(laporan|daftar).*(pemegang (efek|saham)|kepemilikan)|registrasi pemegang", n, re.I))


def kunci(n):
    """Kata penanda dari nama agenda: (kata kuat, kata biasa)."""
    kuat, biasa = set(), set()
    for w in re.findall(r"[A-Za-zÀ-ÿ0-9]+", n):
        k = w.lower()
        if k in SINONIM:
            kuat.add(k)
        elif len(w) >= 4 and k not in UMUM and not k.isdigit():
            (kuat if w[0].isupper() and not n.startswith(w) else biasa).add(k)
    return kuat, biasa


def cocok(q, j):
    kuat, biasa = q
    t = set(re.findall(r"[a-zà-ÿ0-9]+", j.lower()))
    a = [w for w in kuat if t & set(SINONIM.get(w, w).split())]
    b = [w for w in biasa if w in t]
    return len(a) >= 2 or (a and b) or len(b) >= 2


def berita(S, k, dari):
    """Judul berita satu saham sejak tanggal `dari`: [(tanggal, judul, media, url)], terbaru dulu. Tanpa label rekomendasi dan gerak saham."""
    o = []
    N = S.get("news") or []
    for lab, ix in (S.get("ev") or {}).get(k) or []:
        if lab in "NG":
            continue
        for i in ix:
            if i < len(N):
                t, m, j, u = N[i][:4]
                d = datetime.fromtimestamp(t * 60, WIB).date().isoformat()
                if d >= dari:
                    o.append((d, j, (S.get("media") or [])[m][0], "https://news.google.com/rss/articles/" + u[2:] if u.startswith("G:") else u))
    return sorted(o, reverse=True)


def main():
    kini = date.fromisoformat(sys.argv[sys.argv.index("--tanggal") + 1]) if "--tanggal" in sys.argv else datetime.now(WIB).date()
    R = (muat("riset/index.json") or {}).get("items") or []
    if not R:
        sys.exit("GAGAL: data/riset/index.json kosong")
    AI = muat("riset/pantau_ai.json") or {}
    L = muat("riset/pantau.json") or {}
    F = (muat("fundamental/angka.json") or {}).get("items") or {}
    P = ((muat("ksei/satu.json") or {}).get("P") or [""])[-1]
    S = muat("stocknews.json") or {}
    out, antre = {}, []
    for r in R:
        i, k, x = r["id"], r["kode"], r.get("ix") or {}
        lama = (L.get("r") or {}).get(i) or {}
        ai = (AI.get("e") or {}).get(i) or {}
        tes = (AI.get("tesis") or {}).get(i)
        q = (F.get(k) or {}).get("q") or lama.get("q") or ""
        o = {"k": k, "q0": lama.get("q0") or q, "q": q, "e": {}}
        dok = muat(f"dokumen/{k}.json") or {}
        lahir = (r.get("updated") or r["at"])[:10]
        for e in x.get("e") or []:
            n, w, a = e[0], e[1] or "", date.fromisoformat(e[2] + "-01")
            if n in ai:
                o["e"][n] = {z: v for z, v in ai[n].items() if z != "c"}
                if ai[n]["s"] == "cek" and (kini - date.fromisoformat(ai[n].get("c") or ai[n]["d"])).days >= 14:  # belum terbukti: dicek lagi sesudah dua pekan
                    antre.append({"id": i, "k": k, "j": "agenda", "n": n, "w": w, "p": e[4]})
                continue
            hasil = None
            if re.search(r"\(selesai|selesai, disetujui|sudah (terjadi|dibayar)", w, re.I):
                hasil = {"s": "ok", "d": min(ujung(e).isoformat(), lahir), "t": "Sudah tercatat selesai di laporan riset.", "te": "Already recorded as done in the research report."}
            p = periode(n)
            if not hasil and p and q >= p and o["q0"] < p:
                tw = {"03": "tw1", "06": "tw2", "09": "tw3", "12": "audit"}[p[5:]]
                g = next((z for z in dok.get("keu") or [] if str(z[0]) == p[:4] and z[1] == tw), None)
                hasil = {"s": "ok", "d": g[2] if g else kini.isoformat(), "t": "Laporan keuangan sudah terbit.", "te": "The financial report is out.",
                         "u": f"{IDX}/id/perusahaan-tercatat/laporan-keuangan-dan-tahunan" if g else f"https://www.tradingview.com/symbols/IDX-{k}/financials-overview/"}
            if not hasil and milik(n):
                b = (a - timedelta(days=1)).isoformat()[:7]
                g = next((z for z in reversed(dok.get("info") or []) if z[2] == "milik" and "Registrasi" in z[1] and z[0] >= a.isoformat() and z[0] <= (ujung(e) + timedelta(days=31)).isoformat()), None)
                if g:
                    hasil = {"s": "ok", "d": g[0], "t": "Laporan pemegang saham sudah terbit di IDX.", "te": "The shareholder report is out on IDX.", "u": f"{IDX}/id/perusahaan-tercatat/keterbukaan-informasi"}
                elif P[:7] >= b:
                    hasil = {"s": "ok", "d": P, "t": f"Data KSEI per {tg(P)} sudah masuk.", "te": f"KSEI data as of {tg(P, True)} is in.", "u": f"{IDX}/id/berita/pengumuman"}
            if hasil:
                o["e"][n] = hasil
                continue
            if a > kini:
                continue
            kb = next((z for z in berita(S, k, max(a.isoformat(), lahir)) if cocok(kunci(n), z[1])), None)
            lewat = ujung(e) < kini
            if lewat or kb:
                h = {"s": "cek" if lewat else "tunggu", "d": ujung(e).isoformat()}
                if kb:
                    h["b"] = [kb[0], kb[1], kb[2], kb[3]]
                o["e"][n] = h
            if lewat and e[4] != "Rendah":
                antre.append({"id": i, "k": k, "j": "agenda", "n": n, "w": w, "p": e[4], **({"b": kb[1]} if kb else {})})
        # hasil lama yang agendanya sudah diganti di laporan baru tetap disimpan sebagai rekam jejak
        ada = {e[0] for e in x.get("e") or []}
        h = dict(lama.get("h") or {})
        h.update({n: v for n, v in (lama.get("e") or {}).items() if n not in ada and v.get("s") in ("ok", "no")})
        if h:
            o["h"] = dict(sorted(h.items(), key=lambda z: z[1].get("d", ""))[-40:])
        if tes:
            o["t"] = tes
        if q and q > max(o["q0"], (tes or {}).get("q") or ""):
            antre.insert(0, {"id": i, "k": k, "j": "laporan", "q": q})
        out[i] = o
    antre.sort(key=lambda z: (z["j"] != "laporan", z.get("p") != "Tinggi"))
    d = {"updated": datetime.now(WIB).isoformat(timespec="seconds"), "r": out, "antre": antre}
    if {a: b for a, b in L.items() if a != "updated"} == {a: b for a, b in d.items() if a != "updated"}:
        print("tidak ada perubahan")
        return
    json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    n = {}
    for o in out.values():
        for v in o["e"].values():
            n[v["s"]] = n.get(v["s"], 0) + 1
    print("OK", n, "antre", len(antre), os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
