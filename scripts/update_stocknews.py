#!/usr/bin/env python3
"""STOCKNEWS: arsip berita per saham 30 hari -> data/stocknews.json. Hanya pustaka standar Python, tanpa AI.

Sumber: Google News RSS per emiten (bergiliran) dan data/articles.json. Judul dicocokkan dengan kode saham, nama lengkap,
dan nama panggilan (data/alias_emiten.json). Nama terpanjang menang, jadi "Bumi Resources Minerals" tidak masuk ke BUMI.
Berita yang sama dari beberapa media digabung menjadi satu peristiwa.

Format: {updated, since, media:[[nama, domain]], news:[[menit epoch, media, judul, url, menit ditemukan]], ev:{KODE:[[label, [indeks news]]]}, cek:{KODE: menit epoch}}
label: K kinerja, A aksi korporasi, R regulasi, N analis, G gerak saham, U umum. url berawalan "G:" = https://news.google.com/rss/articles/<sisanya>.
"""
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta
from urllib.error import HTTPError
from urllib.parse import quote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update_live import ROOT, SOFT_PRICE, STOPWORDS, WIB, event_keys, fetch, jaccard, load, log, parse_feed  # noqa: E402

D = lambda f: os.path.join(ROOT, "data", f)
OUT = D("stocknews.json")
HARI = 30
MAKS_EV = 40                                   # peristiwa per emiten
BATCH = int(os.environ.get("SN_BATCH", "300")) # emiten yang ditanya per putaran
JEDA = float(os.environ.get("SN_JEDA", "1.7"))
G = "https://news.google.com/rss/articles/"

# Media yang diterima (domain utama -> nama tampil).
MEDIA = {
    "kontan.co.id": "Kontan", "cnbcindonesia.com": "CNBC Indonesia", "idxchannel.com": "IDX Channel", "bisnis.com": "Bisnis",
    "investor.id": "Investor.id", "bloombergtechnoz.com": "Bloomberg Technoz", "mikirduit.com": "Mikirduit", "katadata.co.id": "Katadata",
    "kompas.com": "Kompas", "kompas.id": "Kompas.id", "detik.com": "detikcom", "tempo.co": "Tempo", "emitennews.com": "EmitenNews",
    "kabarbursa.com": "KabarBursa", "pasardana.id": "Pasardana", "antaranews.com": "Antara", "cnnindonesia.com": "CNN Indonesia",
    "liputan6.com": "Liputan6", "kumparan.com": "kumparan", "okezone.com": "Okezone", "sindonews.com": "SINDOnews",
    "republika.co.id": "Republika", "beritasatu.com": "BeritaSatu", "thejakartapost.com": "The Jakarta Post", "jakartaglobe.id": "Jakarta Globe",
    "infobanknews.com": "Infobank", "stockwatch.id": "StockWatch", "idnfinancials.com": "IDNFinancials", "neraca.co.id": "Neraca",
    "metrotvnews.com": "Metro TV", "medcom.id": "Medcom", "merdeka.com": "Merdeka.com", "tirto.id": "Tirto", "validnews.id": "Validnews",
    "viva.co.id": "VIVA", "wartaekonomi.co.id": "Warta Ekonomi", "topbusiness.id": "TopBusiness", "idntimes.com": "IDN Times",
    "jawapos.com": "Jawa Pos", "suara.com": "Suara.com", "inilah.com": "Inilah.com", "reuters.com": "Reuters",
}
NAMA_MEDIA = {v: k for k, v in MEDIA.items()}

