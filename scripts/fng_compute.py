#!/usr/bin/env python3
"""Indonesia Macro Fear & Greed: hitung skor dari data nyata lalu tulis data/fng.json. Tanpa token, tanpa jaringan.

Masukan
  data/fng/harian.json   seri harian (robot GitHub): kurs, ust, dxy, vix, hy, sbn10, sbn, srbi, kripto
  data/fng/riwayat.json  riwayat JISDOR harian, CDS dan yield SBN mingguan
  data/fng/manual.json   net asing saham (BEI), CDS terbaru, IIF, konteks, peristiwa (tugas Senin/Kamis)
  data/macro_live.json   cadangan devisa, ekonomi riil, suku bunga, agenda (tugas makro harian)
Keluaran: data/fng.json. Aturan lengkap: docs/fng_spec.md.

Skor 0-100 (0 = takut, 100 = serakah). Dua cara menghitung:
  riwayat  setengah dari posisi sekarang terhadap 3 tahun terakhir + setengah dari arah perubahan (3 bulan; VIX 1 bulan)
  skala    arus dana dan cadangan devisa: garis lurus antar titik patokan yang tertulis, 0 = netral
Semua indikator dihitung sebagai fungsi tanggal dan hanya memakai data yang sudah terbit pada tanggal itu, jadi riwayat
bisa dihitung mundur tanpa mengintip masa depan. Indikator tanpa data yang cukup baru keluar dari rata-rata.
Pakai: python3 scripts/fng_compute.py [--uji]
"""
import bisect
import json
import math
import os
import statistics
import sys
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
OUT = os.path.join(D, "fng.json")
WIB = timezone(timedelta(hours=7))
ZONES = [(0, 19, "Ketakutan Ekstrem"), (20, 39, "Takut"), (40, 59, "Netral"), (60, 79, "Serakah"), (80, 100, "Serakah Ekstrem")]
GRUP = [("global", "Global", "Global", 40), ("arus", "Dana asing", "Foreign money", 20), ("indonesia", "Indonesia", "Indonesia", 40)]

# Titik patokan (nilai, skor). Di antaranya garis lurus; di luar ujung memakai skor ujung.
SK = {
    "iif": [(-40, 4), (-25, 15), (-10, 35), (0, 50), (10, 62), (25, 80), (40, 95)],
    "sbn": [(-30, 5), (-15, 20), (-5, 39), (0, 50), (5, 60), (15, 78), (30, 95)],
    "srbi": [(-40, 5), (-20, 20), (-5, 42), (0, 50), (10, 62), (30, 82), (60, 95)],
    "saham": [(-30, 4), (-15, 18), (-5, 37), (0, 50), (5, 63), (15, 82), (30, 95)],
    "cadev": [(-6, 8), (-3, 28), (-1, 43), (0, 50), (1, 57), (3, 72), (6, 92)],
}
KALI = 5  # skala total setahun = skala sebulan x 5 (arus tidak selalu searah, jadi lebih kecil dari 12 kali)
BOBOT_LAMA = {"d": "2026-12-30", "s": 40, "b": "30/40/30", "n": "40/20/40"}  # skor terakhir sebelum bobot diubah


def muat(p, kosong=None):
    try:
        return json.load(open(os.path.join(D, p), encoding="utf-8"))
    except (OSError, ValueError):
        return kosong


def hari(s):
    return date.fromisoformat(s)


def zone(s):
    s = round(s)
    return next(n for lo, hi, n in ZONES if lo <= s <= hi)


def skala(k, x):
    p = SK[k]
    if x <= p[0][0]:
        return p[0][1]
    for (a, u), (b, v) in zip(p, p[1:]):
        if x <= b:
            return u + (v - u) * (x - a) / (b - a)
    return p[-1][1]


def pct(v, x):
    """Persentil 0-100 dari x di antara v (nilai sama dihitung setengah)."""
    lo = sum(1 for a in v if a < x)
    eq = sum(1 for a in v if a == x)
    return 100 * (lo + eq / 2) / len(v)


class Seri:
    def __init__(self, p):
        p = sorted((a, float(b)) for a, b in p if b is not None)
        self.d = [a for a, _ in p]
        self.v = [b for _, b in p]

    def sampai(self, t):
        return bisect.bisect_right(self.d, t)

    def akhir(self, t):
        i = self.sampai(t)
        return (self.d[i - 1], self.v[i - 1]) if i else (None, None)

    def dekat(self, t, geser, minimal):
        """Titik terdekat dengan t - geser hari, paling sedikit `minimal` hari sebelum t dan di tahun berapa pun."""
        a = (hari(t) - timedelta(days=geser)).toordinal()
        best = None
        for d, v in zip(self.d, self.v):
            o = hari(d).toordinal()
            if hari(t).toordinal() - o < minimal:
                break
            if best is None or abs(o - a) < abs(best[2] - a):
                best = (d, v, o)
        return best[:2] if best and abs(best[2] - a) <= geser else (None, None)


def pasar(X, t):
    """Deret pendek untuk strip pasar di Beranda: JISDOR dan yield SBN 10 tahun, plus puncak JISDOR sebelum titik terakhir."""
    k, y = X.s["kurs"], X.sbn10
    i, j = k.sampai(t), y.sampai(t)
    m = max(range(i - 1), key=lambda q: k.v[q])
    return {"kurs": {"p": [[a, round(b)] for a, b in zip(k.d[max(0, i - 24):i], k.v[max(0, i - 24):i])], "mx": [k.d[m], round(k.v[m])], "awal": k.d[0]},
            "sbn10": {"p": [[a, b] for a, b in zip(y.d[max(0, j - 8):j], y.v[max(0, j - 8):j])]}}


def pekanan(p):
    """Satu titik (terakhir) per pekan."""
    out = {}
    for d, v in sorted(p):
        x = hari(d)
        out[(x - timedelta(days=x.weekday())).isoformat()] = (d, v)
    return [out[k] for k in sorted(out)]


def gabung(*seri):
    o = {}
    for s in seri:
        for x in s or []:
            o[x[0]] = x[1]
    return sorted(o.items())


