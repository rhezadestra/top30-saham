#!/usr/bin/env python3
"""Angka siap pakai untuk satu laporan riset, dari data/riset_angka.json dan data/riset_harga.json (diisi GitHub Actions).

  python3 scripts/riset_angka.py KODE [PESAING ...]   -> cetak tabel: valuasi tanggal sama, 5 tahun, 8 kuartal, P/E akhir tahun, harga
  python3 scripts/riset_angka.py --industri KODE      -> emiten lain di industri yang sama (untuk memilih pesaing)
grafik(r) dipanggil riset_infografis.py: grafik harga, tahunan, kuartalan, margin, P/E, dan peta harga vs mutu.
Laporan keuangan resmi tetap sumber utama; bila berbeda, pakai laporan resmi dan sebutkan selisihnya.
"""
import json
import os
import statistics
import sys
from datetime import date, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_C = {}
BLN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()


def muat(f):
    if f not in _C:
        p = os.path.join(ROOT, "data", f)
        _C[f] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"items": {}, "updated": ""}
    return _C[f]


ambil = lambda k: muat("riset_angka.json")["items"].get(k)
seri = lambda k: muat("riset_harga.json")["items"].get(k)
tgl = lambda iso: (lambda d: f"{d.day} {BLN[d.month - 1]} {d.year}")(datetime.fromisoformat(iso)) if iso else "?"


def f(v, n=1):
    """Angka gaya Indonesia."""
    if v is None:
        return "data tidak ditemukan"
    s = f"{abs(v):,.{n}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return ("\u2212" if v < 0 and float(f"{abs(v):.{n}f}") else "") + s


rp = lambda v: f(v / 1e12, 2 if abs(v) < 1e13 else 1)  # Rp triliun
pct = lambda a, b: None if not b or a is None or b <= 0 else (a / b - 1) * 100
bagi = lambda a, b, k=100: None if a is None or not b else a / b * k
x_ = lambda v, n=1: "tidak bermakna" if v is None or v <= 0 else f(v, n) + "x"
p_ = lambda v, n=1: "data tidak ditemukan" if v is None else f(v, n) + "%"


def kuartal(k):
    """Label kuartal, terbaru di depan: 3Q26, 2Q26, ..."""
    x = ambil(k)
    q, y = int(x["fiscal_period_current"][-1]), int(x["fiscal_period_current"][:4])
    n = max((len(v) for v in x.get("kuartal", {}).values()), default=0)
    if x["fiscal_period_current"][-2] != "Q":
        return []
    out = []
    for _ in range(n):
        out.append(f"{q}Q{y % 100:02d}")
        q -= 1
        if not q:
            q, y = 4, y - 1
    return out


def pe_tahunan(k):
    """P/E akhir tahun buku: harga penutupan minggu terakhir / laba per saham tahun itu. Tahun rugi dilewati."""
    x, h = ambil(k), seri(k)
    if not x or not h:
        return []
    T, out = x.get("tahun", {}), []
    for y, e in zip(T.get("fiscal_period") or [], T.get("earnings_per_share_basic") or []):
        c = [v for d, v in zip(*h) if d <= f"{y % 100:02d}1231" and d[:2] == f"{y % 100:02d}" and d[2:4] == "12"]
        if c and e:
            out.append((y, c[-1], e, c[-1] / e if e > 0 else None))
    return out[::-1]


