#!/usr/bin/env python3
"""Seri harian untuk Indonesia Macro Fear & Greed: data/fng/harian.json (dijalankan GitHub Actions, tanpa token).

Isi: {"updated", "s": {kunci: {"n", "src", "url", "p": [[tanggal, nilai], ...]}}}
  kurs   JISDOR             bi.go.id/id/statistik/indikator (hanya nilai terakhir; riwayat dari data/fng/riwayat.json)
         Yahoo IDR=X tidak dipakai: banyak titik salah pada Nov-Des 2026
  kripto Crypto Fear & Greed api.alternative.me (konteks saja)
  ust    US Treasury 10Y    Yahoo Finance ^TNX
  dxy    indeks dolar       Yahoo Finance DX-Y.NYB
  vix    VIX                Yahoo Finance ^VIX
  hy     spread obligasi berisiko AS (OAS, %)   FRED BAMLH0A0HYM2
  srbi   setelmen neto nonresiden di SRBI sejak awal tahun + transaksi neto pekan terakhir   bi.go.id/id/statistik/indikator
  sbn    kepemilikan nonresiden di SBN rupiah (Rp triliun, harian)   PDF DJPPR Kemenkeu, jumlah tiap kolom diperiksa
  sbn10  yield SBN 10 tahun TradingView TVC:ID10Y (hanya nilai terakhir; riwayat dari data/fng/riwayat.json)
Seri yang gagal diambil dibiarkan seperti semula. Tidak ada angka tebakan. Pustaka standar + pypdf (hanya untuk PDF DJPPR).
Pakai: python3 scripts/update_fng_harian.py
"""
import csv
import html
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "fng", "harian.json")
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BATAS = 1300  # titik per seri (sekitar 5 tahun)
YAHOO = {
    "ust": ("%5ETNX", "US Treasury 10Y", 3, (0.2, 20)),
    "dxy": ("DX-Y.NYB", "DXY", 2, (60, 180)),
    "vix": ("%5EVIX", "VIX", 2, (5, 150)),
}


def get(url, data=None, headers=None, t=30):
    r = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(r, timeout=t) as f:
        return f.read()


def yahoo(sym, dec, lim):
    err = None
    for h in ("query1", "query2"):
        try:
            j = json.loads(get(f"https://{h}.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=5y&includePrePost=false"))
            r = j["chart"]["result"][0]
            off = r["meta"].get("gmtoffset") or 0
            out = {}
            for ts, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
                if c is None or not (lim[0] <= c <= lim[1]):
                    continue
                d = datetime.fromtimestamp(ts + off, timezone.utc)
                if d.weekday() < 5:
                    out[d.strftime("%Y-%m-%d")] = round(c, dec) if dec else round(c)
            if len(out) > 100:
                return out
            err = f"hanya {len(out)} titik"
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
    raise RuntimeError(err)


def fred(seri):
    out = {}
    teks = None
    for ua in ("destranomic-bot/1.0 (+https://github.com/rhezadestra/top30-saham)", "python-urllib/3"):
        try:
            teks = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={seri}", headers={"User-Agent": ua, "Accept": "text/csv"}, t=40).decode()
            break
        except Exception as e:  # noqa: BLE001
            salah = f"{type(e).__name__}: {e}"
    if teks is None:
        raise RuntimeError(salah)
    for row in csv.reader(io.StringIO(teks)):
        try:
            datetime.strptime(row[0], "%Y-%m-%d")
            out[row[0]] = float(row[1])
        except (ValueError, IndexError):
            continue
    if len(out) < 100:
        raise RuntimeError(f"hanya {len(out)} titik")
    return out


def tradingview(sym):
    q = urllib.parse.urlencode({"symbol": sym, "fields": "close,update_mode,time", "no_404": "true"})
    j = json.loads(get("https://scanner.tradingview.com/symbol?" + q, headers={"Origin": "https://www.tradingview.com"}))
    c = j.get("close")
    if not c:
        raise RuntimeError(f"kosong: {j}")
    now = datetime.now(WIB)
    if j.get("time"):
        d = datetime.fromtimestamp(j["time"], WIB)
    else:
        d = now if now.hour >= 17 else now - timedelta(days=1)
    while d.weekday() > 4:
        d -= timedelta(days=1)
    return {d.strftime("%Y-%m-%d"): round(float(c), 3)}


CATATAN = []
BI = "https://www.bi.go.id/id/statistik/indikator/default.aspx"
BULAN = {b: i + 1 for i, b in enumerate("januari februari maret april mei juni juli agustus september oktober november desember".split())}


