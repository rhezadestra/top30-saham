#!/usr/bin/env python3
"""Olah laporan KSEI "Kepemilikan Efek di atas 5% berdasarkan SID (Publik)" (xlsx dari pengumuman
IDX, nama file seperti peng-YYYY-MM-DD-xxxxx-lima-persen.xlsx) menjadi data/ownership.json untuk
halaman Ownership.

Pemakaian:  python3 scripts/ownership_ksei.py FILE.xlsx [--out data/ownership.json]
            python3 scripts/ownership_ksei.py --diff DIFF.txt [--out data/ownership.json]
Mode --diff menerima keluaran scripts/idx_ownership_extract.js (dijalankan di browser pada halaman IDX
"Data Kepemilikan Saham"): baris U/D/E terhadap data/ownership.json saat ini, plus CHECK untuk validasi.

Perubahan dihitung terhadap snapshot bulan lalu (data/ownership_prev.json). Bila snapshot belum ada,
dipakai kolom "Kepemilikan Per H-1" di file itu sendiri. Saat periode baru masuk, data/ownership.json
yang lama otomatis dipindah menjadi data/ownership_prev.json.
"""
import argparse, json, os, re, sys
from datetime import datetime

import openpyxl

MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}
CORP = re.compile(r"\b(PT|P\.T|TBK|LTD|LIMITED|INC|CORP|CORPORATION|COMPANY|CO|BANK|FUND|FUNDS|PTE|LLC|LP|L\.P|SA|AG|NV|BV|GMBH|PLC|"
                  r"GROUP|HOLDING|HOLDINGS|INVESTMENT|INVESTMENTS|INVESTAMA|CAPITAL|ASURANSI|INSURANCE|YAYASAN|DANA|PENSIUN|KOPERASI|BPJS|TRUST|"
                  r"SECURITIES|SEKURITAS|S/A|A/C|NOMINEE|NOMINEES|PARTNERS|MANAGEMENT|ASSET|ASSETS|REKSA|REKSADANA|PEMERINTAH|NEGARA|REPUBLIK|"
                  r"GOVERNMENT|AUTHORITY|BHD|BERHAD|KK|SDN|SICAV|PORTFOLIO|ENTERPRISES|INTERNATIONAL|INDONESIA|SEJAHTERA|PERKASA|MANDIRI|"
                  r"PERSERO|PERUM|DAERAH|PROVINSI|KABUPATEN|KOTA|UNIVERSITAS|KOPKAR|INDUK|VENTURES|VENTURE|RESOURCES|INDUSTRI|INDUSTRIES|ENERGI|ENERGY|"
                  r"DEVELOPMENT|TECHNOLOGY|TEKNOLOGI|MEDIA|GLOBAL|ASIA|PACIFIC|NUSANTARA|PERDANA|UTAMA|JAYA|ABADI|LESTARI|MAKMUR|SENTOSA|INVESTINDO)\b")
GOV = re.compile(r"NEGARA REPUBLIK INDONESIA|PEMERINTAH|REPUBLIK INDONESIA|\(PERSERO\)|PERSERO|PERUSAHAAN UMUM|PERUM |DANANTARA|"
                 r"BADAN PENGELOLA INVESTASI|PEMDA|PROVINSI|KABUPATEN|PEMERINTAH KOTA|BADAN USAHA MILIK|KEMENTERIAN|BPJS")
SWF = re.compile(r"GOVERNMENT OF |NORGES BANK|INVESTMENT AUTHORITY|INVESTMENT CORPORATION OF DUBAI|TEMASEK|\bGIC\b|CHINA INVESTMENT CORP|"
                 r"PUBLIC INVESTMENT FUND|INDONESIA INVESTMENT AUTHORITY|LEMBAGA PENGELOLA INVESTASI|KHAZANAH|MUBADALA|SOVEREIGN|"
                 r"STATE GENERAL RESERVE|NATIONAL PENSION SERVICE|KUWAIT INVESTMENT")
PE = re.compile(r"PRIVATE EQUITY|EQUITY PARTNERS|CAPITAL PARTNERS|VENTURE|VENTURES|\bKKR\b|CARLYLE|WARBURG|\bTPG\b|NORTHSTAR|PROVIDENCE EQUITY|"
                r"BLACKSTONE|BAIN CAPITAL|AFFINITY EQUITY|ADVENT INTERNATIONAL|HILLHOUSE|SEQUOIA|EAST VENTURES|SARATOGA|GROWTH FUND|PE FUND")