def cetak(k, P):
    A = muat("riset_angka.json")
    x = ambil(k)
    if not x:
        sys.exit(k + " tidak ada di data/riset_angka.json")
    print(f"# {k} {x.get('description')} | {x.get('industry')} | mata uang data: {x.get('fundamental_currency_code')} | periode terakhir {x.get('fiscal_period_current')} | data per {tgl(A['updated'])}")
    print("Emiten pelapor dolar sudah dikonversi ke rupiah oleh penyedia data; cocokkan dengan laporan resmi.\n")
    print("## Valuasi, semua dari tanggal yang sama\n| Emiten | Harga | Kap. pasar (Rp T) | P/E | P/E ke depan | P/BV | EV/EBITDA | EV/Pendapatan | P/FCF | Margin kotor/usaha/bersih | ROE | Utang bersih/EBITDA | Imbal hasil dividen | Pertumbuhan pendapatan TTM |\n|" + "---|" * 14)
    for q in [k] + P:
        y = ambil(q)
        if not y:
            print(f"| {q} | data tidak ditemukan |"); continue
        g = lambda c: y.get(c)
        print(f"| {q} | Rp{f(g('close'), 0)} | {rp(g('market_cap_basic') or 0)} | {x_(g('price_earnings_ttm'))} | {x_(g('non_gaap_price_to_earnings_per_share_forecast_next_fy'))} | {x_(g('price_book_fq'), 2)} | {x_(g('enterprise_value_ebitda_ttm'))} | {x_(g('enterprise_value_to_revenue_ttm'), 2)} | {x_(g('price_free_cash_flow_ttm'))} | "
              f"{p_(g('gross_margin_ttm'))} / {p_(g('operating_margin_ttm'))} / {p_(g('net_margin_ttm'))} | {p_(g('return_on_equity_fq'))} | {f(g('net_debt_to_ebitda_fq'), 2)} | {p_(g('dividends_yield_current'))} | {p_(g('total_revenue_yoy_growth_ttm'))} |")
    T, Q = x.get("tahun", {}), x.get("kuartal", {})
    N = {"total_revenue": "Pendapatan", "gross_profit": "Laba kotor", "ebitda": "EBITDA", "net_income": "Laba bersih", "free_cash_flow": "Arus kas bebas", "total_debt": "Utang total", "total_assets": "Aset total"}
    for J, D, L in (("Tahunan", T, [str(y) for y in T.get("fiscal_period") or []]), ("Kuartalan", Q, kuartal(k))):
        print(f"\n## {J} (Rp triliun), terbaru di kiri\n| Pos | " + " | ".join(L) + " |\n|" + "---|" * (len(L) + 1))
        for c, n in N.items():
            if D.get(c):
                print(f"| {n} | " + " | ".join(rp(v) if v is not None else "-" for v in D[c][:len(L)]) + " |")
        for n, a, b in (("Margin kotor %", "gross_profit", "total_revenue"), ("Margin EBITDA %", "ebitda", "total_revenue"), ("Margin bersih %", "net_income", "total_revenue"), ("Arus kas bebas / laba", "free_cash_flow", "net_income")):
            if D.get(a) and D.get(b):
                print(f"| {n} | " + " | ".join(f(bagi(u, v, 100 if "%" in n else 1), 1 if "%" in n else 2) if u is not None and v and (v > 0) else "-" for u, v in zip(D[a], D[b])) + " |")
        for c in ("earnings_per_share_basic", "dps_common_stock_prim_issue"):
            if D.get(c):
                print(f"| {'Laba per saham' if c[0] == 'e' else 'Dividen per saham'} (Rp) | " + " | ".join(f(v, 1) if v is not None else "-" for v in D[c]) + " |")
    r = lambda c, n=1: f(x.get(c), n)
    print(f"\n## Mutu dan neraca (TTM/kuartal terakhir)\nArus kas operasi TTM Rp{rp(x.get('cash_f_operating_activities_ttm') or 0)} T; belanja modal Rp{rp(x.get('capital_expenditures_ttm') or 0)} T; laba TTM Rp{rp(x.get('net_income_ttm') or 0)} T; EBITDA TTM Rp{rp(x.get('ebitda_ttm') or 0)} T; "
          f"utang bersih Rp{rp(x.get('net_debt_fq') or 0)} T; kas Rp{rp(x.get('cash_n_short_term_invest_fq') or 0)} T; ekuitas Rp{rp(x.get('total_equity_fq') or 0)} T; ROE {r('return_on_equity_fq')}%; ROIC {r('return_on_invested_capital_fq')}%; rasio lancar {r('current_ratio_fq', 2)}; Piotroski {r('piotroski_f_score_ttm', 0)}/9; Altman Z {r('altman_z_score_ttm', 2)}; saham beredar {f((x.get('total_shares_outstanding_current') or 0) / 1e9, 2)} miliar; free float {r('float_shares_percent_current')}%; beta 1 tahun {r('beta_1_year', 2)}")
    print(f"## Konsensus pihak lain (bukan penilaian laporan)\n{r('recommendation_total', 0)} analis; rata-rata Rp{r('price_target_average', 0)}, terendah Rp{r('price_target_low', 0)}, tertinggi Rp{r('price_target_high', 0)}")
    print(f"## Harga\n1 bln {r('Perf.1M')}%, 3 bln {r('Perf.3M')}%, 6 bln {r('Perf.6M')}%, sejak awal tahun {r('Perf.YTD')}%, 1 tahun {r('Perf.Y')}%; tertinggi 52 minggu Rp{r('price_52_week_high', 0)}, terendah Rp{r('price_52_week_low', 0)}; transaksi rata-rata 30 hari {f((x.get('average_volume_30d_calc') or 0) / 1e6, 1)} juta saham")
    print("## P/E akhir tahun buku (harga akhir Desember / laba per saham)\n" + "; ".join(f"{y}: Rp{f(c, 0)} / {f(e, 1)} = {x_(v)}" for y, c, e, v in pe_tahunan(k)))
    for q in ("IHSG", "Tembaga (US$/pon)", "Emas (US$/ons)", "Brent (US$/barel)", "Gas alam (US$/MMBtu)", "Kurs (Rp/US$)"):
        h = seri(q)
        if h:
            th = [v for d, v in zip(*h) if d <= h[0][-1][:0] + f"{int(h[0][-1]) - 10000:06d}"]
            print(f"{q}: {f(h[1][-1], 2)} (minggu {h[0][-1]}); setahun lalu {f(th[-1], 2) if th else '?'}")


