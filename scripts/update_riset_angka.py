#!/usr/bin/env python3
"""Data angka untuk laporan riset (tab Research), diambil oleh GitHub Actions karena server riset tidak bisa membukanya.

data/riset_angka.json  semua emiten BEI: valuasi hari yang sama, rasio, riwayat tahunan dan kuartalan (TradingView).
data/riset_harga.json  penutupan mingguan 5 tahun semua emiten BEI, IHSG, dan komoditas acuan (Yahoo Finance). Mingguan (--harga).
data/harga_mingguan.json  ringkasannya (70 pekan) untuk halaman Ownership.
Baca lewat: python3 scripts/riset_angka.py KODE [PESAING ...]
"""
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, "data", f)
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
TV = "https://scanner.tradingview.com/indonesia/"
KINI = """name description sector industry currency fundamental_currency_code close market_cap_basic price_earnings_ttm
price_earnings_forward_fy forward_pe non_gaap_price_to_earnings_per_share_forecast_next_fy price_book_fq price_book_ratio price_sales_current
price_free_cash_flow_ttm enterprise_value_current enterprise_value_ebitda_ttm enterprise_value_to_revenue_ttm dividends_yield_current
dividends_yield dps_common_stock_prim_issue_fy gross_margin_ttm operating_margin_ttm ebitda_margin_ttm net_margin_ttm
after_tax_margin return_on_equity_fq return_on_assets_fq return_on_invested_capital_fq debt_to_equity_fq net_debt_to_ebitda_fq current_ratio_fq
quick_ratio_fq net_debt_fq total_debt_fq cash_n_short_term_invest_fq total_assets_fq total_equity_fq
common_equity_total_fq shrhldrs_equity_fq minority_interest_fq book_value_per_share_fq total_revenue_ttm gross_profit_ttm oper_income_ttm
ebitda_ttm net_income_ttm cash_f_operating_activities_ttm capital_expenditures_ttm free_cash_flow_ttm total_revenue_yoy_growth_ttm
net_income_yoy_growth_ttm total_revenue_yoy_growth_fq net_income_yoy_growth_fq total_shares_outstanding_current float_shares_percent_current beta_1_year
Perf.W Perf.1M Perf.3M Perf.6M Perf.YTD Perf.Y Perf.5Y price_52_week_high price_52_week_low High.All Low.All average_volume_30d_calc
Value.Traded price_target_average price_target_high price_target_low price_target_analysts_count recommendation_total earnings_release_date earnings_release_next_date
piotroski_f_score_ttm altman_z_score_ttm cash_f_operating_activities_fy receivables_turnover_fq receivables_turnover_fy invent_turnover_current invent_turnover_fy
goodwill_fq net_revenue_ttm net_revenue_fy net_revenue_after_provision_ttm net_revenue_after_provision_fy sloan_ratio_ttm pre_tax_margin_ttm
shrhldrs_equity_to_total_assets_fq shrhldrs_equity_to_total_assets_fy dividend_payout_ratio_ttm net_income_fy total_revenue_fy fiscal_period_current fiscal_period_end_current fiscal_period_end_fq fiscal_period_end_fy""".split()
AKUN = """total_revenue gross_profit oper_income ebitda net_income earnings_per_share_basic cash_f_operating_activities capital_expenditures
free_cash_flow total_debt net_debt cash_n_short_term_invest total_assets total_equity total_current_assets total_current_liabilities
accounts_receivables_net total_inventory interest_expense_on_debt dps_common_stock_prim_issue book_value_per_share total_shares_outstanding
gross_margin operating_margin net_margin ebitda_margin return_on_equity fiscal_period fiscal_period_end loans_net total_deposits net_interest_income
interest_income loan_loss_provision nonperforming_loans net_interest_margin""".split()
ACUAN = {"^JKSE": "IHSG", "HG=F": "Tembaga (US$/pon)", "GC=F": "Emas (US$/ons)", "BZ=F": "Brent (US$/barel)", "MTF=F": "Batu bara (US$/ton)",
         "USDIDR=X": "Kurs (Rp/US$)", "NG=F": "Gas alam (US$/MMBtu)"}


def req(url, body=None, t=60):
    r = urllib.request.Request(url, data=body, headers={"User-Agent": UA, "Content-Type": "application/json", "Origin": "https://www.tradingview.com"})
    with urllib.request.urlopen(r, timeout=t) as f:
        return json.load(f)


def rapi(v):
    if isinstance(v, float):
        return round(v) if abs(v) >= 1e6 else float(f"{v:.5g}")
    return [rapi(x) for x in v] if isinstance(v, list) else v