class Data:
    def __init__(self):
        H = (muat("fng/harian.json") or {}).get("s", {})
        R = muat("fng/riwayat.json") or {}
        self.M = muat("fng/manual.json") or {}
        self.L = muat("macro_live.json") or {}
        p = lambda k: (H.get(k) or {}).get("p", [])  # noqa: E731
        self.H = H
        self.s = {k: Seri(p(k)) for k in ("ust", "dxy", "vix", "hy")}
        self.s["kurs"] = Seri(gabung(R.get("kurs", {}).get("p"), p("kurs")))
        H.setdefault("kurs", {"src": "Bank Indonesia (JISDOR)", "url": "https://www.bi.go.id/id/statistik/informasi-kurs/jisdor/default.aspx"})
        self.cds = Seri(pekanan(gabung(R.get("cds", {}).get("p"), [x[:2] for x in self.M.get("cds", {}).get("p", [])])))
        y = Seri(gabung(R.get("sbn10", {}).get("p"), p("sbn10")))
        self.sbn10 = y
        sp = []
        for d, v in pekanan(list(zip(y.d, y.v))):
            u = self.s["ust"].akhir(d)
            if u[0] and (hari(d) - hari(u[0])).days <= 7:
                sp.append((d, round((v - u[1]) * 100, 1)))
        self.spread = Seri(sp)
        k = self.s["kurs"]
        self.vol = Seri([(k.d[i], statistics.stdev([math.log(k.v[j] / k.v[j - 1]) for j in range(i - 19, i + 1)]) * math.sqrt(250) * 100)
                         for i in range(20, len(k.v))])
        self.dev = Seri([(k.d[i], (k.v[i] / (sum(k.v[i - 199:i + 1]) / 200) - 1) * 100) for i in range(199, len(k.v))])
        self.sbn = Seri(p("sbn"))
        self.srbi = Seri(gabung([x[:2] for x in self.M.get("srbi", {}).get("p", [])], p("srbi")))
        self.saham = Seri([x[:2] for x in self.M.get("saham", {}).get("p", [])])
        self.iif = self.M.get("iif", {}).get("p", [])
        self.cadev = [(a[:7], b) for a, b in ((self.L.get("id", {}).get("kpis", {}).get("cadev") or {}).get("history") or [])]


def riwayat(level, ubah, t, k, minimal, umur, jendela):
    """Skor cara riwayat: takut bila nilai tinggi dan naik. Mengembalikan (skor, info) atau None."""
    i = level.sampai(t)
    if i < minimal or (hari(t) - hari(level.d[i - 1])).days > umur:
        return None
    a = max(0, i - jendela)
    L = pct(level.v[a:i], level.v[i - 1])
    j = ubah.sampai(t)
    if j < minimal or j <= k:
        return None
    c = [ubah.v[q] - ubah.v[q - k] for q in range(max(k, j - jendela), j)]
    U = pct(c, c[-1])
    return 100 - (L + U) / 2, {"d": ubah.d[j - 1], "x": ubah.v[j - 1], "x0": ubah.v[j - 1 - k], "d0": ubah.d[j - 1 - k], "L": L, "U": U}


def ytd_beda(s, t, geser, minimal):
    """Perubahan kira-kira sebulan dari angka kumulatif sejak awal tahun; menyambung pergantian tahun."""
    d1, v1 = s.akhir(t)
    if not d1:
        return None
    d0, v0 = s.dekat(d1, geser, minimal)
    if not d0:
        return None
    if d0[:4] != d1[:4]:
        tutup = [v for d, v in zip(s.d, s.v) if d[:4] == d0[:4]][-1]
        return d0, d1, v1 + tutup - v0
    return d0, d1, v1 - v0


def arah(s, d1, ytd=False):
    """Arah terbaru: (tanggal awal, perubahan) sejak titik yang paling dekat dengan dua pekan sebelumnya (8 sampai 25 hari)."""
    d0, v0 = s.dekat(d1, 14, 8)
    if not d0 or (hari(d1) - hari(d0)).days > 25:
        return None
    if ytd:
        return d0, ytd_beda(s, d1, 14, 8)[2]
    return d0, s.akhir(d1)[1] - v0


def rantai(s):
    """Angka kumulatif sejak awal tahun disambung antartahun, jadi selisih dua titik mana pun = arus di antaranya."""
    tutup, dasar, o = {}, 0.0, []
    for d, v in zip(s.d, s.v):
        tutup[d[:4]] = v
    for d, v in zip(s.d, s.v):
        o.append((d, v + sum(x for y, x in tutup.items() if y < d[:4])))
    return Seri(o)


def setahun(c, d1):
    """Arus kira-kira setahun: dari titik yang paling dekat dengan 365 hari sebelum d1 (selisih paling jauh 21 hari)."""
    a = hari(d1) - timedelta(days=365)
    q = [(abs((hari(d) - a).days), d, v) for d, v in zip(c.d, c.v)]
    q = min(q) if q else None
    return (q[1], c.akhir(d1)[1] - q[2]) if q and q[0] <= 21 else None


def arus(k, x, a, y, info):
    """Skor arus: 50% total sebulan, 25% arah dua pekan terakhir (dijadikan laju 30 hari), 25% total setahun.
    Bagian yang datanya belum ada keluar dan bobotnya dibagi ke bagian lain."""
    q = [(50, skala(k, x))]
    if a:
        q.append((25, skala(k, a[1] / (hari(info["d"]) - hari(a[0])).days * 30)))
        info = {**info, "b": a[1], "bd": a[0]}
    if y:
        q.append((25, skala(k, y[1] / KALI)))
        info = {**info, "y": y[1], "yd": y[0]}
    return sum(w * v for w, v in q) / sum(w for w, _ in q), info


