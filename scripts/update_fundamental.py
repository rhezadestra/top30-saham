#!/usr/bin/env python3
"""data/fundamental/angka.json: angka ringkas semua emiten untuk Research > Fundamental (tab Tren dan Valuasi). Tanpa AI.

Dirangkum dari data yang sudah diambil robot: data/riset_angka.json (TradingView) dan data/riset_harga.json (Yahoo Finance).
Hanya memuat angka laporan dan harga akhir bulan yang sudah selesai, tidak memuat harga harian, supaya berkas hanya berubah
saat ada laporan baru atau bulan baru. Halaman menghitung PER, PBV, dan imbal hasil dividen dengan harga penutupan terbaru.

Per emiten (nilai uang dalam juta rupiah, deret dari lama ke baru):
  s saham beredar (juta lembar) | q akhir kuartal terakhir | y tahun buku terakhir | fe akhir tahun buku bila bukan Desember
  Y tahunan, Q kuartalan: r pendapatan, g laba kotor, b EBITDA, n laba pemilik induk, f arus kas bebas, d utang berbunga, a total aset,
                          e laba per saham (Rp), v dividen per saham (Rp)
  k ekuitas pemilik induk | m kas | roe % | de utang/ekuitas | bk 1 = bank | h harga akhir bulan (terakhir = hm)
  p usulan pembanding, pr 1 = dari laporan riset | x selisih % jumlah 4 kuartal vs setahun [laba, pendapatan] bila lebih dari 2%
"""
import json
import math
import os
import re
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *f: os.path.join(ROOT, "data", *f)
WIB = timezone(timedelta(hours=7))
BANK = {"Major Banks", "Regional Banks", "Savings Banks"}
# Kelompok usaha yang benar-benar mirip. Dipakai untuk usulan pembanding; sisanya memakai industri yang sama di sumber data.
KELOMPOK = [g.split() for g in """BBCA BBRI BMRI BBNI BRIS BBTN BDMN BNGA NISP PNBN BNLI BNII MEGA BJBR BJTM BTPS
ARTO BBHI BBYB AGRO BANK
BYAN AADI ADRO ADMR PTBA ITMG BUMI INDY HRUM GEMS ABMM BSSR MBAP KKGI MCOL TOBA
UNTR PTRO DEWA DOID MYOH MAHA
INCO NCKL MBMA ANTM NICL DKFT TINS
MDKA BRMS EMAS ARCI PSAB AMMN
AALI LSIP SIMP DSNG TAPG SSMS SGRO TBLA SMAR STAA ANJT BWPT TLDN CSRA NSSS
MEDC ENRG RATU ELSA
PGAS RAJA CGAS MEDC
TLKM ISAT EXCL MTEL
TOWR TBIG MTEL GHON
WIFI INET MORA
JSMR CMNP
SMGR INTP SMBR CMNT
BSDE CTRA PWON SMRA ASRI LPKR JRPT APLN PANI DILD CBDK
DMAS SSIA KIJA BEST
CPIN JPFA MAIN SIPD
KLBF SIDO TSPC KAEF DVLA MERK PYFA SOHO
MIKA HEAL SILO SRAJ PRAY SAME
ICBP INDF MYOR CMRY ULTJ ROTI GOOD CLEO STTP
UNVR KINO MYOR SIDO
HMSP GGRM WIIM ITIC
AMRT MIDI DNET RANC
MAPI MAPA ACES ERAA LPPF RALS MDIY
ASII AUTO DRMA SMSM IMAS GJTL BOLT
BFIN ADMF CFIN WOMF
EMTK SCMA MNCN MSIN FILM
GOTO BUKA BELI WIRG
TPIA BRPT ESSA CDIA
BREN PGEO ARKO KEEN
INKP TKIM SPMA
TOTL WEGE WTON NRCA JKON PBSA ACST
SMDR TMAS HAIS
WINS LEAD BBRM SHIP ELPI
BIRD ASSA
TUGU LPGI ASRM""".split("\n")]


def muat(*f):
    with open(D(*f), encoding="utf-8") as h:
        return json.load(h)


juta = lambda a: [None if x is None else round(x / 1e6) for x in a]
sig = lambda v, n=4: None if v is None else float(f"{v:.{n}g}")
bulat = lambda v: int(v) if isinstance(v, float) and v == int(v) else v


def lama_ke_baru(a):
    return list(reversed(a))


def pangkas(S):
    """Buang tahun/kuartal paling lama yang kosong di semua pos, supaya deret mulai dari data pertama yang ada."""
    n = max((len(v) for v in S.values()), default=0)
    S = {k: [None] * (n - len(v)) + v for k, v in S.items()}
    i = 0
    while i < n and all(v[i] is None for v in S.values()):
        i += 1
    return {k: v[i:] for k, v in S.items() if any(x is not None for x in v[i:])}