def angka():
    m = req(TV + "metainfo")
    ada = {f["n"] for f in m["fields"]}
    if "--meta" in sys.argv:
        open(D("_meta.txt"), "w").write("\n".join(sorted(x for x in ada if not re.search(r"\|\d", x))))
    kini = [c for c in KINI if c in ada or c in ("name", "description")]
    hist = [a + s for a in AKUN for s in ("_fy_h", "_fq_h") if a + s in ada]
    if "--meta" in sys.argv:
        print("H:", " ".join(sorted(x[:-5] for x in ada if x.endswith("_fy_h"))), "\nHQ:", " ".join(sorted(x[:-5] for x in ada if x.endswith("_fq_h"))))
    print("kolom", len(kini), "riwayat", len(hist), "tidak ada:", [c for c in KINI if c not in ada], [a for a in AKUN if a + "_fy_h" not in ada])
    items, cols = {}, kini + hist
    for i in range(0, 1200, 200):
        d = req(TV + "scan", json.dumps({"symbols": {"query": {"types": ["stock"]}}, "columns": cols, "sort": {"sortBy": "name", "sortOrder": "asc"},
                                          "range": [i, i + 200]}).encode())
        for row in d.get("data", []):
            v = dict(zip(cols, row["d"]))
            k = v.pop("name")
            if not re.fullmatch(r"[A-Z]{4}", k):
                continue
            it = {c: rapi(v[c]) for c in kini if c != "name" and v.get(c) is not None}
            for s, n in (("_fy_h", 7), ("_fq_h", 9)):
                h = {c[:-5]: rapi(v[c][:n]) for c in hist if c.endswith(s) and isinstance(v.get(c), list) and any(x is not None for x in v[c][:n])}
                if h:
                    it["tahun" if s == "_fy_h" else "kuartal"] = h
            items[k] = it
        if len(d.get("data", [])) < 200:
            break
    print("emiten", len(items))
    if len(items) < 500:
        sys.exit("terlalu sedikit data, tidak ditulis")
    with open(D("riset_angka.json"), "w", encoding="utf-8") as f:
        f.write('{"updated":"%s","source":"TradingView (data keuangan perusahaan tercatat)","items":{\n' % datetime.now(WIB).isoformat(timespec="seconds"))
        f.write(",\n".join(json.dumps(k) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in sorted(items.items())) + "\n}}\n")
    return list(items)


def harga(kode):
    def satu(s):
        for n in range(3):
            for h in ("query1", "query2"):
                try:
                    r = req(f"https://{h}.finance.yahoo.com/v8/finance/chart/{s}?interval=1wk&range=5y", t=20)["chart"]["result"][0]
                    c = r["indicators"]["quote"][0]["close"]
                    P = [(t, x) for t, x in zip(r["timestamp"], c) if x]
                    return s, [[datetime.fromtimestamp(t, WIB).strftime("%y%m%d") for t, _ in P], [float(f"{x:.5g}") for _, x in P]]
                except Exception:  # noqa: BLE001
                    time.sleep(1 + n)
        return s, None
    with ThreadPoolExecutor(6) as ex:
        R = dict(ex.map(satu, list(ACUAN) + [k + ".JK" for k in kode]))
    out = {(ACUAN.get(s) or s[:-3]): v for s, v in R.items() if v}
    print("harga", len(out), "dari", len(R))
    if len(out) < 300:
        sys.exit("harga terlalu sedikit, tidak ditulis")
    with open(D("riset_harga.json"), "w", encoding="utf-8") as f:
        f.write('{"updated":"%s","source":"Yahoo Finance (penutupan mingguan)","items":{\n' % datetime.now(WIB).isoformat(timespec="seconds"))
        f.write(",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, separators=(",", ":")) for k, v in sorted(out.items())) + "\n}}\n")
    mingguan()


def mingguan(n=105):
    """data/harga_mingguan.json: ringkasan riset_harga.json (n pekan terakhir) untuk halaman Ownership. t = Senin awal pekan, nilai = penutupan pekan itu.
    ihsg = IHSG pada pekan yang sama (grafik 2 tahun di panel saham)."""
    d = json.load(open(D("riset_harga.json"), encoding="utf-8"))
    tgl = lambda s: datetime.strptime(s, "%y%m%d")
    items, semua = {}, set()
    for k, (t, c) in d["items"].items():
        if not re.fullmatch(r"[A-Z]{4}", k) or k == "IHSG":
            continue
        m = {}
        for a, b in zip(t, c):
            x = tgl(a)
            m[(x - timedelta(days=x.weekday())).strftime("%Y-%m-%d")] = round(b) if b >= 1000 else b
        items[k] = m
        semua |= set(m)
    T = sorted(semua)[-n:]
    t, c = d["items"].get("IHSG") or ([], [])
    ih = {(tgl(a) - timedelta(days=tgl(a).weekday())).strftime("%Y-%m-%d"): round(b, 1) for a, b in zip(t, c)}
    with open(D("harga_mingguan.json"), "w", encoding="utf-8") as f:
        f.write('{"updated":"%s","source":"Yahoo Finance (penutupan mingguan)","t":%s,"ihsg":%s,"items":{\n' % (d["updated"], json.dumps(T, separators=(",", ":")), json.dumps([ih.get(x) for x in T], separators=(",", ":"))))
        f.write(",\n".join(json.dumps(k) + ":" + json.dumps([m.get(x) for x in T], separators=(",", ":")) for k, m in sorted(items.items())) + "\n}}\n")


if __name__ == "__main__":
    K = angka()
    if "--harga" in sys.argv or datetime.now(WIB).weekday() == 5 or not os.path.exists(D("riset_harga.json")):
        harga(K)