def bi():
    """SRBI nonresiden dan cadangan devisa dari halaman Indikator Bank Indonesia."""
    h = get(BI, headers={"Accept": "text/html", "Accept-Language": "id"}, t=40).decode("utf-8", "replace")
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[\u200b-\u200d\ufeff\u00a0]", " ", html.unescape(t))
    t = re.sub(r"\s+", " ", t)
    n = lambda x: float(x.replace("−", "-").replace("–", "-").replace(".", "").replace(",", "."))  # noqa: E731
    out = {}
    m = re.search(r"SRBI \(Transaksi Neto Nonresiden ?\) ?([-−–]?) ?Rp ?([\d.,]+) triliun \(periode ([^)]+)\)", t)
    if m:
        out["neto"] = [m[3].strip(), n((m[1] and "-") + m[2])]
    m = re.search(r"SRBI \(Setelmen Neto Nonresiden ?\) ?([-−–]?) ?Rp ?([\d.,]+) triliun \(periode [^)]*?[-–] ?(\d{1,2}) (\w+) (\d{4}) ?\)", t)
    if m and m[4].lower() in BULAN:
        out["ytd"] = [f"{m[5]}-{BULAN[m[4].lower()]:02d}-{int(m[3]):02d}", n((m[1] and "-") + m[2])]
    m = re.search(r"JISDOR ?Rp ?([\d.]+)(?:,\d+)? (\d{1,2}) (\w+) (\d{4})", t)
    if m and m[3].lower()[:3] in BLN and 8000 < n(m[1]) < 40000:
        out["kurs"] = [f"{m[4]}-{BLN[m[3].lower()[:3]]:02d}-{int(m[2]):02d}", round(n(m[1]))]
    if "ytd" not in out:
        raise RuntimeError("angka SRBI tidak ditemukan: " + t[t.find("SRBI") - 60:t.find("SRBI") + 200])
    return out


