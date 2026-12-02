#!/usr/bin/env python3
"""Buat data/macro.json untuk halaman Makroekonomi.

Tahap awal: sebagian besar angka adalah CONTOH (sample=true) dan ditampilkan dengan
label "Contoh" di aplikasi. Indikator yang sudah punya data nyata ber-sumber (dari
data/fng.json) ditandai sample=false. VIX diisi live di aplikasi dari data/harga.json.
Nanti setiap indikator diganti oleh adapter sumber resmi (BPS, BI, Kemenkeu, FRED,
World Bank, IMF) dengan bentuk data yang sama.
"""
import json, math

M = ["Des 25", "Jan 26", "Feb 26", "Mar 26", "Apr 26", "Mei 26", "Jun 26", "Jul 26", "Agu 26", "Sep 26", "Okt 26", "Nov 26"]
Q = ["Q4 24", "Q1 25", "Q2 25", "Q3 25", "Q4 25", "Q1 26", "Q2 26", "Q3 26"]


def wave(base, amp, n=12, drift=0.0, ph=0.0, nd=2):
    return [round(base + amp * math.sin(i / 1.9 + ph) + drift * i, nd) for i in range(n)]


def kpi(key, label, unit, series, period, source, sample=True, prelim=False, better="up", fmt=2, note=""):
    v, p = series[-1], series[-2]
    return {"key": key, "label": label, "unit": unit, "value": v, "prev": p, "change": round(v - p, 4),
            "period": period, "source": source, "sample": sample, "prelim": prelim, "better": better,
            "dec": fmt, "spark": series, "note": note}


fng = json.load(open("data/fng.json", encoding="utf-8"))
ind = {i["name"]: i for g in fng["groups"] for i in g["indicators"]}

# ---------------- Indonesia ----------------
pdb = [4.91, 4.87, 5.12, 5.04, 5.02, 4.98, 5.05, 5.01]
infl = wave(2.2, 0.5, ph=0.3)
core = wave(2.3, 0.2, ph=1.0)
bi = [6.0, 6.0, 5.75, 5.75, 5.75, 5.5, 5.5, 5.5, 5.5, 5.75, 5.75, 5.75]
kurs = wave(17200, 300, drift=90, nd=0)
kurs[-1] = 18360.0
cad = wave(150.5, 2.0, drift=-0.3, nd=1)
cad[-1], cad[-2] = 146.8, 146.3
nd = wave(3.2, 1.0, ph=0.5)
pmi = wave(50.2, 1.4, ph=0.9, nd=1)
ikk = wave(118, 5, ph=0.2, nd=1)
tpt = [4.91, 4.76, 4.82, 4.85]
apbn = wave(-1.6, 0.6, ph=2.0)
ysbn = wave(7.0, 0.25, drift=0.06, nd=3)
ysbn[-1] = 7.786