# Kode yang juga singkatan atau kata umum: hanya dihitung bila ditulis "(KODE)", "saham KODE", "emiten KODE", atau namanya disebut.
RANCU = set("""STAR BEST NASA NATO IATA IPTV WIFI DATA LIVE BANK NICE HERO ICON EURO CARE NEST SAFE SAGE GOLD KING LION FAST REAL RISE TRUE
BIKE IDEA CITY ZONE LIFE HOPE GOLF LAND PLAN FILM FIRE COIN CASH BLUE LINK CHIP MINE HEAL SAME PART PORT HALO LABS GOOD BABY VISI ASHA SATU
SHIP MARK UNIQ VIVA MEGA AREA LEAD CAMP BALI JAWA INDO MAIN PACK ROCK TOOL TAXI TRIM BULL BELL CARS CLAY EAST FISH FOOD WINE WOOD PALM
NAIK PADA BUAT BACA BUKA BELI LABA UANG KOTA JAYA DAYA GUNA BAIK HAJJ NINE LUCK LUCY EMAS IKAN KOPI GULA BUAH BOLA NASI MEJA TAMU TRUK TRON MICE""".split())
BUKAN = {"NATO", "NASA", "IATA", "IPTV"}       # dalam kurung pun belum tentu emiten

BUANG = re.compile(r"""harga\ (emas|perak|buyback)|emas\ (antam|batangan|perhiasan)|buyback\ emas|\bkurs\b|tabel\ (angsuran|kur)|\bkur\ (bri|bni|mandiri)|
 lowongan|magang|super\ league|\bliga\ (1|2|champions|voli)|proliga|pegadaian\ championship|prediksi\ skor|jadwal\ (bola|siaran|kapal|buka|operasional|libur)|klasemen|
 cara\ (daftar|cek|buka|tarik|transfer|bayar|top\ up|aktivasi|blokir)|kode\ (bank|swift)|\bpromo\b|diskon|\bvoucher\b|biaya\ admin|\bsaldo\ dana\b|
 ^\s*(video|foto|podcast|infografis|populer|terpopuler)\b|kumpulan\ berita|berita\ (terkini|populer)""", re.I | re.X)

LABEL = [
    ("N", re.compile(r"rekomendasi|target harga|price target|\banalis\b|overweight|underweight|\bsekuritas\b.*\b(beli|buy|hold)\b|layak (beli|dikoleksi)|prospek saham", re.I)),
    ("K", re.compile(r"\blaba\b|\brugi\b|pendapatan|penjualan|kinerja|ebitda|marketing sales|\bnpl\b|penyaluran kredit", re.I)),
    ("A", re.compile(r"dividen|rights?\s*issue|hmetd|buyback|\bipo\b|akuisisi|caplok|merger|penggabungan|divestasi|\brups|stock split|reverse stock|tender offer|private placement|"
                     r"obligasi|sukuk|\bmtn\b|pinjaman|sindikasi|suntik|ekspansi|pabrik|kontrak|direksi|direktur|komisaris|\bdirut\b|pengendali|anak usaha|spin.?off|"
                     r"investasi|investor strategis|calon investor|modal|utang|pendanaan|konsesi|jual .*saham|lepas .*saham|borong .*saham|tambah .*saham|kepemilikan|proyek|kerja sama|gandeng|capex", re.I)),
    ("R", re.compile(r"\bojk\b|\bbei\b|bursa efek|suspensi|suspend|\buma\b|delisting|aturan|regulasi|sanksi|free float|\bhsc\b|msci|pemantauan khusus|full call|denda|manipulasi|kppu|izin|gugat|kejaksaan|\bkpk\b|korupsi|pailit|pkpu", re.I)),
    ("G", re.compile(r"asing|net (buy|sell)|\bara\b|\barb\b|melesat|meroket|melonjak|anjlok|ambles|ambruk|terbang|terjun|longsor|menguat|melemah|top (gainer|loser)|paling aktif|harga saham|saham .*(naik|turun)", re.I)),
]


def nama_bersih(n):
    n = re.sub(r"^Pt\.?\s+|\s*\(Persero\)|\s+Tbk\.?\b.*$", "", n, flags=re.I)
    return re.sub(r"\s+", " ", n).strip()