def nilai(X, t):
    """Semua indikator pada tanggal t: {kunci: (skor, info)}."""
    o = {}
    S = X.s
    for k, geser in (("ust", 63), ("dxy", 63), ("vix", 21), ("hy", 63)):
        o[k] = riwayat(S[k], S[k], t, geser, 250, 10, 756)
    o["cds"] = riwayat(X.cds, X.cds, t, 13, 52, 21, 156)
    o["spread"] = riwayat(X.spread, X.spread, t, 13, 52, 21, 156)
    r = riwayat(X.dev, S["kurs"], t, 63, 250, 10, 756)
    if r:
        r[1]["dev"] = X.dev.akhir(t)[1]
    o["rupiah"] = r
    i = X.vol.sampai(t)
    if i >= 250 and (hari(t) - hari(X.vol.d[i - 1])).days <= 10:
        P = pct(X.vol.v[max(0, i - 756):i], X.vol.v[i - 1])
        o["volrp"] = (100 - P, {"d": X.vol.d[i - 1], "x": X.vol.v[i - 1], "L": P})
    d1, v1 = X.sbn.akhir(t)
    if d1 and (hari(t) - hari(d1)).days <= 35:
        d0, v0 = X.sbn.dekat(d1, 30, 21)
        if d0:
            o["sbn"] = arus("sbn", v1 - v0, arah(X.sbn, d1), setahun(X.sbn, d1), {"d": d1, "d0": d0, "x": v1 - v0, "pos": v1})
    for k, s in (("srbi", X.srbi), ("saham", X.saham)):
        q = ytd_beda(s, t, 30, 14)
        if q and (hari(t) - hari(q[1])).days <= 35:
            o[k] = arus(k, q[2], arah(s, q[1], True), setahun(rantai(s), q[1]), {"d": q[1], "d0": q[0], "x": q[2], "ytd": s.akhir(t)[1]})
    q = [x for x in X.iif if x[2] <= t]
    if q:
        q = max(q, key=lambda x: x[0])
        if (hari(t) - hari(q[2])).days <= 50:
            o["iif"] = (skala("iif", q[1]), {"d": q[2], "bln": q[0], "x": q[1]})
    c = []
    for m, v in X.cadev:
        y, b = int(m[:4]), int(m[5:7])
        terbit = date(y + (b == 12), b % 12 + 1, 7).isoformat()
        if terbit <= t:
            c.append((m, v, terbit))
    c.sort()
    if len(c) >= 2 and (hari(t) - hari(c[-1][2])).days <= 50:
        y, b = int(c[-1][0][:4]), int(c[-1][0][5:7]) - 3
        m3 = f"{y - (b < 1)}-{(b - 1) % 12 + 1:02d}"
        z = [x for x in c if x[0] == m3] or [x for x in c[:-1] if x[0] > m3][:1]
        if z:
            p = (c[-1][1] / z[0][1] - 1) * 100
            o["cadev"] = (skala("cadev", p), {"d": c[-1][2], "bln": c[-1][0], "bln0": z[0][0], "x": p, "pos": c[-1][1]})
    return {k: v for k, v in o.items() if v}


BOBOT = {"ust": 9, "dxy": 11, "vix": 8, "hy": 5, "iif": 7, "sbn": 8, "srbi": 5, "saham": 7, "cds": 11, "spread": 8, "rupiah": 11, "volrp": 5, "cadev": 5}
DI = {"ust": "global", "dxy": "global", "vix": "global", "hy": "global", "iif": "global", "sbn": "arus", "srbi": "arus", "saham": "arus",
      "cds": "indonesia", "spread": "indonesia", "rupiah": "indonesia", "volrp": "indonesia", "cadev": "indonesia"}
PASAR = ["ust", "dxy", "vix", "cds", "spread", "rupiah", "volrp"]  # punya riwayat panjang: dipakai garis riwayat


def rata(o, kunci):
    w = sum(BOBOT[k] for k in kunci if k in o)
    return (sum(BOBOT[k] * o[k][0] for k in kunci if k in o) / w, w) if w else (None, 0)


def komposit(o):
    s, w = rata(o, list(BOBOT))
    g = {}
    for k, *_ in GRUP:
        v, _w = rata(o, [i for i in BOBOT if DI[i] == k])
        if v is not None:
            g[k] = round(v, 2)
    return s, w, g


# ---------- tulisan ----------
BI = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
BE = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
BIP = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
BEP = "January February March April May June July August September October November December".split()


def tg(s, en=False, th=True):
    y, m, d = s.split("-")
    return f"{int(d)} {(BE if en else BI)[int(m) - 1]}" + (f" {y}" if th else "")


def bl(m, en=False):
    return f"{(BEP if en else BIP)[int(m[5:7]) - 1]} {m[:4]}"


def n_id(x, d=2):
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def rp(x, en=False, d=2):
    t = f"{abs(x):,.{d}f}" if en else n_id(abs(x), d)
    return ("−" if x < 0 else "+") + "Rp" + t + " T"


def tanda(x, d, en=False):
    return ("−" if x < 0 else "+") + (f"{abs(x):,.{d}f}" if en else n_id(abs(x), d))


def posisi(L, en=False):
    """Kalimat posisi terhadap 3 tahun terakhir."""
    p = round(L)
    if p >= 99:
        return "at a three-year high" if en else "tertinggi dalam 3 tahun"
    if p <= 1:
        return "at a three-year low" if en else "terendah dalam 3 tahun"
    return f"higher than {p}% of the past three years" if en else f"lebih tinggi dari {p}% waktu dalam 3 tahun terakhir"


def baru(I, en=False):
    """Arah terbaru sejak titik sebelumnya, lalu total setahun."""
    o = []
    if I.get("b") is not None:
        o.append(f"Since {tg(I['bd'], True, False)}: {rp(I['b'], True)}." if en else f"Sejak {tg(I['bd'], th=False)}: {rp(I['b'])}.")
    if I.get("y") is not None:
        o.append(f"Over the past year: {rp(I['y'], True)}." if en else f"Setahun terakhir: {rp(I['y'])}.")
    return " ".join(o)