def pembanding_riset():
    out = {}
    for r in muat("riset", "index.json").get("items", []):
        w = str(r.get("updated") or r.get("at"))
        if r["kode"] in out and out[r["kode"]][0] >= w:
            continue
        try:
            p = muat("riset", os.path.basename(r["file"])).get("pembanding")
        except (OSError, ValueError, KeyError):
            continue
        if p:
            out[r["kode"]] = (w, [k for k in p if re.fullmatch(r"[A-Z]{4}", k)])
    return {k: v[1] for k, v in out.items()}


def usulan(k, I, sektor, ris):
    ada = lambda q: q != k and q in I and I[q].get("market_cap_basic") and I[q].get("net_income_ttm") is not None
    if k in ris:
        p = [q for q in ris[k] if ada(q)][:5]
        if len(p) >= 2:
            return p, 1
    if not I[k].get("market_cap_basic"):
        return [], 0
    jarak = lambda q: abs(math.log(I[q]["market_cap_basic"] / I[k]["market_cap_basic"]))
    p = sorted({q for g in KELOMPOK if k in g for q in g if ada(q)}, key=jarak)
    if len(p) < 3:
        ind = I[k].get("industry")
        sama = [q for q in I if ada(q) and q not in p and (I[q].get("industry") == ind or {ind, I[q].get("industry")} <= BANK)]
        p += sorted(sama, key=lambda q: (sektor.get(q) != sektor.get(k), jarak(q)))
    if len(p) < 3:
        p += sorted((q for q in I if ada(q) and q not in p and sektor.get(q) and sektor.get(q) == sektor.get(k)), key=jarak)
    return p[:4], 0


def bulanan(t, c, akhir):
    """Harga penutupan pekan terakhir tiap bulan, 60 bulan sampai `akhir` (YYYY-MM). Dipotong setelah loncatan harga yang tidak wajar
    (pemecahan atau penggabungan saham yang belum disesuaikan sumbernya)."""
    m = {}
    for a, b in zip(t, c):
        m["20" + a[:2] + "-" + a[2:4]] = b
    y, b = map(int, akhir.split("-"))
    B = []
    for i in range(59, -1, -1):
        n = y * 12 + b - 1 - i
        B.append(f"{n // 12}-{n % 12 + 1:02d}")
    h = [m.get(x) for x in B]
    mulai = 0
    for i in range(1, len(h)):
        if h[i] and h[i - 1] and ((h[i] / h[i - 1] < 0.3 and h[i - 1] >= 60) or h[i] / h[i - 1] > 8):
            mulai = i
    h = h[mulai:]
    while h and h[0] is None:
        h = h[1:]
    return [bulat(x) for x in h]


def saham(v):
    """Jumlah saham sekarang. TradingView sesekali keliru (SMMA 142 juta, seharusnya 6.368 juta), jadi diuji dengan nilai pasarnya sendiri.
    Bila jauh berbeda (>1,4 kali, di atas gerak harga sehari) dan jumlah saham di laporan lebih cocok, dipakai jumlah saham di laporan."""
    s, c, mc, e, b = (v.get(x) for x in ("total_shares_outstanding_current", "close", "market_cap_basic", "shrhldrs_equity_fq", "book_value_per_share_fq"))
    q = e / b if e and b else None
    if s and q and c and mc:
        d = lambda n: abs(math.log(mc / (c * n)))
        return q if d(s) > math.log(1.4) and d(q) < d(s) else s
    return s or q


def modal(v):
    """Modal pemilik entitas induk dari laporan terakhir (rupiah), atau None. Angka langsung dulu, lalu utang ÷ rasio utang (hasilnya sama persis dengan laporan).
    PBV hanya cadangan untuk emiten tanpa utang: harga dan jumlah saham di baliknya bisa berbeda hari. Jangan memakai market_cap_basic, harganya tertinggal sehari."""
    for c in ("common_equity_total_fq", "shrhldrs_equity_fq"):
        if v.get(c):
            return v[c]
    if (v.get("debt_to_equity_fq") or 0) > 0 and v.get("total_debt_fq"):
        return v["total_debt_fq"] / v["debt_to_equity_fq"]
    if v.get("price_book_fq") and v.get("close") and saham(v):
        return v["close"] * saham(v) / v["price_book_fq"]
    return v["total_equity_fq"] if (v.get("total_equity_fq") or 0) < 0 else None