src = {"bps": "BPS", "bi": "Bank Indonesia", "kemenkeu": "Kemenkeu", "sp": "S&P Global"}
ID = {
    "title": "Makroekonomi Indonesia",
    "lead": "Indikator domestik utama: pertumbuhan, harga, suku bunga, nilai tukar, eksternal, dan fiskal.",
    "kpis": [
        kpi("pdb", "PDB (yoy)", "%", pdb, "Q3 2026", src["bps"]),
        kpi("ihk", "Inflasi IHK (yoy)", "%", infl, "Nov 2026", src["bps"], better="down"),
        kpi("inti", "Inflasi inti (yoy)", "%", core, "Nov 2026", src["bps"], better="down"),
        kpi("birate", "BI-Rate", "%", bi, "Nov 2026", src["bi"], better="none"),
        kpi("kurs", "Kurs USD/IDR", "Rp", kurs, "1 Des 2026", ind["Tekanan rupiah"]["source"], sample=False, better="down", fmt=0,
            note=ind["Tekanan rupiah"]["url"]),
        kpi("cadev", "Cadangan devisa", "US$ mlr", cad, "Okt 2026", "Bank Indonesia", sample=False, fmt=1,
            note=ind["Cadangan devisa"]["url"]),
        kpi("nd", "Neraca perdagangan", "US$ mlr", nd, "Okt 2026", src["bps"], prelim=True),
        kpi("pmi", "PMI Manufaktur", "indeks", pmi, "Nov 2026", src["sp"], fmt=1),
        kpi("ikk", "Indeks Keyakinan Konsumen", "indeks", ikk, "Okt 2026", src["bi"], fmt=1),
        kpi("tpt", "Tingkat pengangguran (TPT)", "%", tpt, "Agu 2026", src["bps"], better="down"),
        kpi("apbn", "Defisit APBN", "% PDB", apbn, "Okt 2026", src["kemenkeu"], prelim=True),
        kpi("sbn10", "Yield SBN 10 tahun", "%", ysbn, "1 Des 2026", ind["Yield SBN 10 tahun"]["source"], sample=False, better="down", fmt=3,
            note=ind["Yield SBN 10 tahun"]["url"]),
    ],
    "charts": [
        {"id": "pdb", "title": "Pertumbuhan PDB", "unit": "% yoy, kuartalan", "type": "bar", "labels": Q,
         "series": [{"name": "PDB yoy", "values": pdb}], "source": "BPS", "sample": True},
        {"id": "infl", "title": "Inflasi vs BI-Rate", "unit": "%, bulanan", "type": "line", "labels": M,
         "series": [{"name": "Inflasi IHK", "values": infl}, {"name": "BI-Rate", "values": bi}], "source": "BPS, Bank Indonesia", "sample": True},
        {"id": "nd", "title": "Neraca perdagangan", "unit": "US$ miliar, bulanan", "type": "bar", "labels": M,
         "series": [{"name": "Surplus/defisit", "values": nd}], "source": "BPS", "sample": True},
        {"id": "kurs", "title": "Kurs vs cadangan devisa", "unit": "Rp per US$ (kiri) · US$ miliar (kanan)", "type": "line", "labels": M,
         "series": [{"name": "USD/IDR", "values": kurs}, {"name": "Cadangan devisa", "values": cad, "axis": "r"}], "source": "Bank Indonesia, Refinitiv", "sample": True},
        {"id": "apbn", "title": "Defisit APBN", "unit": "% PDB, kumulatif", "type": "bar", "labels": M,
         "series": [{"name": "Defisit APBN", "values": apbn}], "source": "Kemenkeu", "sample": True},
        {"id": "pmi", "title": "PMI vs Indeks Keyakinan Konsumen", "unit": "indeks (PMI kiri, IKK kanan)", "type": "line", "labels": M,
         "series": [{"name": "PMI Manufaktur", "values": pmi}, {"name": "IKK", "values": ikk, "axis": "r"}], "source": "S&P Global, Bank Indonesia", "sample": True, "ref": 50},
    ],
    "calendar": [
        {"date": "2026-12-01", "name": "Inflasi November 2026", "publisher": "BPS"},
        {"date": "2026-12-07", "name": "Cadangan devisa November 2026", "publisher": "Bank Indonesia"},
        {"date": "2026-12-15", "name": "Neraca perdagangan November 2026", "publisher": "BPS"},
        {"date": "2026-12-17", "name": "Rapat Dewan Gubernur (BI-Rate)", "publisher": "Bank Indonesia"},
        {"date": "2026-12-22", "name": "Realisasi APBN s.d. November 2026", "publisher": "Kemenkeu"},
    ],
    "meaning": "Contoh ringkasan: rupiah di dekat rekor terlemah dan yield SBN 10 tahun di level tertinggi sejak 2020 menunjukkan tekanan eksternal yang masih kuat. Selama inflasi tetap rendah, BI punya ruang untuk menjaga stabilitas rupiah tanpa harus agresif menaikkan suku bunga. Ringkasan ini akan diganti analisis berbasis data resmi.",
    "sources": [{"name": "BPS", "url": "https://www.bps.go.id"}, {"name": "Bank Indonesia", "url": "https://www.bi.go.id"},
                {"name": "Kemenkeu", "url": "https://www.kemenkeu.go.id"}, {"name": "CNBC Indonesia (kurs, yield SBN)", "url": ind["Yield SBN 10 tahun"]["url"]}],
}

# ---------------- Global ----------------
ffr = [4.5, 4.5, 4.25, 4.25, 4.25, 4.0, 4.0, 4.0, 3.75, 3.75, 3.75, 3.75]
ust = wave(4.6, 0.2, drift=0.04, nd=2)
ust[-1] = 5.06
dxy = wave(103, 2.5, drift=0.3, nd=1)
vix = wave(17, 3, nd=2)
cn = wave(49.8, 0.8, ph=0.4, nd=1)
gl = wave(50.1, 0.6, ph=1.1, nd=1)
brent = wave(74, 6, ph=0.7, nd=1)
coal = wave(118, 10, ph=1.4, nd=1)
cpo = wave(4050, 250, ph=0.2, nd=0)
nik = wave(15800, 700, ph=2.1, nd=0)
cds = wave(92, 15, drift=1.2, nd=0)
cpi = wave(2.8, 0.3, ph=0.6, nd=1)