# ---------- grafik otomatis dari data ini ----------
def grafik(r):
    k, x = r["kode"], ambil(r["kode"])
    ids = {s["id"] for s in r.get("sections", [])}
    if not x or not {"angka", "harapan"} & ids:
        return []
    tv, yh = sumber(r)
    A, out = muat("riset_angka.json"), []
    import re
    letak = {"tahunan": "12.2", "kuartalan": "12.3", "margin": "12.3", "harga": "13.1", "pe": "13.5", "mutu": "13.5"}

    def S(**o):  # grafik diletakkan di bawah subjudul yang bernomor sama
        md = next(s["md"] for s in r["sections"] if s["id"] == o["sec"])
        m = re.search(r"(?m)^#{1,6}\s+(" + re.escape(letak[o["id"]]) + r"\b.*?)\s*$", md)
        out.append(dict(o, data=1, di=m.group(1) if m else ""))
    per = "Data per " + tgl(A["updated"]) + "."
    T, Q = x.get("tahun", {}), x.get("kuartal", {})

    def panel(D, L, C):
        s = []
        for c, n in C:
            v = (D.get(c) or [])[:len(L)]
            if len(v) == len(L) and all(q is not None for q in v):
                M = max(abs(q) for q in v)
                b, u = (1e12, "Rp triliun") if M >= 1e12 else (1e9, "Rp miliar")
                d = 1 if M / b < 100 and (b == 1e12 or M / b < 10) else 0
                if b == 1e12 and M / b < 10:
                    d = 2
                t = [f(q / b, d) for q in v][::-1]
                s.append({"n": f"{n} ({u})", "v": [round(q / b, d) for q in v][::-1], "t": t})
        return s
    if "angka" in ids:
        L = [str(y) for y in (T.get("fiscal_period") or [])[:6]]
        s = panel(T, L, (("total_revenue", "Pendapatan"), ("net_income", "Laba bersih"), ("free_cash_flow", "Arus kas bebas"), ("total_debt", "Utang total")))
        if s:
            S(id="tahunan", sec="angka", di="", jenis="tren", kol=2, judul="Perjalanan tahunan", label=L[::-1], seri=s, catatan=per + " Arus kas bebas = arus kas operasi dikurangi belanja modal.", sumber=[tv])
        L = kuartal(k)[:9]
        s = panel(Q, L, (("total_revenue", "Pendapatan"), ("net_income", "Laba bersih")))
        if s:
            S(id="kuartalan", sec="angka", di="", jenis="tren", kol=1, judul="Kuartal demi kuartal", label=L[::-1], seri=s, catatan=per + " Kuartal terakhir ditonjolkan.", sumber=[tv])
        # hanya kuartal beruntun yang marginnya bermakna (pendapatan mendekati nol dilewati)
        nm = [bagi(a, b) for a, b in zip((Q.get("net_income") or [])[:9], (Q.get("total_revenue") or [])[:9])]
        mk = next((i for i, q in enumerate(nm) if q is None or abs(q) >= 150), len(nm))
        s = []
        for c, n in (("gross_profit", "Margin kotor (%)"), ("ebitda", "Margin EBITDA (%)"), ("net_income", "Margin bersih (%)")):
            v = [bagi(a, b) for a, b in zip((Q.get(c) or [])[:mk], (Q.get("total_revenue") or [])[:mk])]
            if mk >= 4 and len(v) == mk and all(q is not None and abs(q) < 150 for q in v):
                s.append({"n": n, "v": [round(q, 1) for q in v][::-1], "f": 0 if s else 1})
        if s:
            S(id="margin", sec="angka", di="", jenis="garis", judul="Arah margin per kuartal", label=L[:mk][::-1], seri=s, satuan="%", catatan=per + " Margin = pos laba dibagi pendapatan kuartal itu.", sumber=[tv])
    if "harapan" in ids:
        h, ih = seri(k), seri("IHSG")
        if h and ih and len(h[0]) > 20:
            mi = dict(zip(*ih))
            P = [(d, v, mi[d]) for d, v in zip(*h) if d in mi] or []
            if len(P) > 20:
                a, b = P[0][1], P[0][2]
                lb = lambda d: f"{BLN[int(d[2:4]) - 1]} 20{d[:2]}"
                S(id="harga", sec="harapan", di="", jenis="garis", judul=f"{k} dibanding IHSG, titik awal disamakan 100", label=[lb(d) for d, _, _ in P],
                  seri=[{"n": k, "v": [round(v / a * 100, 1) for _, v, _ in P], "f": 1}, {"n": "IHSG", "v": [round(v / b * 100, 1) for _, _, v in P]}], satuan="",
                  catatan=f"Penutupan mingguan sampai {tgl('20' + P[-1][0][:2] + '-' + P[-1][0][2:4] + '-' + P[-1][0][4:])}, belum menghitung dividen.", sumber=[yh])
        pe = [(str(y), v) for y, _, _, v in pe_tahunan(k) if v and v < 400]
        if len(pe) >= 2 and (x.get("price_earnings_ttm") or 0) > 0:
            pe.append(("Kini", x["price_earnings_ttm"]))
            S(id="pe", sec="harapan", di="", jenis="tren", kol=1, judul=f"P/E {k} dari tahun ke tahun", label=[a for a, _ in pe], seri=[{"n": "P/E (kali laba)", "v": [round(v, 1) for _, v in pe], "t": [f(v, 1) for _, v in pe]}],
              catatan=f"Harga akhir Desember dibagi laba per saham tahun itu; tahun rugi dilewati. Kini = {tgl(A['updated'])}, laba 12 bulan terakhir.", sumber=[tv, yh])
        I = [(q, y) for q, y in A["items"].items() if y.get("industry") == x.get("industry")]
        if len(I) < 6:
            I = [(q, y) for q, y in A["items"].items() if y.get("sector") == x.get("sector")]
        pb = set(r.get("pembanding") or [])
        I += [(q, ambil(q)) for q in pb if ambil(q) and q not in dict(I)]
        t = [{"k": q, "x": round(y["price_book_fq"], 2), "y": round(y["return_on_equity_fq"], 1), **({"f": 1} if q == k else {"p": 1} if q in pb else {})}
             for q, y in I if y.get("price_book_fq") and y.get("return_on_equity_fq") is not None and 0 < y["price_book_fq"] <= (12 if q not in pb | {k} else 60) and -40 <= y["return_on_equity_fq"] <= (70 if q not in pb | {k} else 200)]
        if len(t) >= 5 and any(q.get("f") for q in t):
            S(id="mutu", sec="harapan", di="", jenis="sebar", judul="Mutu laba dan harga yang dibayar pasar", sx="P/BV (kali nilai buku)", sy="ROE (%)", titik=t,
              catatan=per + f" {len(t)} emiten BEI sejenis; ROE = laba dibagi modal. Makin ke atas makin untung, makin ke kanan makin mahal. Nilai ekstrem tidak digambar.", sumber=[tv])
    return out


