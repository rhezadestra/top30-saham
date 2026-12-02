#!/usr/bin/env python3
"""Buat data/macro.json untuk halaman Makroekonomi.

Tahap awal: sebagian besar angka adalah CONTOH (sample=true) dan ditampilkan dengan
label "Contoh" di aplikasi. Indikator yang sudah punya data nyata ber-sumber (dari
data/fng.json) ditandai sample=false. VIX diisi live di aplikasi dari data/harga.json.
Nanti setiap indikator diganti oleh adapter sumber resmi (BPS, BI, Kemenkeu, FRED,
World Bank, IMF) dengan bentuk data yang sama.
"""
import json, math

import random
from datetime import date, timedelta

END = date(2026, 12, 1)
START = date(2021, 12, 1)
RND = random.Random(7)


def _bdays():
    d, out = START, []
    while d <= END:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _months(n=60):
    y, m, out = 2026, 11, []
    for _ in range(n):
        out.append(date(y, m, 1).isoformat())
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


DAYS, MONTHS = _bdays(), _months()


def walk(n, start, end, vol, nd=2, lo=None):
    """Random walk dari start ke end (brownian bridge) — DATA CONTOH."""
    x, out = 0.0, []
    steps = [RND.gauss(0, vol) for _ in range(n)]
    cum = []
    for st in steps:
        x += st
        cum.append(x)
    for i, c in enumerate(cum):
        v = start + (end - start) * i / (n - 1) + c - cum[-1] * i / (n - 1)
        if lo is not None:
            v = max(lo, v)
        out.append(round(v, nd))
    return out


def ser(freq, vals, name, axis=None):
    d = {"name": name, "freq": freq, "values": vals}
    if axis:
        d["axis"] = axis
    return d


def monthly_from_daily(vals):
    """Nilai akhir bulan dari seri harian (untuk sparkline 12 bulan)."""
    last = {}
    for t, v in zip(DAYS, vals):
        last[t[:7]] = v
    return [last[k] for k in sorted(last)]


def kpi(key, label, unit, series, period, source, sample=True, prelim=False, better="up", fmt=2, note="", ts=None):
    v, p = series[-1], series[-2]
    return {"ts": {"freq": ts[0], "values": ts[1]} if ts else None, "key": key, "label": label, "unit": unit, "value": v, "prev": p, "change": round(v - p, 4),
            "period": period, "source": source, "sample": sample, "prelim": prelim, "better": better,
            "dec": fmt, "spark": series, "note": note}


fng = json.load(open("data/fng.json", encoding="utf-8"))
ind = {i["name"]: i for g in fng["groups"] for i in g["indicators"]}
nD, nM = len(DAYS), len(MONTHS)
QS = [m for m in MONTHS if int(m[5:7]) in (1, 4, 7, 10)][:-1]  # awal kuartal, s.d. Q3 2026
nQ = len(QS)

# ---------------- Indonesia (seri waktu CONTOH, kecuali titik terakhir yang bersumber) ----------------
pdb = walk(nQ, 5.0, 5.01, 0.08)
infl = walk(nM, 1.9, 2.3, 0.25, lo=0.5)
core = walk(nM, 2.6, 2.4, 0.08)
bi = [round(round(v * 4) / 4, 2) for v in walk(nM, 3.5, 5.75, 0.12, lo=3.5)]
kurs = walk(nD, 14300, 18360, 22, nd=0)
cad = walk(nM, 144.9, 146.8, 1.2, nd=1)
cad[-2] = 146.3
nd = walk(nM, 1.0, 3.2, 0.9)
pmi = walk(nM, 53.5, 50.6, 0.9, nd=1)
ikk = walk(nM, 118.3, 116.0, 2.5, nd=1)
tpt = [4.91, 4.76, 4.82, 4.85]
apbn = walk(nM, -4.6, -1.9, 0.25)
ysbn = walk(nD, 6.4, 7.786, 0.025, nd=3)