def tulis(k, sk, I, X):
    """(nama, nilai, bacaan, aturan) dalam dua bahasa + sumber."""
    H = X.H
    src = lambda q: (H[q]["src"], H[q]["url"])  # noqa: E731
    r_id = "Setengah dari posisinya terhadap 3 tahun terakhir, setengah dari arah {} terakhir. Makin tinggi dan makin naik, makin takut."
    r_en = "Half from its position against the past three years, half from its {} change. Higher and rising means more fear."
    s_id = "Skala tetap: {}. Di antaranya garis lurus."
    s_en = "Fixed scale: {}. Straight lines in between."
    a_id = "50% dari total sebulan, 25% dari arah dua pekan terakhir (dijadikan laju sebulan), 25% dari total setahun. Skala sebulan: {}. Skala setahun lima kali lebih lebar."
    a_en = "50% from the one-month total, 25% from the last two weeks (as a monthly pace), 25% from the one-year total. Monthly scale: {}. The yearly scale is five times wider."
    pt = lambda q, sat, en: ", ".join(f"{'−' if a < 0 else '+' if a > 0 else ''}{abs(a)}{sat} → {b}" for a, b in SK[q][1:-1])  # noqa: E731
    if k in ("ust", "dxy", "vix", "hy"):
        nm = {"ust": ("Yield US Treasury 10 tahun", "US Treasury 10-year yield"), "dxy": ("Indeks dolar (DXY)", "US dollar index (DXY)"),
              "vix": ("VIX", "VIX"), "hy": ("Spread obligasi berisiko AS", "US high-yield spread")}[k]
        d = {"ust": 2, "dxy": 1, "vix": 1, "hy": 2}[k]
        sat = "%" if k in ("ust", "hy") else ""
        b = I["x"] - I["x0"]
        if k in ("ust", "hy"):
            ub, ubn = f"{tanda(b * 100, 0)} bps", f"{tanda(b * 100, 0, True)} bps"
        else:
            ub, ubn = tanda((I["x"] / I["x0"] - 1) * 100, 1) + "%", tanda((I["x"] / I["x0"] - 1) * 100, 1, True) + "%"
        w = ("sebulan", "a month") if k == "vix" else ("3 bulan", "3 months")
        why = {"ust": ("Imbal hasil aman di AS menarik dana keluar dari negara berkembang.", "Safe US yields pull money out of emerging markets."),
               "dxy": ("Dolar kuat menekan rupiah dan arus dana asing.", "A strong dollar weighs on the rupiah and on foreign flows."),
               "vix": ("Gejolak saham AS, pengukur takut global.", "US stock volatility, the global fear gauge."),
               "hy": ("Selisih bunga obligasi perusahaan berisiko di AS. Melebar berarti pasar kredit cemas.", "Extra yield on risky US corporate bonds. A wider gap means nervous credit markets.")}[k]
        return (nm, (n_id(I["x"], d) + sat, f"{I['x']:.{d}f}{sat}"),
                (f"{ub} dalam {w[0]}, {posisi(I['L'])}. {why[0]}", f"{ubn} in {w[1]}, {posisi(I['L'], True)}. {why[1]}"),
                (r_id.format("1 bulan" if k == "vix" else "3 bulan"), r_en.format("1-month" if k == "vix" else "3-month")), *src(k))
    if k == "iif":
        m = X.M["iif"]
        lalu = sorted(x for x in X.iif if x[0] < I["bln"] and x[2] <= I["d"])[-1:]
        f = lambda v, e: f"{'−' if v < 0 else '+'}US${abs(v):.1f} bn" if e else f"{'−' if v < 0 else '+'}US${n_id(abs(v), 1)} miliar"  # noqa: E731
        ek = (f" Bulan sebelumnya {f(lalu[0][1], 0)}.", f" The month before: {f(lalu[0][1], 1)}.") if lalu else ("", "")
        return (("Arus dana ke negara berkembang", "Flows to emerging markets"),
                (f"{'−' if I['x'] < 0 else '+'}US${n_id(abs(I['x']), 1)} miliar ({bl(I['bln'])})", f"{'−' if I['x'] < 0 else '+'}US${abs(I['x']):.1f} bn ({bl(I['bln'], True)})"),
                (f"Dana asing di saham dan obligasi seluruh negara berkembang.{ek[0]}", f"Foreign money in stocks and bonds across emerging markets.{ek[1]}"),
                (s_id.format(pt("iif", " miliar", 0)), s_en.format(pt("iif", " bn", 1))), m["src"], m["url"])
    if k == "sbn":
        return (("Asing di SBN, ±1 bulan", "Foreign holdings of government bonds, ~1 month"),
                (f"{rp(I['x'])} ({tg(I['d0'], th=False)}–{tg(I['d'])})", f"{rp(I['x'], True)} ({tg(I['d0'], True, False)}–{tg(I['d'], True)})"),
                (f"Kepemilikan asing kini Rp{n_id(I['pos'])} T. {baru(I)}", f"Foreign holdings now stand at Rp{I['pos']:,.2f} T. {baru(I, True)}"),
                (a_id.format(pt("sbn", " T", 0)), a_en.format(pt("sbn", " T", 1))), *src("sbn"))
    if k == "srbi":
        N = (H.get("srbi") or {}).get("neto") or []
        ek = (f" Pekan terakhir ({N[-1][0]}): {rp(N[-1][1])}.", f" Latest week: {rp(N[-1][1], True)}.") if N else ("", "")
        return (("Asing di SRBI, ±1 bulan", "Foreign money in SRBI, ~1 month"),
                (f"{rp(I['x'])} ({tg(I['d0'], th=False)}–{tg(I['d'])})", f"{rp(I['x'], True)} ({tg(I['d0'], True, False)}–{tg(I['d'], True)})"),
                (f"Sejak awal tahun {rp(I['ytd'])}. {baru(I)}{ek[0]} SRBI adalah surat berharga rupiah Bank Indonesia.", f"{rp(I['ytd'], True)} year to date. {baru(I, True)}{ek[1]} SRBI are rupiah securities issued by Bank Indonesia."),
                (a_id.format(pt("srbi", " T", 0)), a_en.format(pt("srbi", " T", 1))), *(src("srbi") if "srbi" in H else (X.M["srbi"]["src"], X.M["srbi"]["url"])))
    if k == "saham":
        m = X.M["saham"]
        u = next((x[2] for x in m["p"] if x[0] == I["d"] and len(x) > 2), m["url"])
        return (("Net foreign saham, ±1 bulan", "Net foreign stock flows, ~1 month"),
                (f"{rp(I['x'])} ({tg(I['d0'], th=False)}–{tg(I['d'])})", f"{rp(I['x'], True)} ({tg(I['d0'], True, False)}–{tg(I['d'], True)})"),
                (f"Sejak awal tahun {rp(I['ytd'])} di seluruh pasar BEI. {baru(I)}", f"{rp(I['ytd'], True)} year to date across the IDX. {baru(I, True)}"),
                (a_id.format(pt("saham", " T", 0)), a_en.format(pt("saham", " T", 1))), m["src"], u)
    if k in ("cds", "spread"):
        nm = {"cds": ("CDS Indonesia 5 tahun", "Indonesia 5-year CDS"), "spread": ("Selisih yield SBN dan US Treasury", "Yield gap over US Treasuries")}[k]
        b = I["x"] - I["x0"]
        why = {"cds": ("Biaya asuransi gagal bayar utang pemerintah Indonesia.", "The cost of insuring Indonesian government debt against default."),
               "spread": (f"Tambahan imbal hasil yang diminta investor. Yield SBN 10 tahun {n_id(X.sbn10.akhir(I['d'])[1])}%.",
                          f"The extra yield investors ask for. The 10-year government bond yields {X.sbn10.akhir(I['d'])[1]:.2f}%.")}[k]
        s = (X.M["cds"]["src"], X.M["cds"]["url"]) if k == "cds" else src("sbn10")
        return (nm, (f"{n_id(I['x'], 1 if k == 'cds' else 0)} bps", f"{I['x']:.{1 if k == 'cds' else 0}f} bps"),
                (f"{tanda(b, 0)} bps dalam 3 bulan, {posisi(I['L'])}. {why[0]}", f"{tanda(b, 0, True)} bps in 3 months, {posisi(I['L'], True)}. {why[1]}"),
                (r_id.format("3 bulan"), r_en.format("3-month")), *s)
    if k == "rupiah":
        b = (I["x"] / I["x0"] - 1) * 100
        a = ("melemah", "weaker") if b > 0 else ("menguat", "stronger")
        q = ("lebih lemah", "weaker") if I["dev"] > 0 else ("lebih kuat", "stronger")
        return (("Rupiah", "Rupiah"), (f"Rp{n_id(I['x'], 0)} per US$", f"Rp{I['x']:,.0f} per US$"),
                (f"{a[0].capitalize()} {n_id(abs(b), 1)}% dalam 3 bulan, {n_id(abs(I['dev']), 1)}% {q[0]} dari rata-rata 200 hari.",
                 f"{abs(b):.1f}% {a[1]} in 3 months, {abs(I['dev']):.1f}% {q[1]} than its 200-day average."),
                ("Setengah dari jaraknya ke rata-rata 200 hari, setengah dari perubahan 3 bulan, keduanya dibanding 3 tahun terakhir.",
                 "Half from its distance to the 200-day average, half from the 3-month change, both against the past three years."), *src("kurs"))
    if k == "volrp":
        return (("Gejolak rupiah", "Rupiah volatility"), (f"{n_id(I['x'], 1)}% setahun", f"{I['x']:.1f}% annualised"),
                (f"Naik-turun harian 20 hari terakhir, {posisi(I['L'])}.", f"Daily swings over the last 20 days, {posisi(I['L'], True)}."),
                ("Posisi gejolak 20 hari terhadap 3 tahun terakhir. Makin bergejolak, makin takut.", "Position of 20-day volatility against the past three years. More swings mean more fear."), *src("kurs"))
    c = X.L["id"]["kpis"]["cadev"]
    return (("Cadangan devisa", "FX reserves"), (f"US${n_id(I['pos'], 1)} miliar ({bl(I['bln'])})", f"US${I['pos']:.1f} bn ({bl(I['bln'], True)})"),
            (f"{tanda(I['x'], 1)}% sejak {bl(I['bln0'])}. Bantalan untuk menjaga rupiah.", f"{tanda(I['x'], 1, True)}% since {bl(I['bln0'], True)}. The buffer that defends the rupiah."),
            (s_id.format(pt("cadev", "%", 0)) + " Perubahan 3 bulan.", s_en.format(pt("cadev", "%", 1)) + " Three-month change."), c["source"], c["url"])