class Pencocok:
    """Cocokkan judul -> himpunan kode. Kode (huruf besar), nama lengkap (bebas besar kecil), panggilan (besar kecil persis)."""

    def __init__(self):
        em = json.load(open(D("emiten.json"), encoding="utf-8"))["items"]
        al = json.load(open(D("alias_emiten.json"), encoding="utf-8"))
        self.kode = {x["k"] for x in em}
        self.nama = {x["k"]: nama_bersih(x["n"]) for x in em}
        self.alias = {k: v for k, v in al["alias"].items() if k in self.kode}
        lemah = set(al.get("nama_umum", []))
        peta_n, peta_a = {}, {}
        for k, n in self.nama.items():
            if len(n) >= 6 and k not in lemah:
                peta_n[n.lower()] = k
        for k, v in self.alias.items():
            for a in v:
                peta_a[a] = k
        self.pn, self.pa = peta_n, peta_a
        alt = lambda xs: "|".join(re.escape(x) for x in sorted(xs, key=len, reverse=True))
        self.rn = re.compile(r"(?<![\w-])(?:" + alt(peta_n) + r")(?![\w-])", re.I)
        self.ra = re.compile(r"(?<![\w-])(?:" + alt(peta_a) + r")(?![\w-])")
        self.kec = {a: re.compile(r"^[\s-]+(?:" + p + r")\b", re.I) for a, p in al.get("kecuali_diikuti", {}).items()}

    def cocok(self, t):
        hasil = set()
        huruf = [c for c in t if c.isalpha()]
        caps = bool(huruf) and sum(c.isupper() for c in huruf) / len(huruf) > 0.6
        for w in re.findall(r"\(([A-Z]{4})\)", t):
            if w in self.kode and w not in BUKAN:
                hasil.add(w)
        if not caps:
            for m in re.finditer(r"(?<![\w-])([A-Z]{4})(?![\w-])", t):
                w = m.group(1)
                if w in self.kode and w not in hasil:
                    if w not in RANCU or re.search(r"(?:saham|emiten)\s+$", t[:m.start()], re.I):
                        hasil.add(w)
        # Nama dan panggilan dinilai bersama: yang terpanjang di posisi yang sama menang.
        temu = []
        for m in self.rn.finditer(t):
            temu.append((m.start(), m.end(), self.pn[re.sub(r"\s+", " ", m.group(0).lower())]))
        if not caps:
            for m in self.ra.finditer(t):
                x = self.kec.get(m.group(0))
                if not (x and x.search(t[m.end():])):
                    temu.append((m.start(), m.end(), self.pa[m.group(0)]))
        temu.sort(key=lambda x: x[0] - x[1])
        pakai = []
        for a, b, k in temu:
            if not any(a < d and c < b for c, d in pakai):
                pakai.append((a, b))
                hasil.add(k)
        return hasil

    def kueri(self, k, rentang):
        n = [k] + ([f'"{self.nama[k]}"'] if len(self.nama[k]) >= 6 else []) + [f'"{a}"' for a in self.alias.get(k, [])[:2]]
        return "https://news.google.com/rss/search?q=" + quote(f"saham ({' OR '.join(n)}) when:{rentang}") + "&hl=id&gl=ID&ceid=ID:id"


def domain(url):
    h = urlparse(url or "").netloc.lower()
    return next((d for d in MEDIA if h == d or h.endswith("." + d)), None)


def rapi_judul(t, dom=None):
    t = re.sub(r"\s+", " ", t).strip()
    if dom:                                       # judul Google News: "... - Nama Media"
        t = re.sub(r"\s+[-–|]\s+[^-–|]{2,45}$", "", t)
    t = re.sub(r"\s+[-–|]\s+(?:market|finansial|ekonomi|bisnis indonesia\b.*|bisnis\.?|news|saham)\s*$", "", t, flags=re.I)
    n = re.escape(MEDIA.get(dom, "~"))
    t = re.sub(r"\s+[-–|]\s+(?:" + n + r"|[\w.]+\.(?:com|co\.id|id|co))\s*$", "", t, flags=re.I)
    return re.sub(r"\s*[-–|]\s*(halaman|page)\s*\d+(\s*[-–|].*)?$|\s*[-–|]\s*(halaman )?all$", "", t, flags=re.I).strip()