src = {"bps": "BPS", "bi": "Bank Indonesia", "kemenkeu": "Kemenkeu", "sp": "S&P Global"}
ID = {
    "title": "Makroekonomi Indonesia",
    "lead": "Indikator domestik utama: pertumbuhan, harga, suku bunga, nilai tukar, eksternal, dan fiskal.",
    "kpis": [
        kpi("pdb", "PDB (yoy)", "%", pdb, "Q3 2026", src["bps"], ts=("q", pdb)),
        kpi("ihk", "Inflasi IHK (yoy)", "%", infl[-12:], "Nov 2026", src["bps"], better="down", ts=("m", infl)),
        kpi("inti", "Inflasi inti (yoy)", "%", core[-12:], "Nov 2026", src["bps"], better="down", ts=("m", core)),
        kpi("birate", "BI-Rate", "%", bi[-12:], "Nov 2026", src["bi"], better="none", ts=("m", bi)),
        kpi("kurs", "Kurs USD/IDR", "Rp", monthly_from_daily(kurs)[-12:], "1 Des 2026", ind["Tekanan rupiah"]["source"], sample=False, better="down", fmt=0,
            note=ind["Tekanan rupiah"]["url"], ts=("d", kurs)),
        kpi("cadev", "Cadangan devisa", "US$ mlr", cad[-12:], "Okt 2026", "Bank Indonesia", sample=False, fmt=1,
            note=ind["Cadangan devisa"]["url"], ts=("m", cad)),
        kpi("nd", "Neraca perdagangan", "US$ mlr", nd[-12:], "Okt 2026", src["bps"], prelim=True, ts=("m", nd)),
        kpi("pmi", "PMI Manufaktur", "indeks", pmi[-12:], "Nov 2026", src["sp"], fmt=1, ts=("m", pmi)),
        kpi("ikk", "Indeks Keyakinan Konsumen", "indeks", ikk[-12:], "Okt 2026", src["bi"], fmt=1, ts=("m", ikk)),
        kpi("tpt", "Tingkat pengangguran (TPT)", "%", tpt, "Agu 2026", src["bps"], better="down"),
        kpi("apbn", "Defisit APBN", "% PDB", apbn[-12:], "Okt 2026", src["kemenkeu"], prelim=True, ts=("m", apbn)),
        kpi("sbn10", "Yield SBN 10 tahun", "%", monthly_from_daily(ysbn)[-12:], "1 Des 2026", ind["Yield SBN 10 tahun"]["source"], sample=False, better="down", fmt=3,
            note=ind["Yield SBN 10 tahun"]["url"], ts=("d", ysbn)),
    ],
    "charts": [
        {"id": "pdb", "title": "Pertumbuhan PDB", "unit": "% yoy, kuartalan", "type": "bar", "series": [ser("q", pdb, "PDB yoy")], "source": "BPS", "sample": True},
        {"id": "infl", "title": "Inflasi vs BI-Rate", "unit": "%, bulanan", "type": "line",
         "series": [ser("m", infl, "Inflasi IHK"), ser("m", bi, "BI-Rate")], "source": "BPS, Bank Indonesia", "sample": True},
        {"id": "nd", "title": "Neraca perdagangan", "unit": "US$ miliar, bulanan", "type": "bar", "series": [ser("m", nd, "Surplus/defisit")], "source": "BPS", "sample": True},
        {"id": "kurs", "title": "Kurs vs cadangan devisa", "unit": "Rp per US$, harian (kiri) · US$ miliar, bulanan (kanan)", "type": "line",
         "series": [ser("d", kurs, "USD/IDR"), ser("m", cad, "Cadangan devisa", "r")], "source": "Bank Indonesia, Refinitiv", "sample": True},
        {"id": "apbn", "title": "Defisit APBN", "unit": "% PDB, kumulatif bulanan", "type": "bar", "series": [ser("m", apbn, "Defisit APBN")], "source": "Kemenkeu", "sample": True},
        {"id": "pmi", "title": "PMI vs Indeks Keyakinan Konsumen", "unit": "indeks, bulanan (PMI kiri, IKK kanan)", "type": "line",
         "series": [ser("m", pmi, "PMI Manufaktur"), ser("m", ikk, "IKK", "r")], "source": "S&P Global, Bank Indonesia", "sample": True, "ref": 50},
    ],
    "calendar": [
        {"date": "2026-12-01", "name": "Inflasi November 2026", "publisher": "BPS"},
        {"date": "2026-12-07", "name": "Cadangan devisa November 2026", "publisher": "Bank Indonesia"},
        {"date": "2026-12-15", "name": "Neraca perdagangan November 2026", "publisher": "BPS"},
        {"date": "2026-12-17", "name": "Rapat Dewan Gubernur (BI-Rate)", "publisher": "Bank Indonesia"},
        {"date": "2026-12-22", "name": "Realisasi APBN s.d. November 2026", "publisher": "Kemenkeu"},
    ],
    "meaning": "Tekanan terhadap ekonomi Indonesia saat ini terutama datang dari luar. Rupiah di Rp18.360 per dolar AS (1 Des 2026), dekat rekor terlemah sepanjang masa, dan yield SBN 10 tahun 7,786%, tertinggi sejak 2020. Bantalan masih cukup: cadangan devisa US$146,8 miliar (Okt 2026) setara 5,3 bulan impor.",
    "sources": [{"name": "CNBC Indonesia: rupiah terlemah sepanjang masa", "url": ind["Tekanan rupiah"]["url"]},
                {"name": "CNBC Indonesia: kurs dan yield SBN 1 Des 2026", "url": ind["Yield SBN 10 tahun"]["url"]},
                {"name": "Katadata: yield SBN tertinggi sejak 2020", "url": ind["Yield SBN 10 tahun"]["also"][0]["url"]},
                {"name": "Bank Indonesia: cadangan devisa Oktober 2026", "url": ind["Cadangan devisa"]["url"]}],
}