SEGAR = {"iif": 45, "cadev": 45, "sbn": 10, "srbi": 12, "saham": 12, "cds": 10, "spread": 10}


def konteks(X):
    K = X.L.get("id", {}).get("kpis", {})
    G = X.L.get("global", {}).get("kpis", {})
    o = {"global": [], "indonesia": []}

    def m(ke, S, k, idn, en, f, fe=None):
        q = S.get(k)
        if q and q.get("value") is not None:
            p = q.get("prev")
            o[ke].append({"k": k, "id": idn, "en": en, "v": f(q["value"]), "ve": (fe or f)(q["value"]), "a": 0 if p is None or p == q["value"] else (1 if q["value"] > p else -1),
                          "p": q.get("period", ""), "src": q.get("source", ""), "url": q.get("url", "")})
    P = lambda d=2: (lambda x: n_id(x, d) + "%", lambda x: f"{x:.{d}f}%")  # noqa: E731
    U = lambda s, d=1: (lambda x: f"US${n_id(x, d)}{s}", lambda x: f"US${x:,.{d}f}{s}")  # noqa: E731
    m("global", G, "ffr", "Suku bunga The Fed", "Fed funds rate", *P())
    m("global", G, "brent", "Minyak Brent", "Brent crude", *U("", 1))
    m("global", G, "coal", "Batu bara", "Coal", *U("", 1))
    m("global", G, "cpo", "CPO", "Palm oil", lambda x: f"MYR{n_id(x, 0)}", lambda x: f"MYR{x:,.0f}")
    m("global", G, "nikel", "Nikel", "Nickel", *U("", 0))
    m("global", G, "gold", "Emas", "Gold", *U("", 0))
    m("global", G, "pmicn", "PMI China", "China PMI", lambda x: n_id(x, 1), lambda x: f"{x:.1f}")
    q = X.H.get("kripto")
    if q and q["p"]:
        d, v = q["p"][-1]
        p = q["p"][-2][1] if len(q["p"]) > 1 else v
        o["global"].append({"k": "kripto", "id": "Kripto Fear & Greed", "en": "Crypto Fear & Greed", "v": str(round(v)), "ve": str(round(v)), "a": (v > p) - (v < p), "p": tg(d, True), "src": q["src"], "url": q["url"]})
    m("indonesia", K, "birate", "BI-Rate", "BI-Rate", *P())
    m("indonesia", K, "sbn10", "Yield SBN 10 tahun", "10-year bond yield", *P())
    q = X.H.get("bank")
    if q and q["p"]:
        d, v = q["p"][-1]
        a = Seri(q["p"]).dekat(d, 30, 21)[1]
        o["indonesia"].append({"k": "banksbn", "id": "Kepemilikan bank di SBN", "en": "Bank holdings of government bonds", "v": f"Rp{n_id(v, 0)} T", "ve": f"Rp{v:,.0f} T", "a": 0 if a is None else (v > a) - (v < a),
                               "p": tg(d, True), "src": q["src"], "url": q["url"]})
    for k, q in (X.M.get("konteks") or {}).items():
        if k == "banksbn" and X.H.get("bank"):
            continue
        o["indonesia"].append({"k": k, "id": q["id"], "en": q["en"], "v": q["value"], "ve": q.get("value_en") or q["value"], "a": q.get("a", 0), "p": tg(q["d"], True), "src": q["src"], "url": q["url"]})
    return o


