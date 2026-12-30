#!/usr/bin/env python3
"""Bahan "Cek cepat" (Shenanigans tanpa PDF) dan ambang per sektor. Tanpa jaringan, tanpa token.

Masukan: data/riset_angka.json (TradingView, semua emiten) dan data/indeks.json (sektor resmi BEI).
Keluaran: data/fundamental/shen.json. Aturan lengkap: docs/shenanigans.md.

Ambang sektor: kuning = lebih buruk dari 75% pengamatan di sektornya, merah = lebih buruk dari 90%.
Dipakai hanya bila ada minimal 20 pengamatan, dan dibatasi 0,5 sampai 2 kali ambang umum supaya sektor kecil atau aneh tidak menghasilkan ambang yang tidak masuk akal.
Bank, asuransi, dan pembiayaan/sekuritas memakai pemeriksaan sendiri karena piutang, persediaan, dan arus kasnya tidak bisa dibaca seperti perusahaan biasa.
Pakai: python3 scripts/update_shen.py [--lihat KODE ...]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, "data", f)  # noqa: E731
# (kuning, merah); merah < kuning berarti makin kecil makin buruk
UMUM = {"ar": (1.25, 2), "inv": (1.25, 2), "gpm": (5, 10), "cfo": (0.8, 0.5), "oth": (0.25, 0.5), "kw": (0.5, 0.75), "gw": (0.10, 0.25), "div": (100, 150)}
KEU = {1: {"cad": (5, 10), "lp": (1.5, 2.5), "ast": (25, 50), "ekw": (10, 7), "kw": (0.5, 0.75), "div": (100, 150)},
       2: {"cfo": (0, -1), "lp": (1.5, 2.5), "ast": (25, 50), "ekw": (20, 10), "kw": (0.5, 0.75), "div": (100, 150)},
       3: {"lp": (1.5, 2.5), "ast": (25, 50), "ekw": (15, 10), "kw": (0.5, 0.75), "div": (100, 150)}}
PERSEKTOR = ("ar", "inv", "gpm", "cfo", "oth", "kw")


def jenis(v):
    i = v.get("industry") or ""
    if "Banks" in i and "Investment" not in i and v.get("net_revenue_fy"):
        return 1
    if "Insurance" in i:
        return 2
    if i in ("Finance/Rental/Leasing", "Investment Banks/Brokers", "Investment Managers"):
        return 3
    return 0


def persen(v, p):
    v = sorted(v)
    x = p * (len(v) - 1)
    i = int(x)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)


def ada(a, n):
    return bool(a) and len(a) >= n and all(x is not None for x in a[:n])


def ukur(v, j):
    """{kunci: [nilai yang dinilai, tampil sekarang, tampil sebelumnya]}; None = data tidak ada."""
    K = v.get("kuartal") or {}
    N, R, G, A = (K.get(x) or [] for x in ("net_income", "total_revenue", "gross_profit", "total_assets"))
    n1 = sum(N[:4]) if ada(N, 4) else v.get("net_income_ttm")
    n0 = sum(N[4:8]) if ada(N, 8) else None
    r1 = sum(R[:4]) if ada(R, 4) else None
    r0 = sum(R[4:8]) if ada(R, 8) else None
    o = {}
    if ada(N, 4) and n1 > 0:
        z = sum(N[4:8]) if ada(N, 8) else 0
        o["kw"] = [max(N[:4]) / n1, max(N[:4]) / n1, max(N[4:8]) / z if z > 0 else None]
    p = v.get("dividend_payout_ratio_ttm")
    if p is not None and p > 0:  # 0 di sumber sering berarti datanya belum diisi, bukan tidak ada dividen
        o["div"] = [p, p, None]
    if j == 0:
        c, cf, nf = v.get("cash_f_operating_activities_ttm"), v.get("cash_f_operating_activities_fy"), v.get("net_income_fy")
        if c is not None and n1 and n1 > 0:
            o["cfo"] = [c / n1, c / n1, cf / nf if cf is not None and nf and nf > 0 else None]
        for k, a, b in (("ar", "receivables_turnover_fq", "receivables_turnover_fy"), ("inv", "invent_turnover_current", "invent_turnover_fy")):
            x, y = v.get(a), v.get(b)
            if x and y and x > 0 and y > 0:
                o[k] = [y / x, 365 / x, 365 / y]
        if ada(G, 8) and ada(R, 8) and r1 > 0 and r0 > 0:
            a, b = sum(G[:4]) / r1 * 100, sum(G[4:8]) / r0 * 100
            if -100 < a <= 100 and -100 < b <= 100:
                o["gpm"] = [a - b, a, b]
        pt, op = v.get("pre_tax_margin_ttm"), v.get("operating_margin_ttm")
        if pt is not None and op is not None and pt > 0.5:
            o["oth"] = [(pt - op) / pt, (pt - op) / pt, None]
        g, a = v.get("goodwill_fq"), v.get("total_assets_fq")
        if g is not None and a:
            o["gw"] = [g / a, g / a, None]
        return o
    e, e0 = v.get("shrhldrs_equity_to_total_assets_fq"), v.get("shrhldrs_equity_to_total_assets_fy")
    if e is not None:
        o["ekw"] = [e * 100, e * 100, e0 * 100 if e0 is not None else None]
    if ada(A, 1) and len(A) > 4 and A[4]:
        g = (A[0] / A[4] - 1) * 100
        o["ast"] = [g, A[0] / 1e9, A[4] / 1e9]
    if n1 and n0 and n0 > 0 and n1 > 0 and r1 and r0 and r1 > 0 and r0 > 0:
        o["lp"] = [(n1 / n0) / (r1 / r0) if n1 > n0 else 0, (n1 / n0 - 1) * 100, (r1 / r0 - 1) * 100]
    if j == 1:
        a1, b1, a0, b0, nf = (v.get(x) for x in ("net_revenue_ttm", "net_revenue_after_provision_ttm", "net_revenue_fy", "net_revenue_after_provision_fy", "net_income_fy"))
        if a1 and a0 and b1 is not None and b0 is not None and a1 > 0 and a0 > 0:
            x, y = (a1 - b1) / a1 * 100, (a0 - b0) / a0 * 100
            naik = n1 is not None and nf is not None and n1 > nf
            o["cad"] = [y - x if naik else min(0, y - x), x, y]
    if j == 2:
        cf, nf = v.get("cash_f_operating_activities_fy"), v.get("net_income_fy")
        if cf is not None and nf and nf > 0:
            o["cfo"] = [cf / nf, cf / 1e9, nf / 1e9]
    return o


def rapi(x):
    return None if x is None else float(f"{x:.4g}")


def main():
    d = json.load(open(D("riset_angka.json"), encoding="utf-8"))
    X = json.load(open(D("indeks.json"), encoding="utf-8"))["items"]
    S = [x for x in X if x["g"] == "sektor"]
    sek = {}
    for i, x in enumerate(S):
        v = x["v"][0] if isinstance(x["v"], list) else x["v"]
        for k in re.findall(r"[A-Z]{4}", v["s"]):  # kode diikuti bobotnya, mis. BUMI900
            sek[k] = i
    items, obs = {}, {}
    for k, v in d["items"].items():
        j = jenis(v)
        o = ukur(v, j)
        if not o:
            continue
        s = sek.get(k, -1)
        items[k] = [j, s, (v.get("fiscal_period_current") or ""), {a: [rapi(z) for z in b] for a, b in o.items()}]
        if j or s < 0:
            continue
        for c in PERSEKTOR:
            if c in o:
                obs.setdefault((s, c), []).append(o[c][0])
        # tahun-tahun sebelumnya menambah pengamatan
        if o.get("cfo") and o["cfo"][2] is not None:
            obs[(s, "cfo")].append(o["cfo"][2])
        if o.get("kw") and o["kw"][2] is not None:
            obs[(s, "kw")].append(o["kw"][2])
        T = v.get("tahun") or {}
        g, r = T.get("gross_profit") or [], T.get("total_revenue") or []
        m = [a / b * 100 if a is not None and b and b > 0 else None for a, b in zip(g, r)]
        obs.setdefault((s, "gpm"), []).extend(a - b for a, b in zip(m, m[1:]) if a is not None and b is not None and abs(a) <= 100 and abs(b) <= 100)
    amb = {}
    for i, x in enumerate(S):
        a = {}
        for c in PERSEKTOR:
            w = obs.get((i, c)) or []
            if len(w) < 20:
                continue
            y, r = UMUM[c]
            naik = r > y
            q = [persen(w, .75 if naik else .25), persen(w, .90 if naik else .10)]
            q = [min(max(z, u / 2), u * 2) for z, u in zip(q, (y, r))]
            bawah = {"ar": (1.1, 1.3), "inv": (1.1, 1.3), "oth": (.15, .3)}.get(c)  # perubahan kecil tidak pernah ditandai
            if bawah:
                q = [max(z, u) for z, u in zip(q, bawah)]
            if c == "cfo":  # kas yang sudah menyamai laba selalu wajar
                q[0] = min(q[0], 1)
            if naik and q[1] < q[0] * 1.2:
                q[1] = q[0] * 1.2
            if not naik and q[1] > q[0] * .8:
                q[1] = q[0] * .8
            a[c] = [round(q[0], 2), round(q[1], 2), len(w)]
        amb[i] = a
    out = {"updated": d["updated"], "sek": [[x["k"], x["n"]] for x in S], "umum": {k: list(v) for k, v in UMUM.items()}, "keu": {str(k): {a: list(b) for a, b in v.items()} for k, v in KEU.items()}, "amb": amb, "items": items}
    if len(items) < 500:
        sys.exit("GAGAL: terlalu sedikit emiten")
    with open(D("fundamental/shen.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in out.items() if k != "items"}, ensure_ascii=False, separators=(",", ":"))[:-1] + ',"items":{\n')
        f.write(",\n".join(json.dumps(k) + ":" + json.dumps(v, separators=(",", ":")) for k, v in sorted(items.items())) + "\n}}\n")
    print("shen.json", len(items), "emiten,", os.path.getsize(D("fundamental/shen.json")) // 1024, "KB")
    for i, x in enumerate(S):
        print(x["k"], amb[i])
    if "--lihat" in sys.argv:
        for k in sys.argv[sys.argv.index("--lihat") + 1:]:
            print(k, json.dumps(items.get(k)))
        n = {}
        for k, (j, s, _, o) in items.items():
            for c, z in o.items():
                y, r = KEU[j][c] if j else (amb.get(s, {}).get(c) or UMUM[c])[:2]
                t = (2 if z[0] >= r else 1 if z[0] >= y else 0) if r > y else (2 if z[0] < r else 1 if z[0] < y else 0)
                n.setdefault((j, c), [0, 0, 0])[t] += 1
        for q in sorted(n):
            print(q, n[q])


if __name__ == "__main__":
    main()
