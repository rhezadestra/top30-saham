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

src = {"bps": "BPS", "bi": "Bank Indonesia", "kemenkeu": "Ministry of Finance", "sp": "S&P Global"}
ID = {
    "title": "Indonesia Macroeconomy",
    "lead": "Key domestic indicators: growth, prices, interest rates, exchange rate, external and fiscal.",
    "kpis": [
        kpi("pdb", "GDP (yoy)", "%", pdb, "Q3 2026", src["bps"], ts=("q", pdb)),
        kpi("ihk", "CPI inflation (yoy)", "%", infl[-12:], "Nov 2026", src["bps"], better="down", ts=("m", infl)),
        kpi("inti", "Core inflation (yoy)", "%", core[-12:], "Nov 2026", src["bps"], better="down", ts=("m", core)),
        kpi("birate", "BI-Rate", "%", bi[-12:], "Nov 2026", src["bi"], better="none", ts=("m", bi)),
        kpi("kurs", "USD/IDR exchange rate", "Rp", monthly_from_daily(kurs)[-12:], "1 Dec 2026", ind["Tekanan rupiah"]["source"], sample=False, better="down", fmt=0,
            note=ind["Tekanan rupiah"]["url"], ts=("d", kurs)),
        kpi("cadev", "FX reserves", "US$ bn", cad[-12:], "Oct 2026", "Bank Indonesia", sample=False, fmt=1,
            note=ind["Cadangan devisa"]["url"], ts=("m", cad)),
        kpi("nd", "Trade balance", "US$ bn", nd[-12:], "Oct 2026", src["bps"], prelim=True, ts=("m", nd)),
        kpi("pmi", "Manufacturing PMI", "index", pmi[-12:], "Nov 2026", src["sp"], fmt=1, ts=("m", pmi)),
        kpi("ikk", "Consumer Confidence Index", "index", ikk[-12:], "Oct 2026", src["bi"], fmt=1, ts=("m", ikk)),
        kpi("tpt", "Unemployment rate", "%", tpt, "Aug 2026", src["bps"], better="down"),
        kpi("apbn", "State budget deficit", "% of GDP", apbn[-12:], "Oct 2026", src["kemenkeu"], prelim=True, ts=("m", apbn)),
        kpi("sbn10", "10-year government bond yield", "%", monthly_from_daily(ysbn)[-12:], "1 Dec 2026", ind["Yield SBN 10 tahun"]["source"], sample=False, better="down", fmt=3,
            note=ind["Yield SBN 10 tahun"]["url"], ts=("d", ysbn)),
    ],
    "charts": [
        {"id": "pdb", "title": "GDP growth", "unit": "% yoy, quarterly", "type": "bar", "series": [ser("q", pdb, "GDP yoy")], "source": "BPS", "sample": True},
        {"id": "infl", "title": "Inflation vs BI-Rate", "unit": "%, monthly", "type": "line",
         "series": [ser("m", infl, "CPI inflation"), ser("m", bi, "BI-Rate")], "source": "BPS, Bank Indonesia", "sample": True},
        {"id": "nd", "title": "Trade balance", "unit": "US$ billion, monthly", "type": "bar", "series": [ser("m", nd, "Surplus/deficit")], "source": "BPS", "sample": True},
        {"id": "kurs", "title": "Exchange rate vs FX reserves", "unit": "Rp per US$, daily (left) · US$ billion, monthly (right)", "type": "line",
         "series": [ser("d", kurs, "USD/IDR"), ser("m", cad, "FX reserves", "r")], "source": "Bank Indonesia, Refinitiv", "sample": True},
        {"id": "apbn", "title": "State budget deficit", "unit": "% of GDP, cumulative monthly", "type": "bar", "series": [ser("m", apbn, "State budget deficit")], "source": "Ministry of Finance", "sample": True},
        {"id": "pmi", "title": "PMI vs Consumer Confidence Index", "unit": "index, monthly (PMI left, CCI right)", "type": "line",
         "series": [ser("m", pmi, "Manufacturing PMI"), ser("m", ikk, "CCI", "r")], "source": "S&P Global, Bank Indonesia", "sample": True, "ref": 50},
    ],
    "calendar": [
        {"date": "2026-12-01", "name": "November 2026 inflation", "publisher": "BPS"},
        {"date": "2026-12-07", "name": "November 2026 FX reserves", "publisher": "Bank Indonesia"},
        {"date": "2026-12-15", "name": "November 2026 trade balance", "publisher": "BPS"},
        {"date": "2026-12-17", "name": "Board of Governors meeting (BI-Rate)", "publisher": "Bank Indonesia"},
        {"date": "2026-12-22", "name": "State budget realisation through November 2026", "publisher": "Ministry of Finance"},
    ],
    "meaning": "Pressure on Indonesia's economy currently comes mainly from abroad. The rupiah is at Rp18,360 per US dollar (1 Dec 2026), near its weakest ever, and the 10-year government bond yield is 7.786%, the highest since 2020. The cushion is still adequate: FX reserves of US$146.8 billion (Oct 2026) cover 5.3 months of imports.",
    "sources": [{"name": "CNBC Indonesia: rupiah at weakest ever", "url": ind["Tekanan rupiah"]["url"]},
                {"name": "CNBC Indonesia: exchange rate and bond yield, 1 Dec 2026", "url": ind["Yield SBN 10 tahun"]["url"]},
                {"name": "Katadata: bond yield highest since 2020", "url": ind["Yield SBN 10 tahun"]["also"][0]["url"]},
                {"name": "Bank Indonesia: FX reserves, October 2026", "url": ind["Cadangan devisa"]["url"]}],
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
    "title": "Global Macroeconomy",
    "lead": "External factors that weigh on or support the Indonesian economy and markets.",
    "kpis": [
        kpi("ffr", "Fed Funds Rate (upper)", "%", ffr[-12:], "Nov 2026", "Federal Reserve", better="none", ts=("m", ffr)),
        kpi("ust", "10-year UST yield", "%", monthly_from_daily(ust)[-12:], "1 Dec 2026", "CNBC Indonesia", sample=False, better="down", note=ind["Yield SBN 10 tahun"]["url"], ts=("d", ust)),
        kpi("dxy", "US Dollar Index (DXY)", "index", monthly_from_daily(dxy)[-12:], "Nov 2026", "ICE", better="down", fmt=1, ts=("d", dxy)),
        kpi("vix", "VIX", "index", monthly_from_daily(vix)[-12:], "Daily", "Cboe", better="down", ts=("d", vix)),
        kpi("pmicn", "China PMI", "index", cn[-12:], "Nov 2026", "NBS China", fmt=1, ts=("m", cn)),
        kpi("pmigl", "Global PMI", "index", gl[-12:], "Nov 2026", "S&P Global", fmt=1, ts=("m", gl)),
        kpi("brent", "Brent", "US$/barrel", monthly_from_daily(brent)[-12:], "Nov 2026", "ICE", better="none", fmt=1, ts=("d", brent)),
        kpi("coal", "Newcastle coal", "US$/ton", monthly_from_daily(coal)[-12:], "Nov 2026", "ICE Newcastle", better="none", fmt=1, ts=("d", coal)),
        kpi("cpo", "CPO", "MYR/ton", monthly_from_daily(cpo)[-12:], "Nov 2026", "Bursa Malaysia", better="none", fmt=0, ts=("d", cpo)),
        kpi("nikel", "LME nickel", "US$/ton", monthly_from_daily(nik)[-12:], "Nov 2026", "LME", better="none", fmt=0, ts=("d", nik)),
        kpi("gold", "Gold", "US$/troy oz", monthly_from_daily(nik)[-12:], "Dec 2026", "Trading Economics", better="none", fmt=2, ts=("d", nik)),  # kerangka; nilai nyata dari macro_live.json
        kpi("cds", "Indonesia 5-year CDS", "bps", monthly_from_daily(cds)[-12:], "Nov 2026", "Refinitiv", better="down", fmt=0, ts=("d", cds)),
        kpi("cpius", "US CPI (yoy)", "%", cpi[-12:], "Oct 2026", "BLS", better="down", fmt=1, ts=("m", cpi)),
    ],
    "charts": [
        {"id": "dxy", "title": "DXY vs 10-year UST yield", "unit": "index (left) · % (right), daily", "type": "line",
         "series": [ser("d", dxy, "DXY"), ser("d", ust, "UST 10Y", "r")], "source": "ICE, US Treasury", "sample": True},
        {"id": "kom", "title": "Key commodities", "unit": "index, range start = 100, daily", "type": "line", "rebase": True,
         "series": [ser("d", brent, "Brent"), ser("d", coal, "Coal"), ser("d", cpo, "CPO"), ser("d", nik, "Nickel")], "source": "ICE, Bursa Malaysia, LME", "sample": True, "ref": 100},
        {"id": "pmi", "title": "China PMI vs global", "unit": "index, monthly, 50 = expansion threshold", "type": "line",
         "series": [ser("m", cn, "China PMI"), ser("m", gl, "Global PMI")], "source": "NBS, S&P Global", "sample": True, "ref": 50},
        {"id": "brent", "title": "Brent crude", "unit": "US$ per barrel, daily", "type": "line", "series": [ser("d", brent, "Brent")], "source": "ICE", "sample": True},
        {"id": "vix", "title": "VIX vs Indonesia CDS", "unit": "index (left) · bps (right), daily", "type": "line",
         "series": [ser("d", vix, "VIX"), ser("d", cds, "CDS 5Y", "r")], "source": "Cboe, Refinitiv", "sample": True},
        {"id": "cpi", "title": "US CPI vs Fed Funds Rate", "unit": "%, monthly", "type": "line",
         "series": [ser("m", cpi, "US CPI yoy"), ser("m", ffr, "Fed Funds Rate")], "source": "BLS, Federal Reserve", "sample": True},
    ],
    "flow": [
        ["The Fed", "DXY and UST yields", "Foreign capital flows", "Rupiah and bonds"],
        ["China demand", "Commodity prices", "Indonesian exports", "Trade balance"],
    ],
    "calendar": [
        {"date": "2026-12-04", "name": "Nonfarm Payrolls (NFP), November", "publisher": "BLS (US)"},
        {"date": "2026-12-09", "name": "FOMC decision", "publisher": "Federal Reserve"},
        {"date": "2026-12-10", "name": "US CPI, November", "publisher": "BLS (US)"},
        {"date": "2026-12-17", "name": "ECB rate decision", "publisher": "European Central Bank"},
        {"date": "2026-12-31", "name": "China PMI, December", "publisher": "NBS China"},
    ],
    "meaning": "The global environment is not friendly to Indonesian assets. The 10-year US Treasury yield at 5.06% (1 Dec 2026) narrows the spread with Indonesian government bonds to about 273 bps, reducing their appeal to foreign investors. It shows in the equity market: foreigners were net sellers of Rp10.22 trillion over a month (17 Oct to 17 Nov 2026).",
    "sources": [{"name": "CNBC Indonesia: UST and bond yields, 1 Dec 2026", "url": ind["Yield SBN 10 tahun"]["url"]},
                {"name": "Investing.com: bond vs Treasury yield spread", "url": ind["Spread SBN 10Y vs US Treasury 10Y"]["url"]},
                {"name": "KabarBursa: foreigners net sell Rp10.22 trillion", "url": ind["Net foreign saham ±1 bulan terakhir"]["url"]}],
}