def riil(X):
    """Ekonomi riil: tiap data dinilai baik / biasa / lemah dari patokan umum yang tertulis."""
    K = X.L.get("id", {}).get("kpis", {})
    T = [("pmi", "PMI manufaktur", "Manufacturing PMI", 1, "", lambda x: 2 if x >= 52 else 1 if x >= 50 else 0, "di atas 50 berarti pabrik ekspansi", "above 50 means factories are expanding"),
         ("pdb", "Pertumbuhan PDB", "GDP growth", 2, "%", lambda x: 2 if x >= 5 else 1 if x >= 4 else 0, "patokan 5%", "benchmark 5%"),
         ("ihk", "Inflasi", "Inflation", 2, "%", lambda x: 2 if 1.5 <= x <= 3.5 else 1 if 1 <= x <= 4.5 else 0, "sasaran BI 1,5–3,5%", "BI target 1.5–3.5%"),
         ("ikk", "Keyakinan konsumen", "Consumer confidence", 1, "", lambda x: 2 if x >= 110 else 1 if x >= 100 else 0, "di atas 100 berarti optimis", "above 100 means optimistic"),
         ("ritel", "Penjualan ritel", "Retail sales", 1, "%", lambda x: 2 if x >= 3 else 1 if x >= 0 else 0, "tumbuh setahun; patokan 3%", "yearly growth; benchmark 3%"),
         ("kredit", "Kredit perbankan", "Bank lending", 2, "%", lambda x: 2 if x >= 8 else 1 if x >= 5 else 0, "tumbuh setahun; patokan 8%", "yearly growth; benchmark 8%"),
         ("nd", "Neraca dagang", "Trade balance", 2, "$", lambda x: 2 if x > 0.5 else 1 if x >= 0 else 0, "surplus berarti dolar masuk", "a surplus brings in dollars"),
         ("tb", "Transaksi berjalan", "Current account", 1, "$", lambda x: 2 if x >= 0 else 1 if x >= -3 else 0, "defisit berarti dolar keluar", "a deficit sends dollars out")]
    o = []
    for k, a, b, d, s, f, c, e in T:
        q = K.get(k)
        if not q or q.get("value") is None:
            continue
        x = q["value"]
        g = "−" if x < 0 else ""
        v = (f"{g}US${n_id(abs(x), d)} miliar", f"{g}US${abs(x):,.{d}f} bn") if s == "$" else (g + n_id(abs(x), d) + s, f"{g}{abs(x):,.{d}f}{s}")
        o.append({"k": k, "id": a, "en": b, "v": v[0], "ve": v[1], "n": f(x), "p": q.get("period", ""), "c": c, "ce": e, "src": q.get("source", ""), "url": q.get("url", "")})
    return o


def agenda(X, t):
    o = []
    for w in ("id", "global"):
        for c in X.L.get(w, {}).get("calendar") or []:
            if t <= c["date"] <= (hari(t) + timedelta(days=45)).isoformat():
                o.append({"d": c["date"], "w": w, "n": c["name"], "p": c.get("publisher", "")})
    o.sort(key=lambda x: (x["d"], x["w"] != "id"))
    return o[:14]


def peristiwa(X):
    o = []
    for w, k, a, b in (("id", "birate", "BI-Rate", "BI-Rate"), ("global", "ffr", "The Fed", "The Fed")):
        q = X.L.get(w, {}).get("kpis", {}).get(k) or {}
        h = q.get("history") or []
        for (d0, v0), (d1, v1) in zip(h, h[1:]):
            if v1 != v0:
                m = {("birate", "2026-12-01"): "2026-12-16"}.get((k, d1), d1)
                o.append({"d": m, "id": f"{a} {'naik' if v1 > v0 else 'turun'} ke {n_id(v1)}%", "en": f"{b} {'raises' if v1 > v0 else 'cuts'} to {v1:.2f}%", "url": q.get("url", "")})
    return sorted(o + (X.M.get("peristiwa") or []), key=lambda x: x["d"])


