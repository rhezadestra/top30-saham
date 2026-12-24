#!/usr/bin/env python3
"""Infografis laporan riset (kunci "infografis" di data/riset/ID.json).

Grafik standar diturunkan otomatis dari tabel laporan itu sendiri, jadi angkanya selalu sama dengan tulisannya.
Penulis laporan boleh menambah grafik sendiri (alur, tren, porsi, dll.; lihat docs/riset_infografis.md).

Pakai:
  python3 scripts/riset_infografis.py derive ID [ID ...]   -> isi/segarkan grafik otomatis, lalu periksa
  python3 scripts/riset_infografis.py check ID [ID ...]    -> periksa saja (kode keluar 1 bila ada masalah)
Fungsi png(r) dipakai riset_export.py untuk gambar di PDF (butuh Playwright + Chromium). Perender SVG ada di
claude/proto.html, blok /*RINFO*/ ... /*/RINFO*/, sama dengan yang dipakai aplikasi.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "riset")
JENIS = {"ringkas", "alur", "banding", "skor", "valuasi", "linimasa", "porsi", "perubahan", "status", "ubin", "tren", "sens", "garis", "sebar"}
CITE = re.compile(r"\s*\[\d{1,3}(?:\s*[,;\u2013-]\s*\d{1,3})*\]")
NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"
KOSONG = re.compile(r"data tidak ditemukan|tidak bermakna|^\s*(n/a|[-\u2013\u2014]|sama)\b|^\s*$", re.I)


def clean(s):
    """Teks sel tanpa nomor sumber dan tanda Markdown."""
    s = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", str(s))
    return re.sub(r"\s+", " ", CITE.sub("", s).replace("**", "").replace("*", "")).strip()


def cites(*cells):
    out = []
    for c in cells:
        for g in re.findall(r"\[(\d{1,3}(?:\s*[,;]\s*\d{1,3})*)\](?!\()", str(c)):
            out += [int(x) for x in re.findall(r"\d+", g)]
    return out


def num(s):
    s = s.replace(".", "") if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", s) else s
    return float(s.replace(",", "."))


def tidy_label(s, n=90):
    """Label sel: buang keterangan dalam kurung yang panjang, tidak pernah memotong di tengah kata."""
    s = clean(s)
    if len(s) > n:
        s = re.sub(r"\s*\([^()]*\)", "", s)
    if len(s) > n:
        s = re.split(r"(?<=[^\d])[;.?]\s", s)[0]
    if len(s) > n:
        s = s[:n].rsplit(" ", 1)[0].rstrip(" ,;(") + "\u2026"
    return s


def tables(r, sec):
    from riset_export import blocks
    s = next((x for x in r.get("sections", []) if x.get("id") == sec), None)
    h, out = "", []
    for b in blocks(s["md"], sec) if s else []:
        if b["t"] == "h":
            h = b["v"]
        elif b["t"] == "table" and len(b["rows"]) > 1:
            out.append((h, b["rows"]))
    return out


def col(head, pat):
    return next((i for i, h in enumerate(head) if re.search(pat, clean(h), re.I)), None)


# ---------- nilai uang / persen / satuan ----------
UANG = re.compile(r"(?P<s>[\u2212+-]?)\s*(?P<c>US\$|S\$|Rp)\s*(?P<s2>[\u2212-]?)(?P<n>" + NUM + r")\s*(?P<u>triliun|miliar|juta|jt\b(?!\s*(?:ton|BCM))|T\b|M\b)?(?P<per>\s*(?:/|per )\s*\w+)?", re.I)
SKALA = {"triliun": 1e12, "t": 1e12, "miliar": 1e9, "m": 1e9, "juta": 1e6, "jt": 1e6}


def nilai(cell, satuan=""):
    """-> {v, t, p, g, asm} atau None. g = kelompok satuan (satu skala)."""
    raw = clean(cell)
    if KOSONG.search(raw):
        return None
    asm = bool(re.search(r"asumsi|dihitung", raw, re.I))
    s = re.sub(r"^\s*Asumsi:\s*", "", raw)
    pre = re.match(r"^((?:FY|H1|H2|\dH|\dM|Q\d|\dQ)\s?\d{2,4}):\s*", s)
    if pre:
        s = s[pre.end():]
    per = re.search(r"\(([^()]*)\)", s)
    p = (pre.group(1) if pre else "") or (per.group(1) if per else "")
    p = "" if re.search(r"asumsi|dihitung|dari|\u00f7|=", p, re.I) and not re.search(r"\d[MHQ]", p) else re.sub(r",?\s*(asumsi|dihitung).*$", "", p, flags=re.I)
    body = re.split(r"[(;]", s)[0].strip()
    m = UANG.search(body)
    if m:
        sg = -1 if (m.group("s") + m.group("s2")).strip() in ("-", "\u2212") else 1
        c = "US$" if m.group("c").upper().startswith("US") else m.group("c")
        if m.group("per"):
            return {"v": sg * num(m.group("n")), "t": body, "p": p, "g": c + m.group("per").replace("per ", "/").replace(" ", ""), "asm": asm}
        if not m.group("u"):
            return {"v": sg * num(m.group("n")), "t": body, "p": p, "g": c + " per saham", "asm": asm}
        return {"v": sg * num(m.group("n")) * SKALA[m.group("u").lower()], "t": body, "p": p, "g": c, "asm": asm}
    m = re.match(r"^(±?)\s*([\u2212+-]?)\s*(" + NUM + r")\s*(%|[A-Za-z][\w /$]*)?\s*$", body)
    if not m:
        return None
    u = (m.group(4) or satuan or "").strip()
    return {"v": (-1 if m.group(2) in ("-", "\u2212") else 1) * num(m.group(3)), "t": body, "p": p, "g": u or "angka", "asm": asm}


# ---------- pembuat grafik per bagian ----------
def g_ringkas(r):
    sk, g = r.get("skor") or {}, []
    f = lambda v: str(v).replace(".", ",")
    for k, n, m, ket, nada in (("redflag", "Red flag", 10, "makin rendah makin baik", "neg"), ("manajemen", "Manajemen", 5, "makin tinggi makin baik", ""), ("orangdalam", "Sinyal orang dalam", 5, "3 = netral", "")):
        if isinstance(sk.get(k), (int, float)):
            g.append({"n": n, "v": sk[k], "t": f(sk[k]), "maks": m, "k": ket, "nada": nada})
    st = g_tesis(r)
    kpi = [{k: str(x.get(k, "")) for k in ("label", "nilai", "catatan")} for x in (r.get("cover") or {}).get("kpi", [])]
    if not g:
        return None
    return {"id": "ringkas", "sec": "ringkas", "jenis": "ringkas", "judul": "Laporan dalam satu layar", "skor": g, "status": st["rows"] if st else [], "kpi": kpi,
            "catatan": "Skor adalah penilaian penulis laporan dari bukti di bagian 3, 7, 10, dan 11."}


def g_kinerja(r):
    out = []
    for h, rows in tables(r, "kinerja"):
        hd = rows[0]
        if len(hd) < 3 or not re.search("metrik", hd[0], re.I):
            continue
        ub = col(hd, "perubahan")
        hp = [re.search(r"\(([^)]*)\)", clean(x)) for x in hd[1:3]]
        hp = [m.group(1) if m else (clean(x) if re.search(r"\d", x) else "") for m, x in zip(hp, hd[1:3])]
        grup, lewat, src, asm = {}, [], [], False
        for c in rows[1:]:
            nm = clean(c[0])
            sat = re.search(r"\(([^)]*(?:US\$|Rp)[^)]*)\)", nm)
            su = sat.group(1) if sat else ""
            a, b = nilai(c[1], su), nilai(c[2], su)
            if not a or not b or a["g"] != b["g"]:
                lewat.append(tidy_label(re.sub(r"\s*\([^)]*\)", "", nm), 40)); continue
            for q, d in ((a, hp[0]), (b, hp[1])):
                q["p"] = q["p"] or d
            u = tidy_label(re.sub(r"^Asumsi:\s*", "", clean(c[ub])), 26) if ub is not None else ""
            grup.setdefault(a["g"], []).append({"n": re.sub(r"\s*\((?:US\$|Rp)[^)]*\)|\s*\(dihitung\)", "", nm), "a": {k: a[k] for k in "vtp"}, "b": {k: b[k] for k in "vtp"}, "u": u, "asm": a["asm"] or b["asm"]})
            asm = asm or a["asm"] or b["asm"]
            src += cites(c[1], c[2])
        if not grup:
            continue
        nama = lambda g: {"%": "Persen", "US$": "Nilai dalam US$", "Rp": "Nilai dalam rupiah", "x": "Kelipatan (x)", "juta": "Dalam juta"}.get(g, g[0].upper() + g[1:])
        G = sorted(grup.items(), key=lambda kv: -len(kv[1]))
        n = "Tiap kelompok satuan memakai satu skala."
        if asm:
            n += " Sebagian angka pembanding adalah hitungan penulis (bertanda Asumsi di tabel)."
        if lewat:
            n += " Tidak digambar karena pembandingnya tidak tersedia: " + ", ".join(lewat) + "."
        out.append({"id": "kinerja" + (str(len(out) + 1) if out else ""), "sec": "kinerja", "di": h, "jenis": "banding", "judul": "Kinerja terbaru dan pembandingnya" if not out else clean(h),
                    "grup": [{"s": nama(k), "rows": v} for k, v in G], "catatan": n, "sumber": src})
    return out


def g_skor(r, sec, pat, judul, nada=""):
    for h, rows in tables(r, sec):
        hd = rows[0]
        si = col(hd, r"^skor|keparahan")
        if si is None:
            continue
        ni = col(hd, pat)
        ni = ni if ni is not None else (1 if clean(hd[0]) in ("#", "No") else 0)
        md = next(s["md"] for s in r["sections"] if s["id"] == sec)
        maks = 10 if sec == "redflag" and re.search(r"1 \(ringan\) sampai 10", md) else 5
        R = []
        for c in rows[1:]:
            m = re.match(r"\s*(" + NUM + r")(?:\s*/\s*(\d+))?\s*$", clean(c[si]))
            if m and num(m.group(1)) <= maks and not re.match(r"rata-rata|total", clean(c[ni]), re.I):
                R.append({"n": tidy_label(c[ni]), "v": num(m.group(1)), "t": m.group(1)})
        if len(R) < 2:
            continue
        s = {"id": sec, "sec": sec, "di": h, "jenis": "skor", "judul": judul, "maks": maks, "nada": nada, "rows": R}
        if sec == "redflag":
            s["rows"] = sorted(R, key=lambda x: -x["v"])
            s["catatan"] = f"Keparahan 1 (ringan) sampai {maks} (berat), diurutkan dari yang terberat. Penilaian penulis, bukan angka perusahaan."
        else:
            s["catatan"] = "Skala 1 (lemah) sampai 5 (kuat). Penilaian penulis, alasannya ada di tabel."
        k = {"redflag": ("redflag", "Skor red flag keseluruhan", 10), "manajemen": ("manajemen", "Rata-rata skor manajemen", 5)}.get(sec)
        v = (r.get("skor") or {}).get(k[0]) if k else None
        if v is not None:
            s["total"] = {"n": k[1], "v": v, "t": str(v).replace(".", ","), "maks": k[2]}
        return s


RASIO = [("P/E", r"^(P/E|PER)\b(?!.*forward)"), ("Forward P/E", r"forward"), ("EV/EBITDA", r"^EV/EBITDA"), ("P/BV", r"^P/BV|^PBV"), ("Margin laba bersih", r"margin (laba )?bersih"), ("Pertumbuhan pendapatan", r"^pert(\.|umbuhan)")]


def angka1(cell, sat):
    """Angka pertama dalam sel -> (v, teks, asumsi)."""
    t = clean(cell)
    if re.search(r"\(rugi\)|^rugi", t, re.I):
        return None, "rugi", False
    if KOSONG.search(t):
        return None, "tidak tersedia", False
    m = re.search(r"([±\u2212+-]*)\s*(" + NUM + r")\s*" + re.escape(sat) + r"(?:\u2013(" + NUM + ")" + re.escape(sat) + ")?", t)
    if not m:
        return None, "tidak tersedia", False
    v = num(m.group(2)) * (-1 if re.search(r"[\u2212-]", m.group(1)) else 1)
    return v, m.group(0).strip(), bool(re.search(r"asumsi|dihitung", t, re.I))


def g_valuasi(r):
    T = [(h, rows) for h, rows in tables(r, "valuasi") if len(rows[0]) >= 4]
    if not T:
        return None
    h, rows = T[0]
    hd = [clean(x) for x in rows[0]]
    per_metrik = bool(re.match("metrik", hd[0], re.I))
    if per_metrik:
        em = hd[1:]
        get = lambda pat: next((c[1:] for c in rows[1:] if re.search(pat, clean(c[0]), re.I)), None)
    else:
        em = [clean(c[0]) for c in rows[1:]]
        get = lambda pat: (lambda i: [c[i] for c in rows[1:]] if i else None)(next((i for i, x in enumerate(hd) if i and re.search(pat, x, re.I)), None))
    tg = get(r"^(tanggal|harga \(tanggal)") or [""] * len(em)
    tgl = [(re.search(r"\d{1,2} \w{3,9} \d{2,4}", clean(x)) or re.search(r"\d{1,2} \w{3,9} \d{2,4}", e) or [""])[0] for x, e in zip(tg, em)]
    nama = [re.sub(r"\s*\((?:\d{1,2} \w+ \d{4}|SGX)\)", "", e) for e in em]
    nama = [re.sub(r"\s*\(Asumsi, (Rp[\d.]+)[^)]*\)", r" (\1)", e) for e in nama]
    panel, src, adaasm, bed = [], [], False, False
    for n, pat in RASIO:
        cells, sat = get(pat), "%" if "argin" in n or "Pert" in n else "x"
        if n == "Margin laba bersih" and not cells or (n == "Margin laba bersih" and not per_metrik and "/" in hd[next(i for i, x in enumerate(hd) if re.search(pat, x, re.I))] if cells else False):
            cells = None
        if n == "Margin laba bersih" and not cells:  # kolom gabungan, mis. "Margin (kotor / usaha / bersih)"
            mc, idx = None, None
            if per_metrik:
                mc = get(r"^margin$")
            else:
                i = next((i for i, x in enumerate(hd) if i and re.search(r"margin.*bersih", x, re.I)), None)
                if i:
                    mc = [c[i] for c in rows[1:]]
                    idx = next(k for k, x in enumerate(hd[i].split("/")) if "bersih" in x.lower())
            if mc:
                def amb(c):
                    c0 = clean(c)
                    m = re.search(r"bersih\s*±?\s*[\d.,]+%", c0, re.I)
                    if m:
                        return ("Asumsi: " if "asumsi" in c0.lower() else "") + m.group(0)
                    q = re.split(r"\s/\s", c)
                    return q[idx] if idx is not None and len(q) > idx else ""
                cells = [amb(c) for c in mc]
        if not cells:
            continue
        R = []
        for k, c, d in zip(nama, cells, tgl):
            v, t, a = angka1(c, sat)
            if len(re.findall(r"[\d,]+" + re.escape(sat), clean(c))) > 1 and ";" in clean(c):
                bed = True
            x = {"k": k, "v": v, "t": t}
            if r["kode"] in k.split()[0]:
                x["f"] = 1
            if a:
                x["asm"] = 1; adaasm = True
            if d:
                x["d"] = d
            R.append(x)
            if v is not None:
                src += cites(c)
        if sum(x["v"] is not None for x in R) >= 2 and any(x.get("f") and (x["v"] is not None or x["t"] == "rugi") for x in R):
            panel.append({"n": n, "rows": R})
    if not panel:
        return None
    nt = "Tiap panel punya skala sendiri; batang yang terpotong berarti nilainya jauh di luar skala. Tanggal data tiap emiten bisa berbeda, lihat tabel."
    if adaasm:
        nt += " Sebagian angka adalah hitungan penulis (bertanda Asumsi atau dihitung di tabel)."
    if bed:
        nt += " Bila satu sel memuat beberapa angka, yang digambar angka pertama."
    if not src:
        src = [n for c in rows[1:] for n in cites(*c)]
    return {"id": "valuasi", "sec": "valuasi", "di": h, "jenis": "valuasi", "judul": f"{r['kode']} dibanding pesaing", "panel": panel, "catatan": nt, "sumber": src}


BLN = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "mei": 5, "may": 5, "jun": 6, "jul": 7, "agu": 8, "aug": 8, "sep": 9, "okt": 10, "nov": 11, "des": 12}
BRE = r"\b(?:Jan(?:uari)?|Feb(?:ruari)?|Mar(?:et)?|Apr(?:il)?|Mei|Juni?|Juli?|Agu(?:stus)?|Sep(?:tember)?|Okt(?:ober)?|Nov(?:ember)?|Des(?:ember)?)\b"


def rentang(w, y0, m0):
    """Teks waktu -> (awal, akhir) sebagai indeks bulan, atau None. Tahun yang tidak ditulis = kejadian terdekat setelah tanggal laporan."""
    s = re.sub(r"\([^()]*\)", " ", clean(w))
    s = re.sub(r"^\s*(Asumsi|Perkiraan)[: ]*", "", s)
    s = re.split(r";|\bmenurut\b|dirilis|diunggah|dibayar|karena", s)[0]
    if re.search(r"belum (ada|dijadwalkan)|data .*tidak ditemukan|tidak ada tanggal", s, re.I):
        return None
    tok = []
    for m in re.finditer(r"(?P<q>Q[1-4]|[1-4]Q|kuartal I{1,3}V?)\s*(?P<qy>\d{4})?|(?P<h>[12]H|H[12])\s?(?P<hy>\d{2,4})|(?P<b>" + BRE + r")(?:\s+(?P<by>20\d{2}))?|(?P<y>\b20\d{2}\b)", s):
        d = m.groupdict()
        if d["b"]:
            a = b = BLN[d["b"][:3].lower()]; y = d["by"]
        elif d["q"]:
            q = int(re.sub(r"\D", "", d["q"]) or 0) or d["q"].count("I"); a, b, y = q * 3 - 2, q * 3, d["qy"]
        elif d["h"]:
            q = int(re.search("[12]", d["h"]).group()); a, b, y = q * 6 - 5, q * 6, d["hy"]
        else:
            a, b, y = 1, 12, d["y"]
        pre = s[:m.start()].rstrip().lower()
        if not d["b"] and not d["q"] and not d["h"]:
            if pre.endswith("akhir"): a = 10
            elif pre.endswith("awal"): b = 3
            elif pre.endswith("pertengahan"): a, b = 5, 8
        tok.append([m, a, b, int(y) + (2000 if y and len(y) == 2 else 0) if y else None])
    if not tok:
        return None
    for i in range(len(tok) - 2, -1, -1):
        if tok[i][3] is None and tok[i + 1][3]:
            tok[i][3] = tok[i + 1][3] - (1 if tok[i][1] > tok[i + 1][1] else 0)
    for t in tok:
        if t[3] is None:
            t[3] = y0 if t[1] >= m0 else y0 + 1
    f = tok[0]
    A, B = f[3] * 12 + f[1] - 1, f[3] * 12 + f[2] - 1
    if len(tok) > 1 and re.fullmatch(r"\s*(?:\u2013|-|\u2192|dan|hingga|s\.d\.|sampai|awal|akhir|pertengahan|\d{1,2}|\s)*\s*", s[f[0].end():tok[1][0].start()]):
        B = tok[1][3] * 12 + tok[1][2] - 1
    now = y0 * 12 + m0 - 1
    if re.match(r"\s*(berjalan )?sejak", s, re.I) and len(tok) == 1:
        A = B = now
    if re.search(r"^\s*(s\.d\.|sebelum|sampai|hingga|berlaku hingga)", s, re.I):
        A = B
    A = max(A, now)
    return None if B < now else (A, max(A, B))


def g_katalis(r):
    iso = r.get("updated") or r["at"]
    y0, m0 = int(iso[:4]), int(iso[5:7])
    R, X, src, di, nt = [], [], [], "", 0
    for h, rows in tables(r, "katalis"):
        hd = rows[0]
        ki, wi, yi, si = col(hd, r"^katalis"), col(hd, r"^waktu"), col(hd, r"^keyakinan"), col(hd, r"^sumber")
        if ki is None or wi is None or yi is None:
            continue
        nt += 1
        di = h if nt == 1 else ""  # beberapa tabel: grafik di awal bagian
        for c in rows[1:]:
            if not clean(c[ki]):
                continue
            y = (re.search(r"tinggi|sedang|rendah", clean(c[yi]), re.I) or ["Rendah"])[0].capitalize()
            n, w = tidy_label(c[ki], 80), tidy_label(c[wi], 60)
            t = rentang(c[wi], y0, m0)
            src += cites(*(c if si is None else [c[wi], c[ki], c[si]]))
            if t:
                R.append((t, {"n": n, "w": w, "a": f"{t[0] // 12}-{t[0] % 12 + 1:02d}", "b": f"{t[1] // 12}-{t[1] % 12 + 1:02d}", "y": y}))
            else:
                X.append({"n": n, "w": w})
    if len(R) < 2:
        return None
    R.sort(key=lambda q: (q[0][0], q[0][1]))
    return {"id": "katalis", "sec": "katalis", "di": di, "jenis": "linimasa", "judul": "Peta waktu katalis", "mulai": f"{y0}-{m0:02d}", "bulan": 13, "rows": [q[1] for q in R], "tanpa": X,
            "catatan": "Garis tebal menandai rentang waktu. Jadwal bertanda Asumsi atau Perkiraan belum diumumkan resmi.", "sumber": src}


def persen(c):
    """'14,6291% + 0,71%' -> jumlah; '4,99%' -> satu angka."""
    t = re.sub(r"\([^()]*\)", "", clean(c)).replace("Asumsi:", "").strip()
    if re.search(r"<|/|di atas", t):
        return None
    q = re.findall(r"(" + NUM + r")\s*%?", t)
    if not q or len(q) > 1 and "+" not in t:
        return None
    v = sum(num(x) for x in q)
    if len(q) == 1:
        return v, (q[0] + "%"), False
    return v, "±" + f"{v:.2f}".replace(".", ",") + "%", True


def g_pemegang(r):
    for h, rows in tables(r, "kepemilikan"):
        hd = rows[0]
        pi = next((i for i, x in enumerate(hd) if clean(x) == "%"), None)
        if pi is None:
            continue
        ti, R, src, lihat, hit = col(hd, "tanggal"), [], [], set(), False
        for c in rows[1:]:
            n = clean(c[0]); p = persen(c[pi])
            if not p or re.match(r"total|jumlah saham", n, re.I) or re.search(r"pembanding|di antaranya", n, re.I) or p[0] < .05 or p[1] in lihat and p[0] > 1:
                continue
            lihat.add(p[1])
            x = {"n": tidy_label(n, 70), "v": round(p[0], 4), "t": p[1]}
            if p[2]:
                x["asm"] = 1; hit = True
            if re.search(r"^(publik|masyarakat|free float)", n, re.I):
                x["p"] = 1
            if ti is not None and clean(c[ti]):
                x["d"] = clean(c[ti])
            R.append(x); src += cites(*c)
        if len(R) < 2:
            return None
        R.sort(key=lambda x: -x["v"])
        nt = "Skala 0\u2013100% saham; batang abu-abu = publik. Tanggal data tiap baris bisa berbeda dan sebagian porsi bisa tumpang tindih, jadi jangan dijumlahkan."
        if hit:
            nt += " Tanda ± = penjumlahan penulis atas dua angka di tabel."
        return {"id": "pemegang", "sec": "kepemilikan", "di": h, "jenis": "porsi", "judul": "Siapa memiliki " + r["kode"], "rows": R[:9], "catatan": nt, "sumber": src}


def g_transaksi(r):
    out = []
    for h, rows in tables(r, "kepemilikan"):
        hd = rows[0]
        si = col(hd, r"^sebelum")
        if si is not None:
            R, src = [], []
            for c in rows[1:]:
                t = clean(c[si]).replace("Asumsi:", "").strip()
                m = re.match(r"^±?\s*(" + NUM + r")%?\s*\u2192\s*±?\s*(" + NUM + r")%(?!\s*/)", t)
                if not m or (m.group(1) != "0" and not re.match(r"^±?\s*" + re.escape(m.group(1)) + "%", t)):
                    continue
                a, b = num(m.group(1)), num(m.group(2))
                if a == b:
                    continue
                pl = tidy_label(re.sub(r"\s*\([^()]*\)", "", clean(c[col(hd, "pelaku")])), 44)
                R.append({"w": tidy_label(re.sub(r"\s*\([^()]*\)", "", clean(c[0])), 34), "n": pl, "a": a, "b": b, "ta": m.group(1).rstrip() + "%", "tb": m.group(2) + "%"})
                src += cites(*c)
            if len(R) >= 2:
                out.append({"id": "transaksi", "sec": "kepemilikan", "di": h, "jenis": "perubahan", "judul": "Porsi sebelum dan sesudah transaksi", "rows": R,
                            "catatan": "Skala tidak mulai dari nol supaya perubahan kecil terlihat. Transaksi tanpa angka porsi tidak digambar.", "sumber": src})
        elif len(hd) == 3 and re.search("sekarang", hd[1], re.I) and re.search("sesudah", hd[2], re.I):
            R = []
            for c in rows[1:]:
                m = [re.match(r"±?(" + NUM + ")%", clean(x)) for x in c[1:3]]
                if all(m):
                    R.append({"n": clean(c[0]), "a": num(m[0].group(1)), "b": num(m[1].group(1)), "ta": m[0].group(0), "tb": m[1].group(0)})
            if len(R) >= 2:
                out.append({"id": "dilusi", "sec": "kepemilikan", "di": h, "jenis": "perubahan", "judul": "Simulasi dilusi kepemilikan", "legenda": ["Sekarang", "Sesudah saham baru"], "rows": R,
                            "catatan": "Hitungan penulis dari tabel skenario dilusi, bukan angka resmi.", "sumber": [n for c in rows[1:] for n in cites(*c)]})
    return out


def g_tesis(r):
    S = {"\U0001F7E2": "ok", "\U0001F7E1": "cek", "\U0001F534": "no"}
    for h, rows in tables(r, "tesis"):
        hd = rows[0]
        si = col(hd, "^status")
        if si is None:
            continue
        pi, ki, R = col(hd, "^pilar"), col(hd, "^kapan"), []
        for c in rows[1:]:
            s = next((v for k, v in S.items() if k in c[si]), None)
            if s:
                R.append({"n": tidy_label(c[pi], 60), "s": s, "k": tidy_label(re.sub(r"\s*\([^()]*\)", "", clean(c[ki])), 46) if ki is not None else ""})
        if R:
            return {"id": "tesis", "sec": "tesis", "di": h, "jenis": "status", "judul": "Status matriks tesis", "rows": R, "catatan": "Status mengikuti aturan \u201cBenar bila\u201d dan \u201cSalah jika\u201d di tabel."}


def g_pemula(r):
    for h, rows in tables(r, "pemula"):
        R = [{"n": clean(c[0]), "t": tidy_label(re.split(r"(?<=[a-z])\.\s", clean(c[1]))[0], 60)} for c in rows[1:]]
        return {"id": "pemula", "sec": "pemula", "di": h, "jenis": "ubin", "judul": "Checklist sekilas", "rows": R, "catatan": "Penjelasan tiap jawaban ada di tabel."}


def g_sens(r):
    """Kepekaan laba dari tabel "Penggerak | Perubahan | Dampak % | ..." di bagian harapan."""
    for h, rows in tables(r, "harapan"):
        a, b = col(rows[0], r"penggerak|variabel"), col(rows[0], r"dampak.*%|%.*dampak")
        if a is None or b is None:
            continue
        c, R = col(rows[0], r"perubahan"), []
        for q in rows[1:]:
            m = re.search(r"[\u00b1+\-\u2212]?\s*(" + NUM + r")\s*%", clean(q[b]))
            if m:
                R.append({"n": tidy_label(q[a], 60) + (" " + tidy_label(q[c], 30) if c is not None else ""), "v": num(m.group(1)), "t": "\u00b1" + m.group(1) + "%"})
        if len(R) >= 2:
            R.sort(key=lambda x: -x["v"])
            return {"id": "sens", "sec": "harapan", "di": h, "jenis": "sens", "judul": "Apa yang paling menggeser laba", "rows": R[:8], "catatan": "Perubahan laba bersih setahun bila satu penggerak bergeser dan yang lain tetap. Semua hasil hitungan (Asumsi) di tabel bagian ini."}
    return None


def derive(r):
    """Grafik otomatis + grafik tulisan tangan yang sudah ada. Grafik tulisan tangan dengan id sama menggantikan yang otomatis."""
    L = [g_ringkas(r)] + g_kinerja(r) + [g_skor(r, "redflag", r"kekhawatiran|temuan", "Peta tanda bahaya", "neg"), g_skor(r, "moat", r"unsur|dimensi|faktor|moat", "Kekuatan moat"),
         g_valuasi(r), g_katalis(r), g_skor(r, "manajemen", "area", "Skor kualitas manajemen"), g_pemula(r), g_pemegang(r)] + g_transaksi(r) + [g_tesis(r), g_sens(r)]
    man = [x for x in r.get("infografis") or [] if not x.get("auto")]
    ids = {x.get("id") for x in man}
    import riset_angka
    L += riset_angka.grafik(r)
    auto = [dict(x, auto=True) for x in L if x and x["id"] not in ids]
    for x in auto:
        x["sumber"] = sorted(set(x.get("sumber") or []))
    urut = ["ringkas"] + [s["id"] for s in r.get("sections", [])]
    r["infografis"] = sorted(man + auto, key=lambda x: urut.index(x["sec"]) if x.get("sec") in urut else 99)
    return r["infografis"]


# ---------- pemeriksaan ----------
def teks_laporan(r):
    q = [str(r.get("ringkas", ""))] + [str(x) for x in r.get("takeaways") or []] + [" ".join(str(v) for v in w.values()) for w in r.get("wawasan") or []] + [s.get("md", "") for s in r.get("sections", [])] + [json.dumps(r.get("cover") or {}, ensure_ascii=False), json.dumps(r.get("skor") or {}).replace(".", ",")]
    return clean(" \n ".join(q))


def daun(x, key=""):
    if isinstance(x, dict):
        if x.get("asm"):  # hasil hitungan: angkanya ditandai, bukan dicocokkan
            x = {k: v for k, v in x.items() if k != "t"}
        for k, v in x.items():
            if k not in ("id", "sec", "di", "jenis", "sumber", "auto", "mulai", "a", "b", "catatan", "maks", "bulan", "v") or isinstance(v, dict):
                yield from daun(v, k)
    elif isinstance(x, list):
        for v in x:
            yield from daun(v, key)
    elif isinstance(x, str):
        yield x


def check(r):
    e, ada = [], set(re.findall(NUM, teks_laporan(r)))
    ns = {x.get("n") or i + 1 for i, x in enumerate(r.get("sumber", []))}
    secs = {s["id"]: s["md"] for s in r.get("sections", [])}
    lihat = set()
    for i, s in enumerate(r.get("infografis") or []):
        t = f"infografis[{i}] {s.get('id')}: "
        if s.get("jenis") not in JENIS:
            e.append(t + "jenis tidak dikenal"); continue
        if not s.get("id") or s["id"] in lihat:
            e.append(t + "id kosong atau kembar")
        lihat.add(s.get("id"))
        if s.get("sec") != "ringkas" and s.get("sec") not in secs:
            e.append(t + "sec tidak ada di laporan")
        elif s.get("di") and not re.search(r"(?m)^#{1,6}\s+" + re.escape(s["di"]) + r"\s*$", secs.get(s["sec"], "")):
            e.append(t + "subjudul \"di\" tidak ditemukan: " + s["di"])
        if not s.get("judul"):
            e.append(t + "judul kosong")
        for n in s.get("sumber") or []:
            if n not in ns:
                e.append(t + f"sumber [{n}] tidak ada")
        for q in [] if s.get("data") else daun(s):  # "data": angka langsung dari data/riset_angka.json
            for a in re.findall(NUM, q):
                if a not in ada:
                    e.append(t + f"angka {a} (\"{q[:50]}\") tidak ada di isi laporan")
        for g in [] if s.get("data") else s.get("seri") or []:
            if not (len(g["v"]) == len(g["t"]) == len(s.get("label") or [])):
                e.append(t + "jumlah label, v, dan t harus sama")
            for v, w in zip(g["v"], g["t"]):
                m = re.search(NUM, w)
                if not m or abs(abs(v) - num(m.group())) > 1e-9:
                    e.append(t + f"v {v} tidak sama dengan t \"{w}\"")
        if s["jenis"] == "porsi" and any(not 0 <= x["v"] <= 100 or not x.get("asm") and abs(x["v"] - num(re.search(NUM, x["t"]).group())) > 1e-3 for x in s["rows"]):
            e.append(t + "nilai porsi tidak sama dengan teksnya")
    return e


# ---------- gambar untuk PDF ----------
def perender():
    s = open(os.path.join(ROOT, "claude", "proto.html"), encoding="utf-8").read()
    return re.search(r"/\*RINFO\*/(.*?)/\*/RINFO\*/", s, re.S).group(1)


def png(r, lebar=680, skala=2.2):
    """-> {id: (bytes PNG, lebar, tinggi)}; kosong bila Playwright tidak tersedia."""
    L = r.get("infografis") or []
    if not L:
        return {}
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": lebar + 40, "height": 900}, device_scale_factor=skala)
        pg.set_content("<!doctype html><meta charset='utf-8'><style>body{margin:0;background:#fff}#x{width:max-content}svg{display:block}</style><div id='x'></div>")
        pg.evaluate("s => { window.RI = (0, eval)(s); }", perender())
        for s in L:
            h = pg.evaluate("([s, w]) => { const x = document.getElementById('x'); x.innerHTML = RI.svg(s, w, RI.cetak, \"'DejaVu Sans', Arial, sans-serif\"); const g = x.firstChild; return g ? g.height.baseVal.value : 0; }", [s, lebar])
            if h:
                out[s["id"]] = (pg.locator("#x").screenshot(type="png"), lebar, h)
        b.close()
    return out


def main():
    cmd, ids, bad = sys.argv[1], sys.argv[2:], 0
    for i in ids:
        f = os.path.join(DIR, i + ".json")
        r = json.load(open(f, encoding="utf-8"))
        if cmd == "derive":
            derive(r)
        e = check(r)
        if cmd == "derive":
            simpan(r, f)
        print(i, "OK" if not e else "GAGAL", len(r.get("infografis") or []), "grafik:", ", ".join(x["id"] for x in r.get("infografis") or []))
        for x in e:
            print("  -", x)
        bad += bool(e)
    sys.exit(1 if bad else 0)


def simpan(r, f):
    json.dump(r, open(f + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(f + ".tmp", f)


if __name__ == "__main__":
    main()