DROP = {"PT", "P", "T", "TBK", "PERSERO"}


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", "")
    if s in ("", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def key(name):
    toks = [t for t in re.sub(r"[^A-Z0-9 ]", " ", name.upper()).split() if t not in DROP]
    return " ".join(toks)


def tipe(name, bangsa):
    u = name.upper()
    if SWF.search(u):
        return "Sovereign Wealth"
    if GOV.search(u):
        return "Pemerintah"
    if bangsa:  # KSEI hanya mengisi kolom Kebangsaan untuk investor perorangan
        return "Individual"
    if PE.search(u):
        return "Private Equity"
    return "Institusi"


def tgl(s):
    m = re.search(r"(\d{1,2})-([A-Z]{3})-(\d{4})", s.upper())
    return f"{m.group(3)}-{MON[m.group(2)]:02d}-{int(m.group(1)):02d}" if m else ""


def nice_emiten(raw):
    s = re.sub(r"\s+", " ", raw).strip().rstrip(".")
    m = re.match(r"^(.*?),?\s*(TBK|Tbk)\.?,?\s*(PT\.?)?$", s, re.I)
    if m:
        s = "PT " + m.group(1).strip().rstrip(",") + " Tbk"
    return s


def read(path):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == "No" and r[1] == "Kode Efek")
    h = rows[hi]
    d_prev, d_now = tgl(str(h[11] or "")), tgl(str(h[14] or ""))
    title = str(rows[0][0] or "")
    out, cur = {}, None
    for r in rows[hi + 2:]:
        if not r or not r[1]:
            continue
        tk = str(r[1]).strip().upper()
        if r[0] is not None and r[4]:
            nama = re.sub(r"\s+", " ", str(r[4])).strip()
            nama = re.sub(r"\s*-\s*NOSID\d+$|\s+ID\d{9,}$", "", nama)
            cur = {"tk": tk, "emiten": str(r[2] or tk), "nama": nama, "bangsa": r[8], "dom": r[9], "la": r[10],
                   "lb_prev": num(r[12]), "pc_prev": num(r[13]), "lb": num(r[15]), "pc": num(r[16])}
            out.setdefault(tk, []).append(cur)
    return {"title": title, "periode": d_now, "periode_lalu": d_prev, "data": out}