# ---------------- Global ----------------
ffr = [round(round(v * 4) / 4, 2) for v in walk(nM, 0.25, 3.75, 0.2, lo=0.25)]
ust = walk(nD, 1.45, 5.06, 0.04)
dxy = walk(nD, 96, 105.1, 0.35, nd=1)
vix = walk(nD, 21, 19.6, 0.9, lo=10)
cn = walk(nM, 50.3, 49.7, 0.5, nd=1)
gl = walk(nM, 54.0, 50.4, 0.5, nd=1)
brent = walk(nD, 73, 75.2, 1.3, nd=1, lo=40)
coal = walk(nD, 150, 125.9, 3.5, nd=1, lo=50)
cpo = walk(nD, 4900, 3978, 60, nd=0, lo=2000)
nik = walk(nD, 20000, 16500, 230, nd=0, lo=8000)
cds = walk(nD, 85, 98, 1.6, nd=0, lo=40)
cpi = walk(nM, 6.8, 2.8, 0.35, nd=1, lo=0)

GL = {
    "title": "Makroekonomi Global",
    "lead": "Faktor eksternal yang menekan atau menopang ekonomi dan pasar Indonesia.",
    "kpis": [
        kpi("ffr", "Fed Funds Rate (atas)", "%", ffr[-12:], "Nov 2026", "Federal Reserve", better="none", ts=("m", ffr)),
        kpi("ust", "Yield UST 10 tahun", "%", monthly_from_daily(ust)[-12:], "1 Des 2026", "CNBC Indonesia", sample=False, better="down", note=ind["Yield SBN 10 tahun"]["url"], ts=("d", ust)),
        kpi("dxy", "Indeks Dolar (DXY)", "indeks", monthly_from_daily(dxy)[-12:], "Nov 2026", "ICE", better="down", fmt=1, ts=("d", dxy)),
        kpi("vix", "VIX", "indeks", monthly_from_daily(vix)[-12:], "Harian", "Cboe", better="down", ts=("d", vix)),
        kpi("pmicn", "PMI Tiongkok", "indeks", cn[-12:], "Nov 2026", "NBS Tiongkok", fmt=1, ts=("m", cn)),
        kpi("pmigl", "PMI Global", "indeks", gl[-12:], "Nov 2026", "S&P Global", fmt=1, ts=("m", gl)),
        kpi("brent", "Brent", "US$/barel", monthly_from_daily(brent)[-12:], "Nov 2026", "ICE", better="none", fmt=1, ts=("d", brent)),
        kpi("coal", "Batu bara Newcastle", "US$/ton", monthly_from_daily(coal)[-12:], "Nov 2026", "ICE Newcastle", better="none", fmt=1, ts=("d", coal)),
        kpi("cpo", "CPO", "MYR/ton", monthly_from_daily(cpo)[-12:], "Nov 2026", "Bursa Malaysia", better="none", fmt=0, ts=("d", cpo)),
        kpi("nikel", "Nikel LME", "US$/ton", monthly_from_daily(nik)[-12:], "Nov 2026", "LME", better="none", fmt=0, ts=("d", nik)),
        kpi("cds", "CDS Indonesia 5 tahun", "bps", monthly_from_daily(cds)[-12:], "Nov 2026", "Refinitiv", better="down", fmt=0, ts=("d", cds)),
        kpi("cpius", "CPI AS (yoy)", "%", cpi[-12:], "Okt 2026", "BLS", better="down", fmt=1, ts=("m", cpi)),
    ],
    "charts": [
        {"id": "dxy", "title": "DXY vs yield UST 10 tahun", "unit": "indeks (kiri) · % (kanan), harian", "type": "line",
         "series": [ser("d", dxy, "DXY"), ser("d", ust, "UST 10Y", "r")], "source": "ICE, US Treasury", "sample": True},
        {"id": "kom", "title": "Komoditas utama", "unit": "indeks, awal rentang = 100, harian", "type": "line", "rebase": True,
         "series": [ser("d", brent, "Brent"), ser("d", coal, "Batu bara"), ser("d", cpo, "CPO"), ser("d", nik, "Nikel")], "source": "ICE, Bursa Malaysia, LME", "sample": True, "ref": 100},
        {"id": "pmi", "title": "PMI Tiongkok vs global", "unit": "indeks, bulanan, 50 = batas ekspansi", "type": "line",
         "series": [ser("m", cn, "PMI Tiongkok"), ser("m", gl, "PMI global")], "source": "NBS, S&P Global", "sample": True, "ref": 50},
        {"id": "brent", "title": "Minyak Brent", "unit": "US$ per barel, harian", "type": "line", "series": [ser("d", brent, "Brent")], "source": "ICE", "sample": True},
        {"id": "vix", "title": "VIX vs CDS Indonesia", "unit": "indeks (kiri) · bps (kanan), harian", "type": "line",
         "series": [ser("d", vix, "VIX"), ser("d", cds, "CDS 5Y", "r")], "source": "Cboe, Refinitiv", "sample": True},
        {"id": "cpi", "title": "CPI AS vs Fed Funds Rate", "unit": "%, bulanan", "type": "line",
         "series": [ser("m", cpi, "CPI AS yoy"), ser("m", ffr, "Fed Funds Rate")], "source": "BLS, Federal Reserve", "sample": True},
    ],
    "flow": [
        ["The Fed", "DXY dan yield UST", "Aliran modal asing", "Rupiah dan SBN"],
        ["Permintaan Tiongkok", "Harga komoditas", "Ekspor Indonesia", "Neraca dagang"],
    ],
    "calendar": [
        {"date": "2026-12-04", "name": "Nonfarm Payrolls (NFP) November", "publisher": "BLS (AS)"},
        {"date": "2026-12-09", "name": "Keputusan FOMC", "publisher": "Federal Reserve"},
        {"date": "2026-12-10", "name": "CPI AS November", "publisher": "BLS (AS)"},
        {"date": "2026-12-17", "name": "Keputusan suku bunga ECB", "publisher": "European Central Bank"},
        {"date": "2026-12-31", "name": "PMI Tiongkok Desember", "publisher": "NBS Tiongkok"},
    ],
    "meaning": "Lingkungan global belum ramah bagi aset Indonesia. Yield US Treasury 10 tahun di 5,06% (1 Des 2026) membuat selisihnya dengan SBN tinggal sekitar 273 bps, sehingga daya tarik obligasi Indonesia bagi asing berkurang. Hasilnya terlihat di pasar saham: asing mencatat jual bersih Rp10,22 triliun dalam sebulan (17 Okt–17 Nov 2026).",
    "sources": [{"name": "CNBC Indonesia: yield UST dan SBN 1 Des 2026", "url": ind["Yield SBN 10 tahun"]["url"]},
                {"name": "Investing.com: selisih yield SBN dan Treasury", "url": ind["Spread SBN 10Y vs US Treasury 10Y"]["url"]},
                {"name": "KabarBursa: asing jual bersih Rp10,22 T", "url": ind["Net foreign saham ±1 bulan terakhir"]["url"]}],
}

out = {"updated": "2026-12-02", "note": "Sebagian besar angka di halaman ini masih CONTOH untuk tahap desain dan belum boleh dipakai sebagai data. Indikator tanpa label Contoh sudah memakai data nyata bersumber.",
       "calendar_note": "Tanggal rilis adalah perkiraan; cek kalender resmi penerbit.",
       "axes": {"d": DAYS, "m": MONTHS, "q": QS}, "id": ID, "global": GL}
json.dump(out, open("data/macro.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("OK", nD, nM, nQ, len(pdb))