kunci = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def label(judul):
    """Label terbanyak di antara judul satu peristiwa; bila seri, aksi korporasi dan kinerja didahulukan."""
    n = defaultdict(int)
    for t in judul:
        n[next((l for l, rx in LABEL if rx.search(t)), "U")] += 1
    if len(n) > 1:
        n.pop("U", None)
    return min(n, key=lambda l: (-n[l], "AKRNGU".index(l)))


KATA_BIASA = set("""perkuat fokus target targetkan bisnis strategi strategis pasar investor harga prospek tahun depan akhir kuartal semester
desember januari februari maret april agustus september oktober november potensi dampak jumbo ramai gelar terus mulai tambah kantongi catat tembus
jakarta indonesia nasional global layanan produk digital program perusahaan pemegang direktur utama dorong dukung resmi terbesar penuhi kinerja
analis sekuritas rekomendasi target pendapatan penjualan laba dividen kontrak proyek ekspansi pabrik anak usaha""".split())


def token(t, buang):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2 and w not in STOPWORDS and w not in buang}


def gabung(arts, k, P, sebar):
    """Artikel satu emiten -> daftar peristiwa. Digabung bila terbit berdekatan (3 hari) dan judulnya mirip, atau sama-sama
    memuat kata yang khas (mis. nama mitra) yang jarang muncul di emiten lain maupun di berita emiten ini sendiri."""
    buang = set(re.findall(r"[a-z0-9]+", " ".join([k, P.nama[k]] + P.alias.get(k, [])).lower()))
    semua = [token(a["judul"], buang) for a in arts]
    n = defaultdict(int)
    for t in semua:
        for w in t:
            n[w] += 1
    khas = {w for w, c in n.items() if len(w) >= 5 and not w.isdigit() and w not in KATA_BIASA and len(sebar[w]) <= 3 and c <= max(6, len(arts) * 0.25)}
    ev = []
    for a in sorted(arts, key=lambda a: a["t"]):
        a = {**a, "tok": token(a["judul"], buang), "ek": event_keys(a["judul"])}
        baik, skor = None, 0
        for g in ev:
            for b in g:
                if a["t"] - b["t"] > 72 * 60 or a["t"] - g[0]["t"] > 6 * 1440:
                    continue
                s = jaccard(a["tok"], b["tok"])
                sama = len(a["tok"] & b["tok"])
                if (s >= 0.34 and sama >= 2) or (a["ek"] & b["ek"] and sama >= 2 and s >= 0.22 and a["t"] - b["t"] <= 48 * 60):
                    s += 0.01
                elif not (a["tok"] & b["tok"] & khas):
                    continue
                if s > skor:
                    baik, skor = g, s
        baik.append(a) if baik else ev.append([a])
    return ev