def from_diff(path, base_path):
    """Bangun ulang isi laporan dari data/ownership.json (dasar) + diff U/D/E, lalu validasi CHECK."""
    base = json.load(open(base_path, encoding="utf-8"))
    meta, ups, dels, newtk = {}, [], set(), {}
    for ln in open(path, encoding="utf-8").read().splitlines():
        f = ln.strip().split("|")
        if not f[0]:
            continue
        if f[0] in ("PERIODE", "FILE", "BASE", "LINES"):
            meta[f[0]] = f[1]
        elif f[0] == "CHECK":
            meta["CHECK"] = (int(f[1]), int(f[2]), int(f[3]))
        elif f[0] == "U":
            ups.append(f)
        elif f[0] == "D":
            dels.add((f[1], f[2]))
        elif f[0] == "E":
            newtk[f[1]] = f[2]
    if meta.get("BASE") != base.get("periode"):
        sys.exit(f"Diff dibuat terhadap {meta.get('BASE')}, tetapi data dasar {base.get('periode')}.")
    if int(meta.get("LINES", -1)) != len(ups) + len(dels) + len(newtk):
        sys.exit(f"Jumlah baris diff {len(ups) + len(dels) + len(newtk)} != LINES {meta.get('LINES')} (ada bagian yang belum ditempel).")
    data, names = {}, {}
    for e in base["emiten"]:
        names[e["ticker"]] = e["nama_emiten"]
        for h in e["pemegang"]:
            if (e["ticker"], key(h["nama"])) in dels:
                continue
            data.setdefault(e["ticker"], {})[key(h["nama"])] = {"tk": e["ticker"], "emiten": e["nama_emiten"], "nama": h["nama"],
                "bangsa": "X" if h["tipe"] == "Individual" else None, "dom": h.get("negara", ""), "la": "A" if h["lokal_asing"] == "Asing" else "L",
                "lb": float(h["lembar"]), "pc": float(h["persen"]), "lb_prev": float(h["lembar"]), "pc_prev": float(h["persen"])}
    for f in ups:
        _, tk, nama, b, dom, la, lb, pc = f[:8]
        old = data.get(tk, {}).get(key(nama)) or {}
        data.setdefault(tk, {})[key(nama)] = {"tk": tk, "emiten": newtk.get(tk) or names.get(tk, tk), "nama": nama, "bangsa": "X" if b == "1" else None,
            "dom": dom, "la": la, "lb": float(lb), "pc": float(pc), "lb_prev": old.get("lb"), "pc_prev": old.get("pc")}
    rows = [h for v in data.values() for h in v.values()]
    chk = (len(rows), sum(int(round(h["pc"] * 100)) for h in rows), sum(int(h["lb"]) for h in rows))
    if "CHECK" in meta and chk != meta["CHECK"]:
        sys.exit(f"Validasi gagal: hasil {chk} != CHECK {meta['CHECK']}. Data tidak diubah.")
    return {"title": "", "periode": meta["PERIODE"], "periode_lalu": base.get("periode", ""), "data": {tk: list(v.values()) for tk, v in data.items() if v}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx", nargs="?")
    ap.add_argument("--diff")
    ap.add_argument("--out", default="data/ownership.json")
    a = ap.parse_args()
    root = os.path.dirname(os.path.abspath(a.out))
    prev_path = os.path.join(root, "ownership_prev.json")
    if a.diff:
        src = from_diff(a.diff, a.out)
    elif a.xlsx:
        src = read(a.xlsx)
    else:
        sys.exit("Berikan FILE.xlsx atau --diff DIFF.txt")
    if not src["data"]:
        sys.exit("Tidak ada baris data di file.")

    # Snapshot bulan lalu: pindahkan file lama bila periodenya berbeda.
    old = None
    if os.path.exists(a.out):
        try:
            old = json.load(open(a.out, encoding="utf-8"))
        except Exception:
            old = None
    if old and not old.get("sample") and old.get("periode") and old["periode"] != src["periode"]:
        json.dump(old, open(prev_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    prev = None
    if os.path.exists(prev_path):
        p = json.load(open(prev_path, encoding="utf-8"))
        if p.get("periode") and p["periode"] < src["periode"]:
            prev = p
    prev_map = {}
    if prev:
        for e in prev["emiten"]:
            prev_map[e["ticker"]] = {key(h["nama"]): h for h in e["pemegang"]}

    names = {}
    try:
        for it in json.load(open(os.path.join(root, "emiten.json"), encoding="utf-8"))["items"]:
            names[it["k"]] = re.sub(r"^Pt ", "PT ", it["n"]).replace(" Class A", "")
    except Exception:
        pass

    # Nama investor kanonik lintas emiten (bentuk yang paling sering muncul).
    forms = {}
    for hs in src["data"].values():
        for h in hs:
            forms.setdefault(key(h["nama"]), []).append(h["nama"])
    canon = {k: max(set(v), key=lambda x: (v.count(x), x.startswith("PT "), -len(x))) for k, v in forms.items()}

    em = []
    for tk, hs in sorted(src["data"].items()):
        pem, seen = [], set()
        old_h = prev_map.get(tk) if prev else None
        for h in sorted(hs, key=lambda x: -(x["pc"] or 0)):
            if h["pc"] is None or h["lb"] is None:
                continue
            k = key(h["nama"])
            seen.add(k)
            if prev:
                o = (old_h or {}).get(k)
                lb0, pc0 = (o["lembar"], o["persen"]) if o else (0.0, 0.0)
            else:
                lb0, pc0 = h["lb_prev"] or 0.0, h["pc_prev"] or 0.0
            pem.append({"nama": canon[k], "tipe": tipe(h["nama"], h["bangsa"]), "lokal_asing": "Asing" if h["la"] == "A" else "Lokal",
                        "negara": (h["dom"] or "").title(), "lembar": int(h["lb"] + 0.5), "persen": round(h["pc"], 2),
                        "delta_lembar": int(h["lb"] + 0.5) - int(lb0 + 0.5), "delta_persen": round(h["pc"] - pc0, 2), "baru": pc0 == 0})
        if not pem:
            continue
        keluar = []
        if prev and old_h:
            keluar = [{"nama": o["nama"], "tipe": o["tipe"], "lokal_asing": o["lokal_asing"], "negara": o.get("negara", ""), "persen_lalu": o["persen"]}
                      for kk, o in old_h.items() if kk not in seen]
        top = pem[0]
        beredar = round(top["lembar"] / (top["persen"] / 100)) if top["persen"] else 0
        e = {"ticker": tk, "nama_emiten": names.get(tk) or nice_emiten(hs[0]["emiten"]), "sektor": "", "papan": "", "grup": "",
             "harga": 0, "market_cap": 0, "periode": src["periode"], "lembar_beredar": beredar, "pemegang": pem, "ubo_chain": []}
        if keluar:
            e["keluar"] = keluar
        em.append(e)

    doc = {"sample": False, "ambang": 5, "ctl": False,
           "sumber": "KSEI via pengumuman IDX: Kepemilikan Efek di atas 5% berdasarkan SID (Publik)",
           "judul": src["title"].strip() or "Pemegang Saham di Atas 5% (KSEI) per " + src["periode"], "periode": src["periode"],
           "periode_lalu": prev["periode"] if prev else src["periode_lalu"],
           "catatan": "Sumber: KSEI melalui pengumuman IDX, pemegang saham ≥5% per SID (data scripless C-BEST). Tipe investor diklasifikasikan otomatis dari nama, jadi bisa keliru. "
                      "Free float = 100% dikurangi total pemegang ≥5%. Harga, market cap, sektor, grup dan UBO tidak tersedia di sumber ini.",
           "diolah": datetime.now().astimezone().isoformat(timespec="seconds"), "emiten": em}
    json.dump(doc, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    n = sum(len(e["pemegang"]) for e in em)
    print(f"{a.out}: {len(em)} emiten, {n} pemegang, periode {doc['periode']} vs {doc['periode_lalu']}")


if __name__ == "__main__":
    main()