GL = {
    "title": "Makroekonomi Global",
    "lead": "Faktor eksternal yang menekan atau menopang ekonomi dan pasar Indonesia.",
    "kpis": [
        kpi("ffr", "Fed Funds Rate (atas)", "%", ffr, "Nov 2026", "Federal Reserve", better="none"),
        kpi("ust", "Yield UST 10 tahun", "%", ust, "1 Des 2026", "CNBC Indonesia", sample=False, better="down", note=ind["Yield SBN 10 tahun"]["url"]),
        kpi("dxy", "Indeks Dolar (DXY)", "indeks", dxy, "Nov 2026", "ICE", better="down", fmt=1),
        kpi("vix", "VIX", "indeks", vix, "Harian", "Cboe", better="down"),
        kpi("pmicn", "PMI Tiongkok", "indeks", cn, "Nov 2026", "NBS Tiongkok", fmt=1),
        kpi("pmigl", "PMI Global", "indeks", gl, "Nov 2026", "S&P Global", fmt=1),
        kpi("brent", "Brent", "US$/barel", brent, "Nov 2026", "ICE", better="none", fmt=1),
        kpi("coal", "Batu bara Newcastle", "US$/ton", coal, "Nov 2026", "ICE Newcastle", better="none", fmt=1),
        kpi("cpo", "CPO", "MYR/ton", cpo, "Nov 2026", "Bursa Malaysia", better="none", fmt=0),
        kpi("nikel", "Nikel LME", "US$/ton", nik, "Nov 2026", "LME", better="none", fmt=0),
        kpi("cds", "CDS Indonesia 5 tahun", "bps", cds, "Nov 2026", "Refinitiv", better="down", fmt=0),
        kpi("cpius", "CPI AS (yoy)", "%", cpi, "Okt 2026", "BLS", better="down", fmt=1),
    ],
    "charts": [
        {"id": "dxy", "title": "DXY vs yield UST 10 tahun", "unit": "indeks (kiri) · % (kanan)", "type": "line", "labels": M,
         "series": [{"name": "DXY", "values": dxy}, {"name": "UST 10Y", "values": ust, "axis": "r"}], "source": "ICE, US Treasury", "sample": True},
        {"id": "kom", "title": "Komoditas utama", "unit": "indeks, Des 2025 = 100", "type": "line", "labels": M,
         "series": [{"name": n, "values": [round(v / s[0] * 100, 1) for v in s]} for n, s in
                    [("Brent", brent), ("Batu bara", coal), ("CPO", cpo), ("Nikel", nik)]], "source": "ICE, Bursa Malaysia, LME", "sample": True, "ref": 100},
        {"id": "pmi", "title": "PMI Tiongkok vs global", "unit": "indeks, 50 = batas ekspansi", "type": "line", "labels": M,
         "series": [{"name": "PMI Tiongkok", "values": cn}, {"name": "PMI global", "values": gl}], "source": "NBS, S&P Global", "sample": True, "ref": 50},
        {"id": "brent", "title": "Minyak Brent", "unit": "US$ per barel", "type": "line", "labels": M,
         "series": [{"name": "Brent", "values": brent}], "source": "ICE", "sample": True},
        {"id": "vix", "title": "VIX vs CDS Indonesia", "unit": "indeks (kiri) · bps (kanan)", "type": "line", "labels": M,
         "series": [{"name": "VIX", "values": vix}, {"name": "CDS 5Y", "values": cds, "axis": "r"}], "source": "Cboe, Refinitiv", "sample": True},
        {"id": "cpi", "title": "CPI AS vs Fed Funds Rate", "unit": "%", "type": "line", "labels": M,
         "series": [{"name": "CPI AS yoy", "values": cpi}, {"name": "Fed Funds Rate", "values": ffr}], "source": "BLS, Federal Reserve", "sample": True},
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
    "meaning": "Contoh ringkasan: yield UST 10 tahun di atas 5% membuat selisih imbal hasil dengan SBN menyempit, sehingga aliran modal asing ke Indonesia cenderung tertahan. Di sisi lain, permintaan Tiongkok yang lemah menekan harga batu bara dan nikel, yang menjadi andalan ekspor. Ringkasan ini akan diganti analisis berbasis data resmi.",
    "sources": [{"name": "FRED (Federal Reserve Bank of St. Louis)", "url": "https://fred.stlouisfed.org"}, {"name": "World Bank Commodity Prices", "url": "https://www.worldbank.org/en/research/commodity-markets"},
                {"name": "IMF Data", "url": "https://data.imf.org"}, {"name": "Cboe VIX", "url": "https://www.cboe.com/tradable_products/vix/"}],
}

out = {"updated": "2026-12-02", "note": "Sebagian besar angka di halaman ini masih CONTOH untuk tahap desain dan belum boleh dipakai sebagai data. Indikator tanpa label Contoh sudah memakai data nyata bersumber.",
       "calendar_note": "Tanggal rilis adalah perkiraan; cek kalender resmi penerbit.", "id": ID, "global": GL}
json.dump(out, open("data/macro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", len(ID["kpis"]), len(GL["kpis"]))