def main():
    now = datetime.now(WIB).replace(microsecond=0)
    menit = lambda d: int(d.timestamp() // 60)
    kini, batas = menit(now), menit(now - timedelta(days=HARI))
    P = Pencocok()
    lama = load(OUT, {})
    cek = {k: v for k, v in lama.get("cek", {}).items() if k in P.kode}
    S = {}                                        # (domain, kunci judul) -> artikel

    def tambah(t, dom, judul, url, f):
        judul = rapi_judul(judul)
        if t < batas or t > kini + 10 or not dom or len(judul) < 15 or BUANG.search(judul):
            return 0
        tk = P.cocok(judul)
        if not tk:
            return 0
        i = (dom, kunci(judul))
        x = S.get(i)
        if x is None:
            S[i] = {"t": t, "dom": dom, "judul": judul, "url": url, "tk": tk, "f": f}
            return 1
        if x["url"].startswith("G:") and not url.startswith("G:"):
            x["url"] = url                        # tautan langsung lebih baik daripada lewat Google News
        x["t"], x["f"] = min(x["t"], t), min(x["f"], f)
        return 0

    pendek = lambda u: "G:" + u[len(G):].split("?")[0] if u.startswith(G) else u
    med = lama.get("media", [])
    for n in lama.get("news", []):
        tambah(n[0], med[n[1]][1], n[2], n[3], n[4] if len(n) > 4 else n[0])
    awal = len(S)
    for a in load(D("articles.json"), {"articles": []})["articles"]:
        d = NAMA_MEDIA.get(a["media"])
        tambah(menit(datetime.fromisoformat(a["time"])), d, rapi_judul(a["title"], None), pendek(a["url"]), kini)

    ramai = defaultdict(int)
    for x in S.values():
        if x["t"] > kini - 7 * 1440:
            for k in x["tk"]:
                ramai[k] += 1
    # Bergiliran: yang sering diberitakan tiap 6 jam, sisanya sekali sehari. Yang belum pernah dicek didahulukan.
    perlu = sorted((k for k in P.kode if kini - cek.get(k, 0) >= (350 if ramai[k] >= 3 else 1400)),
                   key=lambda k: (k in cek, -ramai[k], cek.get(k, 0), k))[:BATCH]
    gagal = ok = baru = 0
    for k in perlu:
        try:
            pertama = k not in cek                # tarikan mundur 30 hari tidak dianggap "baru"
            for x in parse_feed(fetch(P.kueri(k, "30d" if k not in cek else "4d"))):
                d = domain(x["source_url"])
                if d and x["title"] and x["time"]:
                    baru += tambah(menit(x["time"]), d, rapi_judul(x["title"], d), pendek(x["link"]), menit(x["time"]) if pertama else kini)
            cek[k] = kini
            ok += 1
            gagal = 0
        except Exception as e:  # noqa: BLE001
            gagal += 1
            log(k, type(e).__name__, str(e)[:90])
            if gagal >= 4:
                log("Google News membatasi permintaan; sisanya dilanjutkan putaran berikutnya")
                break
            time.sleep(20 if isinstance(e, HTTPError) else 3)
        time.sleep(JEDA)

    per = defaultdict(list)
    for x in S.values():
        for k in x["tk"]:
            per[k].append(x)
    sebar = defaultdict(set)                      # kata -> emiten yang judulnya memuat kata itu
    for k, v in per.items():
        for a in v:
            for w in token(a["judul"], ()):
                sebar[w].add(k)
    news, idx, media, mi, ev = [], {}, [], {}, {}
    for k in sorted(per):
        E = sorted(gabung(per[k], k, P, sebar), key=lambda g: -max(a["t"] for a in g))[:MAKS_EV]
        baris = []
        for g in E:
            g.sort(key=lambda a: -a["t"])
            no = []
            for a in g:
                i = (a["dom"], kunci(a["judul"]))
                if i not in idx:
                    if a["dom"] not in mi:
                        mi[a["dom"]] = len(media)
                        media.append([MEDIA[a["dom"]], a["dom"]])
                    idx[i] = len(news)
                    news.append([a["t"], mi[a["dom"]], a["judul"], a["url"], a["f"]])
                no.append(idx[i])
            baris.append([label([a["judul"] for a in g]), no])
        ev[k] = baris
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"updated":%s,"since":%s,"media":%s,"news":[\n' % (J(now.isoformat()), J(lama.get("since") or now.isoformat()), J(media)))
        f.write(",\n".join(J(n) for n in news))
        f.write('\n],"ev":{\n' + ",\n".join(J(k) + ":" + J(v) for k, v in ev.items()) + '\n},"cek":' + J(dict(sorted(cek.items()))) + "}\n")
    log(f"dicek {ok}/{len(perlu)}, artikel lama {awal}, baru dari Google {baru}, total {len(news)}, emiten {len(ev)}, {os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