def sumber(r):
    """Pastikan dua sumber data ada di daftar sumber; kembalikan nomornya."""
    k, L = r["kode"], r.setdefault("sumber", [])
    n = []
    for u, j, m, w in ((f"https://www.tradingview.com/symbols/IDX-{k}/", f"Data keuangan, rasio, dan valuasi {k} dan pembanding", "TradingView", muat("riset_angka.json")["updated"][:10]),
                       (f"https://finance.yahoo.com/quote/{k}.JK/history/", f"Harga mingguan {k} dan IHSG", "Yahoo Finance", muat("riset_harga.json")["updated"][:10])):
        s = next((q for q in L if q.get("url", "").rstrip("/") == u.rstrip("/")), None)
        if not s:
            s = {"n": max([q.get("n", 0) for q in L] or [0]) + 1, "judul": j, "media": m, "tanggal": w, "url": u}
            L.append(s)
        n.append(s["n"])
    return n


if __name__ == "__main__":
    a = [q.upper() for q in sys.argv[1:] if not q.startswith("--")]
    if "--industri" in sys.argv:
        x = ambil(a[0])
        I = sorted(((y.get("market_cap_basic") or 0, q, y) for q, y in muat("riset_angka.json")["items"].items() if y.get("industry") == x.get("industry")), key=lambda t: -t[0])
        print(x.get("sector"), "/", x.get("industry"))
        for m, q, y in I[:25]:
            print(q, y.get("description"), "Rp" + rp(m), "T", "P/E", x_(y.get("price_earnings_ttm")), "ROE", p_(y.get("return_on_equity_fq")))
    else:
        cetak(a[0], a[1:])