DJPPR = "https://djppr.kemenkeu.go.id/kepemilikansbndomestikyangdapatdiperdagangkan"
DJ_API = "https://api-djppr.kemenkeu.go.id/web/api/v1/page?url=kepemilikansbndomestikyangdapatdiperdagangkan"
BLN = {b: i + 1 for i, b in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
BLN.update({"mei": 5, "agu": 8, "ags": 8, "agt": 8, "okt": 10, "nop": 11, "des": 12, "peb": 2})


def baca_sbn(b):
    """{tanggal: (nonresiden, bank)} dalam Rp triliun dari satu PDF DJPPR. Tiap kolom diperiksa jumlahnya."""
    from pypdf import PdfReader
    kolom, tgl = [], []
    ang = r"\(?-?[\d.]*\d,\d\d\)?|-(?=\s{2,})"
    n = lambda x: 0.0 if x == "-" else (-1 if "(" in x else 1) * float(x.strip("()").replace(".", "").replace(",", "."))  # noqa: E731
    for h in PdfReader(io.BytesIO(b)).pages:
        t = h.extract_text()
        for d, m, y in re.findall(r"\b(\d{1,2})-([A-Za-z]{3})-(\d{2})\b", t):
            if m.lower() in BLN:
                x = f"20{y}-{BLN[m.lower()]:02d}-{int(d):02d}"
                if x not in tgl:
                    tgl.append(x)
        rows = []
        for ln in t.split("\n"):
            v = [n(x) for x in re.findall(ang, ln + "  ")]
            if len(v) >= 3 and len(v) % 3 == 0:
                rows.append(v[2::3])
        if len(rows) < 15:
            continue
        rows = rows[:15]
        for c in range(len(rows[0])):
            k = [r[c] for r in rows]
            if abs(k[7] - (k[8] + k[9] + k[10] + k[12] + k[13])) > 0.1 or abs(k[14] - (k[0] + k[3] + k[7])) > 0.1:
                raise RuntimeError(f"jumlah kolom tidak cocok: {k}")
            kolom.append((k[10], k[0]))
    if not kolom or len(kolom) != len(tgl):
        raise RuntimeError(f"{len(kolom)} kolom, {len(tgl)} tanggal {tgl[:3]}..{tgl[-2:]}")
    return dict(zip(sorted(tgl), kolom))


def kripto():
    j = json.loads(get("https://api.alternative.me/fng/?limit=30"))
    return {datetime.fromtimestamp(int(x["timestamp"]), timezone.utc).strftime("%Y-%m-%d"): int(x["value"]) for x in j["data"]}


def sbn_asing(punya):
    c = json.loads(get(DJ_API, t=60))["Data"]["PageContentLive"]
    F = [(m[1], m[2]) for m in re.finditer(r'"@deskripsi":"([^"]*)","@link":"([^"]+)"', c.replace('\\"', '"'))]
    F = [(d, u) for d, u in F if re.search(r"(?i)harian", d) and "/media/" in u]
    if not F:
        raise RuntimeError("daftar berkas DJPPR kosong")
    out, salah = {}, []
    banyak = 2 if len(punya) > 60 else 30
    mulai = time.time()
    for d, u in F[:banyak]:
        if time.time() - mulai > 420:
            salah.append("berhenti: waktu habis")
            break
        try:
            out.update(baca_sbn(get(u, t=90)))
        except Exception as e:  # noqa: BLE001
            salah.append(f"{d}: {type(e).__name__} {str(e)[:140]}")
    print("DJPPR", len(F), "berkas,", len(out), "hari", salah)
    global CATATAN
    CATATAN = salah[:6]
    if not out:
        raise RuntimeError("; ".join(salah)[:280])
    return out


def main():
    try:
        lama = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        lama = {"s": {}}
    S, gagal = dict(lama.get("s") or {}), {}

    def isi(k, nama, src, url, f, ganti):
        try:
            baru = f()
        except Exception as e:  # noqa: BLE001
            gagal[k] = str(e)[:200]
            return
        p = {} if ganti else {d: v for d, v in (S.get(k) or {}).get("p", [])}
        p.update(baru)
        S[k] = {"n": nama, "src": src, "url": url, "p": [[d, p[d]] for d in sorted(p)][-BATAS:]}

    for k, (sym, nama, dec, lim) in YAHOO.items():
        isi(k, nama, "Yahoo Finance", "https://finance.yahoo.com/quote/" + sym + "/", lambda s=sym, d=dec, l=lim: yahoo(s, d, l), True)
    isi("hy", "US high yield OAS", "ICE BofA lewat FRED", "https://fred.stlouisfed.org/series/BAMLH0A0HYM2", lambda: fred("BAMLH0A0HYM2"), True)
    isi("sbn10", "SBN 10Y", "TradingView (TVC:ID10Y)", "https://www.tradingview.com/symbols/TVC-ID10Y/", lambda: tradingview("TVC:ID10Y"), False)
    try:
        q = sbn_asing((S.get("sbn") or {}).get("p", []))
        isi("sbn", "Kepemilikan nonresiden di SBN rupiah (Rp T)", "DJPPR Kementerian Keuangan", DJPPR, lambda: {d: v[0] for d, v in q.items()}, False)
        isi("bank", "Kepemilikan bank di SBN rupiah (Rp T)", "DJPPR Kementerian Keuangan", DJPPR, lambda: {d: v[1] for d, v in q.items()}, False)
    except Exception as e:  # noqa: BLE001
        gagal["sbn"] = str(e)[:300]
    isi("kripto", "Crypto Fear & Greed", "alternative.me", "https://alternative.me/crypto/fear-and-greed-index/", kripto, False)
    try:
        b = bi()
        p = {d: v for d, v in (S.get("srbi") or {}).get("p", [])}
        p[b["ytd"][0]] = b["ytd"][1]
        N = {x[0]: x[1] for x in (S.get("srbi") or {}).get("neto", [])}
        if "neto" in b:
            N[b["neto"][0]] = b["neto"][1]
        if "kurs" in b:
            q = {d: v for d, v in (S.get("kurs") or {}).get("p", [])} if "JISDOR" in (S.get("kurs") or {}).get("src", "") else {}
            q[b["kurs"][0]] = b["kurs"][1]
            S["kurs"] = {"n": "USD/IDR", "src": "Bank Indonesia (JISDOR)", "url": "https://www.bi.go.id/id/statistik/informasi-kurs/jisdor/default.aspx", "p": [[d, q[d]] for d in sorted(q)][-BATAS:]}
        else:
            gagal["kurs"] = "JISDOR tidak ditemukan di halaman Indikator"
        S["srbi"] = {"n": "SRBI nonresiden, setelmen neto sejak awal tahun (Rp T)", "src": "Bank Indonesia", "url": BI,
                     "p": [[d, p[d]] for d in sorted(p)][-300:], "neto": [[a, c] for a, c in N.items()][-60:]}
    except Exception as e:  # noqa: BLE001
        gagal["srbi"] = str(e)[:300]
    for k, v in S.items():
        print(k, len(v["p"]), v["p"][0], v["p"][-1])
    if gagal:
        print("GAGAL:", gagal)
    if len(gagal) >= 8:
        sys.exit("semua gagal, berkas tidak ditulis")
    if S == lama.get("s") and gagal == (lama.get("gagal") or {}):
        print("tidak ada perubahan")
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"updated": datetime.now(WIB).isoformat(timespec="seconds"), "gagal": gagal, "catatan": CATATAN, "s": S}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