def insight(o, g, X, s0):
    """Tiga kalimat dari angka di halaman: global, dana asing, Indonesia."""
    a, b = [], []
    G = {k: o[k][0] for k in o}
    zi = lambda s: ["sangat takut", "takut", "netral", "serakah", "sangat serakah"][min(4, max(0, round(s) // 20))]  # noqa: E731
    ze = lambda s: ["in extreme fear", "in fear", "neutral", "in greed", "in extreme greed"][min(4, max(0, round(s) // 20))]  # noqa: E731
    nm = {k: tulis(k, *o[k], X) for k in o}
    for w, id_, en in (("global", "Global", "Global"), ("arus", "Dana asing", "Foreign money"), ("indonesia", "Indonesia", "Indonesia")):
        q = sorted((k for k in o if DI[k] == w), key=lambda k: BOBOT[k] * (G[k] - 50))
        if not q or w not in g:
            continue
        t, u = q[0], q[-1]
        x = f"{id_} {zi(g[w])} ({round(g[w])})."
        y = f"{en} is {ze(g[w])} ({round(g[w])})."
        f = lambda k, e: nm[k][0][e] + " " + nm[k][1][e] + f" ({'skor' if not e else 'score'} {round(G[k])})"  # noqa: E731
        if G[t] < 50:
            x += f" Penekan terbesar: {f(t, 0)}."
            y += f" The biggest drag: {f(t, 1)}."
        if u != t and G[u] > 50:
            x += f" Penahan terkuat: {f(u, 0)}."
            y += f" The strongest support: {f(u, 1)}."
        if w == "arus":
            q = [k for k in q if o[k][1].get("b") is not None]
            bln, br = sum(o[k][1]["x"] for k in q), sum(o[k][1]["b"] for k in q)
            if q and bln * br < 0 and abs(br) >= 1:
                N = {"sbn": ("SBN", "bonds"), "srbi": ("SRBI", "SRBI"), "saham": ("saham", "stocks")}
                x += f" Dua pekan terakhir berbalik {'keluar' if br < 0 else 'masuk'}: " + ", ".join(f"{N[k][0]} {rp(o[k][1]['b'])} sejak {tg(o[k][1]['bd'], th=False)}" for k in q) + "."
                y += f" The last two weeks have turned {'outward' if br < 0 else 'inward'}: " + ", ".join(f"{N[k][1]} {rp(o[k][1]['b'], True)} since {tg(o[k][1]['bd'], True, False)}" for k in q) + "."
        a.append(x)
        b.append(y)
    return a, b


def asal(o, g):
    """Dari tahap mana rasa takut berasal: jumlah bobot x jarak di bawah 50."""
    T = {w: sum(BOBOT[k] * max(0, 50 - o[k][0]) for k in o if DI[k] == w) for w, *_ in GRUP}
    n = sum(T.values()) or 1
    p = {k: round(100 * v / n) for k, v in T.items()}
    gl, ido = g.get("global", 50), g.get("indonesia", 50)
    if gl < 40 and ido < 40:
        t = ("Takut dari luar dan dalam", "Fear from abroad and at home", "Tekanan global dan penilaian terhadap Indonesia sama-sama di zona takut.", "Global pressure and the view of Indonesia are both in the fear zone.")
    elif gl < 40:
        t = ("Takut lebih dari luar", "Fear mostly from abroad", "Tekanannya datang dari dolar, bunga AS, dan arus global. Ukuran khas Indonesia belum di zona takut.", "The pressure comes from the dollar, US rates and global flows. Indonesia's own gauges are not in the fear zone.")
    elif ido < 40:
        t = ("Takut khas Indonesia", "Fear specific to Indonesia", "Global tidak di zona takut, tetapi investor meminta imbalan lebih untuk memegang aset Indonesia.", "The world is not in the fear zone, but investors want more to hold Indonesian assets.")
    elif min(gl, ido) >= 60:
        t = ("Tidak ada tekanan besar", "No major pressure", "Global dan Indonesia sama-sama di zona serakah.", "Both the world and Indonesia are in the greed zone.")
    else:
        t = ("Tekanan sedang", "Moderate pressure", "Global dan Indonesia belum di zona takut.", "Neither the world nor Indonesia is in the fear zone.")
    return {"p": p, "id": t[0], "en": t[1], "ket": t[2], "kete": t[3]}


def rentang(o, X):
    """Arus asing tiga rentang untuk halaman: {rentang: {jalur: [Rp T, tanggal awal, tanggal akhir]}}."""
    R = {"1b": {}, "ytd": {}, "1t": {}}
    for k in ("sbn", "srbi", "saham"):
        if k not in o:
            continue
        I = o[k][1]
        R["1b"][k] = [round(I["x"], 2), I["d0"], I["d"]]
        if k == "sbn":
            z = [(d, v) for d, v in zip(X.sbn.d, X.sbn.v) if d[:4] < I["d"][:4]]
            if z and int(z[-1][0][:4]) == int(I["d"][:4]) - 1:
                R["ytd"][k] = [round(I["pos"] - z[-1][1], 2), z[-1][0], I["d"]]
        else:
            R["ytd"][k] = [round(I["ytd"], 2), I["d"][:4] + "-01-01", I["d"]]
        if I.get("y") is not None:
            R["1t"][k] = [round(I["y"], 2), I["yd"], I["d"]]
    return R


def main():
    X = Data()
    k = X.s["kurs"]
    if len(k.d) < 300 or len(X.cds.d) < 60:
        sys.exit("GAGAL: data dasar kurang (kurs/CDS)")
    t = max(k.d[-1], X.s["dxy"].d[-1] if X.s["dxy"].d else "")
    t = min(t, datetime.now(WIB).strftime("%Y-%m-%d"))
    o = nilai(X, t)
    s, w, g = komposit(o)
    if w < 60 or len(g) < 3:
        sys.exit(f"GAGAL: bobot tersedia hanya {w}% atau kelompok kurang: {sorted(o)}")

    groups = []
    for key, idn, en, bobot in GRUP:
        L = []
        for i in BOBOT:
            if DI[i] != key:
                continue
            if i not in o:
                L.append({"k": i, "name": i, "score": None, "w": BOBOT[i]})
                continue
            sk, I = o[i]
            nm, va, rd, ru, src, url = tulis(i, sk, I, X)
            for u in (url,):
                if not str(u).startswith("https://"):
                    sys.exit(f"GAGAL: url {i} bukan https")
            basi = (hari(t) - hari(I["d"])).days > SEGAR.get(i, 6)
            L.append({"k": i, "name": nm[0], "value": va[0], "score": round(sk), "score_raw": round(sk, 2), "zone": zone(sk), "w": BOBOT[i], "reading": rd[0], "rule": ru[0],
                      "source": src, "url": url, "data_date": I["d"], "stale": basi, "en": {"name": nm[1], "value": va[1], "reading": rd[1], "rule": ru[1]}})
        groups.append({"key": key, "name": idn, "en": en, "w": bobot, "score": round(g[key]), "score_raw": g[key], "zone": zone(g[key]), "n_used": sum(1 for x in L if x["score"] is not None), "indicators": L})

    # perubahan: hanya indikator yang ada di kedua tanggal
    def beda(hr):
        t0 = (hari(t) - timedelta(days=hr)).isoformat()
        q = nilai(X, t0)
        ada = [i for i in BOBOT if i in o and i in q]
        W = sum(BOBOT[i] for i in ada)
        if W < 50:
            return None
        c = [[i, round(BOBOT[i] * (o[i][0] - q[i][0]) / W, 2)] for i in ada]
        c.sort(key=lambda x: x[1])
        return {"d": t0, "s0": round(sum(BOBOT[i] * q[i][0] for i in ada) / W, 1), "s1": round(sum(BOBOT[i] * o[i][0] for i in ada) / W, 1), "bobot": W, "c": c}

    # edisi mingguan untuk jarum 4D (hanya bila cakupan bobot cukup)
    H = []
    for i in range(7, -1, -1):
        d = (hari(t) - timedelta(days=7 * i)).isoformat()
        q = nilai(X, d)
        a, b, c = komposit(q)
        if a is not None and b >= 65 and len(c) == 3:
            H.append({"d": d, "s": round(a, 2), "g": c, "w": b, "i": {x: round(q[x][0]) for x in q}})
    for x, y in zip(H, H[1:]):
        p, q = nilai(X, x["d"]), nilai(X, y["d"])
        sama = [i for i in BOBOT if i in p and i in q]
        W = sum(BOBOT[i] for i in sama)
        y["dl"] = round(sum(BOBOT[i] * (q[i][0] - p[i][0]) for i in sama) / W, 2)
    lama = muat("fng.json") or {}
    # titik harian skor resmi (disimpan sejak metode ini dipakai)
    hr = {x[0]: x[1] for x in (lama.get("harian") or [])} if lama.get("v") == 2 else {}
    if lama.get("weights") != {a: b / 100 for a, _, _, b in GRUP}:  # bobot berubah: titik lama dihitung ulang supaya sebanding
        hr = {d: round(komposit(nilai(X, d))[0], 2) for d in hr}
    hr[t] = round(s, 2)

    # garis riwayat panjang: 7 indikator pasar yang datanya lengkap sejak 2021
    d = hari(t)
    akhir = d - timedelta(days=(d.weekday() - 4) % 7)
    R = []
    d = date(2023, 1, 6)
    while d <= akhir:
        q = nilai(X, d.isoformat())
        if all(i in q for i in PASAR):
            R.append([d.isoformat(), round(rata(q, PASAR)[0], 1), round(X.s["kurs"].akhir(d.isoformat())[1]), X.cds.akhir(d.isoformat())[1], X.sbn10.akhir(d.isoformat())[1]])
        d += timedelta(days=7)
    if R and R[-1][0] < t:
        R.append([t, round(rata(o, PASAR)[0], 1), round(k.akhir(t)[1]), X.cds.akhir(t)[1], X.sbn10.akhir(t)[1]])

    # sesudah titik takut terdalam: rupiah, CDS, dan yield 13 dan 26 pekan kemudian (fakta, bukan ramalan)
    sesudah = []
    j = 0
    while j < len(R):
        if R[j][1] < 25:
            e = j
            while e + 1 < len(R) and (R[e + 1][1] < 35 or any(x[1] < 25 for x in R[e + 1:e + 5])):
                e += 1
            m = min(range(j, e + 1), key=lambda x: R[x][1])
            q = {"d": R[m][0], "s": R[m][1]}
            for nmr, h in (("a", 13), ("b", 26)):
                if m + h < len(R) and hari(R[m + h][0]) - hari(R[m][0]) > timedelta(days=h * 7 - 8):
                    z = R[m + h]
                    q[nmr] = [round((z[2] / R[m][2] - 1) * 100, 1), round(z[3] - R[m][3]), round((z[4] - R[m][4]) * 100)]
            sesudah.append(q)
            j = e + 1
        else:
            j += 1

    ia, ib = insight(o, g, X, s)
    spark = {}
    for i, q, n in (("ust", X.s["ust"], 1), ("dxy", X.s["dxy"], 1), ("vix", X.s["vix"], 1), ("hy", X.s["hy"], 1), ("rupiah", k, 1), ("volrp", X.vol, 1), ("cds", X.cds, 5), ("spread", X.spread, 5), ("sbn", X.sbn, 1)):
        z = [round(x, 3) for x in q.v[:q.sampai(t)]][-(130 // n):]
        spark[i] = z[::max(1, len(z) // 44)][-46:] + ([z[-1]] if z and z[::max(1, len(z) // 44)][-1] != z[-1] else [])
    spark["saham"], spark["srbi"], spark["iif"], spark["cadev"] = X.saham.v[-20:], X.srbi.v[-20:], [x[1] for x in X.iif][-20:], [x[1] for x in X.cadev][-20:]

    out = {"v": 2, "as_of": t, "generated_at": datetime.now(WIB).isoformat(timespec="seconds"), "name": {"id": "Indonesia Macro Fear & Greed", "en": "Indonesia Macro Fear & Greed"},
           "composite": {"score": round(s), "score_raw": round(s, 2), "zone": zone(s), "bobot": w}, "weights": {a: b / 100 for a, _, _, b in GRUP}, "groups": groups,
           "ubah": {"7": beda(7), "30": beda(30)}, "asal": asal(o, g), "insight": ia, "insight_en": ib, "history": H, "harian": sorted([a, b] for a, b in hr.items())[-400:],
           "riwayat": R, "peristiwa": peristiwa(X), "sesudah": sesudah, "riil": riil(X), "konteks": konteks(X), "agenda": agenda(X, t), "spark": spark,
           "arus": {k: round(o[k][1]["x"], 2) for k in ("sbn", "srbi", "saham") if k in o}, "arus_r": rentang(o, X), "arus_baru": {k: [round(o[k][1]["b"], 2), o[k][1]["bd"]] for k in ("sbn", "srbi", "saham") if k in o and o[k][1].get("b") is not None}, "metode_lama": BOBOT_LAMA, "bobot_pasar": sum(BOBOT[i] for i in PASAR), "pasar": pasar(X, t),
           "disclaimer": "Bukan rekomendasi investasi."}
    if "--uji" in sys.argv:
        print(json.dumps({a: b for a, b in out.items() if a not in ("groups", "riwayat", "spark", "konteks", "riil")}, ensure_ascii=False, indent=1)[:6000])
    if lama:
        banding = lambda z: {a: b for a, b in z.items() if a != "generated_at"}  # noqa: E731
        if banding(lama) == banding(out):
            print("tidak ada perubahan")
            return
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"OK {t} skor {s:.2f} ({zone(s)}), bobot {w}%, " + ", ".join(f"{a} {b}" for a, b in g.items()) + f"; indikator {len(o)}/13; riwayat {len(R)} pekan")


if __name__ == "__main__":
    main()