SERIES_KPI = {"GDP yoy": "pdb", "CPI inflation": "ihk", "BI-Rate": "birate", "Surplus/deficit": "nd", "USD/IDR": "kurs", "FX reserves": "cadev",
              "State budget deficit": "apbn", "Manufacturing PMI": "pmi", "CCI": "ikk", "DXY": "dxy", "UST 10Y": "ust", "Brent": "brent", "Coal": "coal",
              "CPO": "cpo", "Nickel": "nikel", "Gold": "gold", "China PMI": "pmicn", "Global PMI": "pmigl", "VIX": "vix", "CDS 5Y": "cds", "US CPI yoy": "cpius", "Fed Funds Rate": "ffr"}
for _r in (ID, GL):
    for _c in _r["charts"]:
        for _s in _c["series"]:
            if _s["name"] in SERIES_KPI:
                _s["kpi"] = SERIES_KPI[_s["name"]]

out = {"updated": "2026-12-02", "note": "Most figures on this page are still SAMPLE data for the design stage and must not be used as real data. Indicators without the Sample label use real, sourced data.",
       "calendar_note": "Release dates are estimates; check the publisher's official calendar.",
       "axes": {"d": DAYS, "m": MONTHS, "q": QS}, "id": ID, "global": GL}
json.dump(out, open("data/macro.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("OK", nD, nM, nQ, len(pdb))