def main():
    A, H = muat("riset_angka.json"), muat("riset_harga.json")
    I = A["items"]
    sektor = {}
    for x in muat("indeks.json")["items"]:
        if x["g"] == "sektor":
            for a in re.findall(r"[A-Z]{4}", x["v"][-1]["s"]):
                sektor[a] = x["k"]
    ris = pembanding_riset()
    # bulan terakhir yang sudah selesai menurut tanggal harga terakhir
    kini = max(v[0][-1] for k, v in H["items"].items() if re.fullmatch(r"[A-Z]{4}", k) and v[0])
    n = (2000 + int(kini[:2])) * 12 + int(kini[2:4]) - 2
    hm = f"{n // 12}-{n % 12 + 1:02d}"
    out = {}
    for k, v in sorted(I.items()):
        o = {}
        T, Q = v.get("tahun") or {}, v.get("kuartal") or {}
        tg = lambda e: datetime.fromtimestamp(e, timezone.utc).strftime("%Y-%m") if e else None
        POS = {"r": "total_revenue", "g": "gross_profit", "b": "ebitda", "n": "net_income", "f": "free_cash_flow", "d": "total_debt", "a": "total_assets"}
        if T.get("fiscal_period"):
            nt = len(T["fiscal_period"])
            Y = {a: lama_ke_baru(juta((T.get(c) or [])[:nt])) for a, c in POS.items() if T.get(c)}
            for a, c in (("e", "earnings_per_share_basic"), ("v", "dps_common_stock_prim_issue")):
                if T.get(c):
                    Y[a] = lama_ke_baru([None if x is None else bulat(sig(x, 5)) for x in T[c][:nt]])
            Y = pangkas(Y)
            if Y:
                o.update(y=T["fiscal_period"][0], Y=Y)
                fe = tg(v.get("fiscal_period_end_fy"))
                if fe and not fe.endswith("-12"):
                    o["fe"] = fe
        if Q.get("net_income") or Q.get("total_revenue"):
            S = pangkas({a: lama_ke_baru(juta(Q[c])) for a, c in POS.items() if Q.get(c)})
            q = tg(v.get("fiscal_period_end_current") or v.get("fiscal_period_end_fq"))
            if S and q:
                o.update(q=q, Q=S)
        if not o:
            continue
        s_ = saham(v)
        if s_:
            o["s"] = bulat(round(s_ / 1e6, 1))
        k_ = modal(v)
        if k_:
            o["k"] = round(sig(k_ / 1e6))
        if v.get("cash_n_short_term_invest_fq") is not None:
            o["m"] = round(v["cash_n_short_term_invest_fq"] / 1e6)
        for a, c in (("roe", "return_on_equity_fq"), ("de", "debt_to_equity_fq")):
            if v.get(c) is not None:
                o[a] = bulat(sig(v[c]))
        if v.get("industry") in BANK:
            o["bk"] = 1
        # jumlah empat kuartal dibanding angka setahun, tahun buku terakhir
        fe = tg(v.get("fiscal_period_end_fy"))
        if fe and o.get("q") and "Y" in o:
            g = (int(o["q"][:4]) - int(fe[:4])) * 12 + int(o["q"][5:]) - int(fe[5:])
            x = []
            for a in ("n", "r"):
                w, th = o["Q"].get(a), (o["Y"].get(a) or [None])[-1]
                e = len(w) - g // 3 if w else 0
                z = w[e - 4:e] if w and g % 3 == 0 and g >= 0 and e >= 4 else []
                x.append(round((sum(z) / th - 1) * 100, 1) if len(z) == 4 and None not in z and th and abs(sum(z) - th) > 0.02 * abs(th) else 0)
                if x[-1] and th < 0:
                    x[-1] = round((sum(z) - th) / abs(th) * 100, 1)
            if any(x):
                o["x"] = x
        if H["items"].get(k):
            h = bulanan(*H["items"][k], hm)
            if h:
                o["h"] = h
        p, r = usulan(k, I, sektor, ris)
        if p:
            o["p"] = p
        if r:
            o["pr"] = 1
        out[k] = o
    if len(out) < 500:
        raise SystemExit("terlalu sedikit emiten, tidak ditulis")
    J = D("fundamental", "angka.json")
    isi = ",\n".join(json.dumps(k) + ":" + json.dumps(v, separators=(",", ":")) for k, v in out.items())
    kepala = '{"updated":"%s","hm":"%s","items":{\n'
    if os.path.exists(J):
        lama = open(J, encoding="utf-8").read()
        if lama.split("\n", 1)[1] == isi + "\n}}\n" and f'"hm":"{hm}"' in lama[:80]:
            print("angka.json tidak berubah")
            return
    with open(J, "w", encoding="utf-8") as f:
        f.write(kepala % (A["updated"][:10], hm) + isi + "\n}}\n")
    print("angka.json", len(out), "emiten,", os.path.getsize(J) // 1024, "KB, bulan harga terakhir", hm)


if __name__ == "__main__":
    main()
