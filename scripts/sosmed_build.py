#!/usr/bin/env python3
"""Validasi dan tulis data Social Media Analytics (data/sosmed/).

Masukan:
  --in      JSON daftar cuitan yang sudah dinilai Claude. Tiap item:
            id (string angka), url, topic, region ("Indonesia"|"Global"), emotion, tone (-1|0|1), summary, summary_en
            (kalimat sendiri, bukan salinan), likes, reposts, replies, akun (opsional),
            saham (opsional, {"BBCA": -1, "BMRI": 0}: emiten yang DISEBUT dan nada terhadap emiten itu), cerita (opsional, id cerita).
  --cerita  (opsional) JSON {"cerita": [...], "saham": {...}}:
            cerita: {id, judul, judul_en, isi, isi_en, jenis ("kabar"|"pendapat"|"ramalan"|"gosip"),
                     cari: [["BRI Danareksa", "BNI"], ["BRIDS"]]  (salah satu kelompok cocok bila SEMUA katanya ada di judul berita; "a|b" = salah satu),
                     cek: {"kode": "IHSG", "kira": -40}  (opsional, dicocokkan dengan perubahan harga sejak awal tahun)}
            saham: {"BMRI": {"id": "yang dibahas", "en": "..."}}

Keluaran:
  cuitan.json   cuitan 7 hari terakhir (paling banyak CAP per tema)
  cerita.json   cerita yang masih punya cuitan + berita yang cocok di data Destranomic + kalimat per saham
  riwayat.json  satu baris ringkas per cuitan, tidak pernah dihapus: [tanggal, wilayah I/G, nada, interaksi, kode tema]
  arsip/        cuitan lengkap per bulan (hanya di repo, tidak dipasang ke kartu)
  meta.json     waktu pembaruan
Bila hasil tidak lolos pemeriksaan, berkas lama tidak diubah dan skrip keluar dengan kode 1.

--gabung  mode cepat: masukan hanya cuitan hari ini dan kemarin, digabung dengan yang tersimpan (cerita juga).
Pakai: python3 scripts/sosmed_build.py --in /tmp/judged.json [--cerita /tmp/cerita.json] [--gabung] [--dry]
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DIR = os.path.join(DATA, "sosmed")
WIB = timezone(timedelta(hours=7))
DUA = ("Indonesia", "Global")
# tema: (kode, wilayah yang boleh, batas cuitan)
TOPICS = {
    "IHSG & dana asing": ("IH", ("Indonesia",), 20),
    "Rupiah & devisa": ("RP", ("Indonesia",), 14),
    "Emiten & aksi korporasi": ("EM", ("Indonesia",), 26),
    "Grup konglomerat": ("GK", ("Indonesia",), 16),
    "Kebijakan & bursa": ("KB", ("Indonesia",), 16),
    "Suku bunga: BI & The Fed": ("SB", DUA, 16),
    "AI & saham teknologi": ("AI", ("Global",), 12),
    "Geopolitik & minyak": ("GM", ("Global",), 12),
    "Komoditas strategis": ("KS", DUA, 14),
}
EMOSI = {"Cemas", "Takut", "Ragu", "Waspada", "Harap", "Tenang", "Marah", "Optimis", "Panik", "Lega"}
JENIS = {"kabar", "pendapat", "ramalan", "gosip"}
NEW_SLOTS = 6  # mode --gabung: tempat per tema untuk cuitan yang belum tersimpan
MIN_TOPICS = 5
HARI_BERITA = 10  # umur berita yang boleh dicocokkan


def baca(p, bawaan=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        if bawaan is None:
            raise
        return bawaan


def tulis(p, d, baris=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(d if baris else json.dumps(d, ensure_ascii=False, indent=1))
        f.write("\n")


def tanggal(i):
    return datetime.fromtimestamp(((int(i) >> 22) + 1288834974657) / 1000, WIB).strftime("%Y-%m-%d")


eng = lambda r: r["likes"] + r["reposts"] + r["replies"]


def periksa(p, seen, lo, hi):
    pid, t = str(p.get("id", "")), p.get("topic")
    if not re.fullmatch(r"\d{15,20}", pid):
        return "id bukan angka ID cuitan"
    if pid in seen:
        return "duplikat"
    if t not in TOPICS:
        return "tema tidak dikenal"
    if p.get("region") not in TOPICS[t][1]:
        return "wilayah tidak cocok dengan tema"
    if p.get("tone") not in (-1, 0, 1):
        return "nada harus -1, 0, atau 1"
    if p.get("emotion") not in EMOSI:
        return "emosi tidak dikenal"
    if not str(p.get("summary", "")).strip() or not str(p.get("summary_en", "")).strip():
        return "ringkasan (summary / summary_en) kosong"
    if not re.fullmatch(rf"https://x\.com/[A-Za-z0-9_]+/status/{pid}", str(p.get("url", ""))):
        return "url tidak cocok dengan id"
    if not all(isinstance(p.get(k), int) and p[k] >= 0 for k in ("likes", "reposts", "replies")):
        return "angka interaksi tidak valid"
    s = p.get("saham") or {}
    if not isinstance(s, dict) or any(not re.fullmatch(r"[A-Z]{4}", k) or v not in (-1, 0, 1) for k, v in s.items()):
        return f"saham tidak valid: {s}"
    d = tanggal(pid)
    return None if lo <= d <= hi else f"tanggal {d} di luar jendela 7 hari {lo}..{hi}"


# ---------- berita ----------
def berita(now):
    """[(waktu, media, judul, url)] dari data berita Destranomic, terbaru dulu."""
    o, batas = [], now - timedelta(days=HARI_BERITA)
    s = baca(os.path.join(DATA, "stocknews.json"), {})
    for m, md, judul, u, *_ in s.get("news", []):
        o.append((datetime.fromtimestamp(m * 60, WIB), s["media"][md][0], judul, "https://news.google.com/rss/articles/" + u[2:] if u.startswith("G:") else u))
    A = [x for x in baca(os.path.join(DATA, "articles.json"), {}).get("articles", [])]
    for t in baca(os.path.join(DATA, "live.json"), {}).get("topics", []):
        A += t.get("sources", [])
    for x in A:
        try:
            o.append((datetime.fromisoformat(x["time"]).astimezone(WIB), x["media"], x["title"], x["url"]))
        except (KeyError, ValueError, TypeError):
            pass
    return sorted((x for x in o if x[0] >= batas and str(x[3]).startswith("https://")), key=lambda x: x[0], reverse=True)


def cocok(cari, judul):
    ada = lambda k: any(re.search(r"(?<![A-Za-z0-9])" + re.escape(a.strip()) + r"(?![A-Za-z0-9])", judul, re.I) for a in k.split("|") if a.strip())
    return any(g and all(ada(k) for k in g) for g in cari)


def cari_berita(cari, N):
    o, media = [], set()
    for w, m, j, u in N:
        if m not in media and cocok(cari, j):
            media.add(m)
            o.append({"m": m, "j": j, "u": u, "t": w.strftime("%Y-%m-%d")})
            if len(o) == 3:
                break
    return o


def sejak_awal_tahun(kode, now):
    """Perubahan harga (%) dari penutupan mingguan terakhir tahun lalu sampai harga terakhir."""
    x = baca(os.path.join(DATA, "riset_harga.json"), {}).get("items", {}).get(kode)
    if not x:
        return None
    y = now.strftime("%y")
    a = [v for t, v in zip(x[0], x[1]) if t[:2] < y and v]
    z = [v for t, v in zip(x[0], x[1]) if t[:2] == y and v]
    h = [v for v in baca(os.path.join(DATA, "harga_harian.json"), {}).get("items", {}).get(kode, []) if v]
    akhir = h[-1] if h else z[-1] if z else None
    return round((akhir / a[-1] - 1) * 100, 1) if a and akhir else None


def susun_cerita(baru, lama, final, now, gabung):
    """Cerita yang masih punya cuitan, plus kalimat per saham yang masih disebut."""
    D = {c["id"]: c for c in (lama.get("cerita", []) if gabung else [])}
    galat = []
    for c in baru.get("cerita", []):
        if c.get("jenis") not in JENIS or not all(str(c.get(k, "")).strip() for k in ("id", "judul", "judul_en", "isi", "isi_en")):
            galat.append(f"cerita {c.get('id')} tidak lengkap")
            continue
        D[c["id"]] = {k: c[k] for k in ("id", "judul", "judul_en", "isi", "isi_en", "jenis", "cari", "cek") if c.get(k)}
    pakai = {r.get("cerita") for r in final}
    for x in sorted(pakai - set(D) - {None}):
        galat.append(f"cuitan menunjuk cerita '{x}' yang tidak ada")
    N, C = berita(now), []
    for i, c in D.items():
        if i not in pakai:
            continue
        c = {k: v for k, v in c.items() if k not in ("berita", "data")}
        if c["jenis"] == "kabar" and c.get("cari"):
            b = cari_berita(c["cari"], N)
            if b:
                c["berita"] = b
        if c.get("cek"):
            v = sejak_awal_tahun(c["cek"]["kode"], now)
            if v is not None:
                c["data"] = {"kode": c["cek"]["kode"], "ytd": v, "cocok": abs(v - c["cek"]["kira"]) <= 3}
        C.append(c)
    disebut = {k for r in final for k in r.get("saham", {})}
    T = {**(lama.get("saham", {}) if gabung else {}), **baru.get("saham", {})}
    S = {k: {"id": v["id"], "en": v["en"]} for k, v in sorted(T.items()) if k in disebut and v.get("id") and v.get("en")}
    return {"cerita": C, "saham": S}, galat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--cerita")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--gabung", action="store_true")
    a = ap.parse_args()
    now = datetime.now(WIB)
    hi, lo = now.strftime("%Y-%m-%d"), (now - timedelta(days=6)).strftime("%Y-%m-%d")
    kode = {x["k"] for x in baca(os.path.join(DATA, "emiten.json"))["items"]} | set(baca(os.path.join(DATA, "fundamental", "angka.json"), {"items": {}})["items"])
    seen, rows, drop = set(), [], []
    for p in baca(a.src):
        why = periksa(p, seen, lo, hi)
        if why:
            drop.append((p.get("id"), why))
            continue
        seen.add(p["id"])
        q = {k: p[k] for k in ("id", "url", "topic", "region", "emotion", "tone", "summary", "summary_en")}
        q.update(posted=tanggal(p["id"]), likes=p["likes"], reposts=p["reposts"], replies=p["replies"], captured=hi)
        for k in ("akun", "saham", "cerita"):
            if p.get(k):
                q[k] = p[k]
        rows.append(q)
    for pid, why in drop:
        print("dibuang", pid, why, file=sys.stderr)
    if not rows:
        print("GAGAL: tidak ada cuitan yang lolos; berkas lama tidak diubah", file=sys.stderr)
        return 1
    old = baca(os.path.join(DIR, "cuitan.json"), [])
    # Cuitan yang dikumpulkan dengan kata kunci lama (lama=1) tetap ditampilkan di tabel sampai lewat 7 hari, tetapi tidak dihitung.
    warisan = [r for r in old if r.get("lama") and r["id"] not in seen and lo <= r["posted"] <= hi]
    old = [r for r in old if not r.get("lama")]
    old_ids = {r["id"] for r in old} if a.gabung else set()
    if a.gabung:
        print("baru:", sum(r["id"] not in old_ids for r in rows), "| diperbarui:", sum(r["id"] in old_ids for r in rows), "| lewat 7 hari:", sum(r["posted"] < lo for r in old))
        rows += [r for r in old if r["id"] not in seen and lo <= r["posted"] <= hi]
    final = []
    for t, (_, _, cap) in TOPICS.items():
        mine = sorted((r for r in rows if r["topic"] == t), key=eng, reverse=True)
        fresh = [r for r in mine if r["id"] not in old_ids][:NEW_SLOTS] if a.gabung else []
        ids = {r["id"] for r in fresh}
        final += sorted(fresh + [r for r in mine if r["id"] not in ids][:cap - len(fresh)], key=eng, reverse=True)
    got = {r["topic"] for r in final}
    if len(got) < MIN_TOPICS:
        print(f"GAGAL: hanya {len(got)} tema berisi cuitan (minimal {MIN_TOPICS}); berkas lama tidak diubah", file=sys.stderr)
        return 1
    cerita, galat = susun_cerita(baca(a.cerita) if a.cerita else {}, baca(os.path.join(DIR, "cerita.json"), {}), final, now, a.gabung)
    if galat:
        print("GAGAL:", "; ".join(galat), file=sys.stderr)
        return 1
    print({TOPICS[t][0]: sum(r["topic"] == t for r in final) for t in TOPICS}, "total", len(final), "| warisan", len(warisan), "| saham", len({k for r in final for k in r.get("saham", {})}),
          "| cerita", len(cerita["cerita"]), "| ada berita", sum("berita" in c for c in cerita["cerita"]))
    asing = sorted({k for r in final for k in r.get("saham", {})} - kode)
    if asing:
        print("kode di luar daftar BEI (calon IPO atau salah tulis, periksa):", " ".join(asing))
    if a.dry:
        return 0
    tulis(os.path.join(DIR, "cuitan.json"), final + warisan)
    tulis(os.path.join(DIR, "cerita.json"), cerita)
    # riwayat: satu baris per cuitan
    rw = baca(os.path.join(DIR, "riwayat.json"), {}).get("items", {})
    for r in final:
        rw[r["id"]] = [r["posted"], r["region"][0], r["tone"], eng(r), TOPICS[r["topic"]][0]]
    tulis(os.path.join(DIR, "riwayat.json"), '{"items":{\n' + ",\n".join(f'"{k}":{json.dumps(v, separators=(",", ":"))}' for k, v in sorted(rw.items(), key=lambda x: (x[1][0], x[0]))) + "\n}}", True)
    # arsip lengkap per bulan
    for bln in sorted({r["posted"][:7] for r in final}):
        p = os.path.join(DIR, "arsip", bln + ".json")
        A = {r["id"]: r for r in baca(p, [])}
        A.update({r["id"]: r for r in final if r["posted"][:7] == bln})
        tulis(p, sorted(A.values(), key=lambda r: r["id"]))
    mp = os.path.join(DIR, "meta.json")
    meta = baca(mp, {})
    meta["cuitan_updated"] = now.isoformat(timespec="seconds")
    tulis(mp, meta)
    return 0


if __name__ == "__main__":
    sys.exit(main())
