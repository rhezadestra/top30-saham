#!/usr/bin/env python3
"""Inti halaman News: memilih, menggabung, mengelompokkan, dan menilai berita. Hanya pustaka standar Python, tanpa AI.

Dipakai update_live.py tiap ±3 menit. Alurnya:
  layak()    -> peristiwa besar (rekor rupiah, perang, keputusan bunga, aturan baru) selalu lolos; laporan harian rutin dibuang.
  gabung()   -> artikel tentang peristiwa yang sama menjadi satu topik (kode saham dari nama perusahaan, angka khas, kemiripan judul).
  kategori() -> Aksi korporasi, Kinerja, Regulasi, Makro, Global, Industri.
  dampak()   -> bobot 0-10 dan alasannya, supaya aplikasi bisa menjelaskan kenapa sebuah berita ada di atas.
  agenda()   -> tanggal ke depan yang tertulis jelas di judul atau ringkasan (cum date, RUPS, IPO, aturan berlaku).
"""
import json
import math
import os
import re
from collections import Counter
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, "data", f)
KATEGORI = ["Aksi korporasi", "Kinerja", "Regulasi", "Makro", "Global", "Industri"]
R = lambda p, f=re.I: re.compile(p, f | re.X)

def load(name, default):
    try:
        with open(D(name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


# ---------- peristiwa besar ----------
NEGARA = r"\b(as|amerika|iran|israel|kuba|rusia|ukraina|china|cina|tiongkok|taiwan|korea\ utara|nato|houthi|hormuz|venezuela|india|pakistan|lebanon|suriah)\b"
BESAR = [  # (kode, bobot, semua pola harus cocok, tidak boleh cocok)
    ("bursa", 5, [R(r"\bihsg\b|\bbursa\b|\bbei\b"), R(r"trading\ halt|penghentian\ (sementara\ )?perdagangan|perdagangan\ (saham\ )?dihentikan|rekor\ (tertinggi|terendah)|all\ time\ high|terendah\ (sejak|dalam)|terburuk\ sejak|ambruk|(anjlok|longsor|ambles)\ ([3-9]|\d\d)")], R(r"proyeksi|prediksi|potensi|risiko|berisiko")),
    ("rupiah", 5, [R(r"\brupiah\b|\bkurs\b|nilai\ tukar"), R(r"\brekor\b|terlemah|sepanjang\ (masa|sejarah)|krisis|intervensi|ambruk|anjlok|terkuat\ sejak")], None),
    ("bunga", 5, [R(r"\bbi[\s-]rate\b|suku\ bunga|bunga\ acuan|\bthe\ fed\b|\bfomc\b|bank\ indonesia|\becb\b|\bboj\b"), R(r"\b(tahan|menahan|naikkan|menaikkan|turunkan|menurunkan|pangkas|memangkas|kerek|mengerek|putuskan|pertahankan)\b"), R(r"\bbps\b|basis\ poin|\d[,.]\d+\s?(%|persen)|\bbi[\s-]rate\b|bunga\ acuan")], R(r"peluang|prediksi|proyeksi|berpeluang|diperkirakan|diramal|\bbakal\b|bisa|survei|menanti|jelang")),
    ("peringkat", 5, [R(r"\bmoody|\bfitch\b|\bs&p\b|standard\ &\ poor|\bmsci\b|\bftse\b"), R(r"indonesia|\bri\b|bursa"), R(r"pangkas|turunkan|naikkan|outlook|downgrade|upgrade|standalone|frontier|reklasifikasi|keluarkan|bekukan")], None),
    ("pejabat", 4, [R(r"menteri\ keuangan|\bmenkeu\b|gubernur\ (bi|bank\ indonesia)|(ketua|kepala)\ ojk|\bdirut\ bei\b|presiden|\bkabinet\b"), R(r"mundur|dicopot|diganti|reshuffle|dilantik|ditunjuk|mengundurkan")], R(r"kaleidoskop|komisaris|malaysia|raja|presiden\ direktur|wakil\ presiden")),
    ("kebijakan", 4, [R(r"aturan|\buu\b|\bpmk\b|perpres|permen|\bpp\b|kebijakan|pemerintah|kemenkeu|menkeu|\besdm\b|kementerian|\brkab\b|kuota|\bdmo\b"), R(r"terbit|diubah|berlaku|wajib|longgar|larang|dipangkas|pangkas|naik|dihapus|hapus|dikenakan|baru|cabut|perketat|resmi"), R(r"\bdhe\b|devisa\ hasil|ekspor|tambang|batu\ ?bara|nikel|sawit|\bcpo\b|timah|bauksit|\bpajak\b|\bppn\b|\bpph\b|royalti|\bpnbp\b|\bbbm\b|\brkab\b|cukai|free\ float|short\ sell|papan\ pemantauan|harga\ gas")], R(r"kaleidoskop|whatsapp|cek\ syarat|cara\ ")),
    ("minyak", 4, [R(r"minyak|\bbrent\b|\bwti\b|\bopec"), R(r"melonjak|meroket|anjlok|ambruk|\brekor\b|(tertinggi|terendah)\ (sejak|dalam)|tembus\ us|(opec\S*\ .*(pangkas|tambah|naikkan|sepakat))|blokade|ditutup")], R(r"prediksi|proyeksi|prospek|sawit|goreng")),
    ("perang", 2.2, [R(NEGARA), R(r"serangan\ (militer|udara|rudal|darat)|\bserang\b|bombardir|\bgempur|\binvasi\b|gencatan\ senjata|\bperang\b(?!\ (dagang|harga|tarif|tiket))|blokade|jet\ tempur|aksi\ militer|menyerang")], R(r"siber|hacker|peretas|wanti|dunia\ (ii|3|ketiga)|isu\ ")),
    ("komoditas", 3, [R(r"batu\ ?bara|\bnikel\b|\bcpo\b|\bsawit\b|\bemas\b|tembaga|\btimah\b|\bperak\b"), R(r"\brekor\b|(tertinggi|terendah|terburuk)\ (sejak|sepanjang|dalam\ \d)|anjlok\ (lebih\ dari\ )?\d\d|meroket")], R(r"antam|pegadaian|prediksi|proyeksi|saham|penjualan")),
    ("bencana", 3, [R(r"\bgempa\b|tsunami|erupsi|banjir\ besar|darurat\ nasional"), R(r"magnitudo\ [6-9]|\bm\ ?[6-9][,.]|tsunami|darurat|lumpuh|tewaskan")], None),
]
LABEL_BESAR = {
    "bursa": ("Gerak besar IHSG", "Big IHSG move"), "rupiah": ("Rekor rupiah", "Rupiah record"), "bunga": ("Keputusan suku bunga", "Rate decision"),
    "peringkat": ("Peringkat Indonesia", "Indonesia's rating"), "pejabat": ("Pergantian pejabat", "Change of officials"), "kebijakan": ("Aturan baru", "New rule"),
    "minyak": ("Guncangan minyak", "Oil shock"), "perang": ("Konflik militer", "Military conflict"), "komoditas": ("Rekor komoditas", "Commodity record"),
    "bencana": ("Bencana", "Disaster"),
}


def besar(judul):
    for kode, bobot, pola, bukan in BESAR:
        if all(p.search(judul) for p in pola) and not (bukan and bukan.search(judul)):
            return kode, bobot
    return None, 0


# ---------- saringan ----------
# Selalu dibuang, juga bila menyebut peristiwa besar.
SAMPAH = R(r"""\bvideo\b\s*[:;] | \bfoto\b\s*: | \bpodcast\b | \binfografi | kumpulan\ berita | terbaru\ dan\ terkini | berita\ (terkini|populer) | \btop\ berita\b |
  \bpegadaian\ hari\ ini | perhiasan\ hari\ ini | cicil\ emas | \bzodiak\b | jadwal\ operasional | buka\ (normal|kembali)\b.*(libur|desember|januari) | \bkurs\ (dolar|hari)\b.*\bdi\ (bca|bri|bni|bank) |
  dam\ haji | \bpromo\b | \bvoucher\b | cara\ (mengatasi|menghindari|membuang|mengelola|daftar|cek)\b | \bkonser\b | \bbts\b""")
# Relevan untuk pasar walau judulnya tanpa kata "saham".
KEBIJAKAN = R(r"""\bdhe\b | devisa | \broyalti\b | \bpnbp\b | \brkab\b | batu\ ?bara | \bnikel\b | \btimah\b | \bbauksit\b | \bcpo\b | \bsawit\b | bbm\ (bersubsidi|subsidi) | subsidi\ bbm | harga\ bbm |
  pertumbuhan\ ekonomi | \bcadangan\ devisa\b | \butang\ pemerintah\b | surat\ utang | \bsbn\b | \bstimulus\b | \btarif\ listrik\b | \bpph\b | \bppn\b | tax\ ratio | penerimaan\ pajak |
  \bopec | \bhormuz\b | wall\ street | \bnvidia\b | \bcip\b | \bchip\b | perang\ dagang | \bpmi\b | upah\ minimum | \bump\b | \bpsel\b | hilirisasi | kredit\ (macet|perbankan|umkm)""")
KODE4 = re.compile(r"(?<![\w-])([A-Z]{4})(?![\w-])")
KATA4 = {"NAIK", "PADA", "BUAT", "BACA", "BUKA", "BELI", "LABA", "UANG", "KOTA", "DATA", "BANK", "LIVE", "LIFE", "WIFI", "FILM"}
_P = None


def pencocok():
    global _P
    if _P is None:
        from update_stocknews import Pencocok  # diimpor di sini agar tidak melingkar dengan update_live
        _P = Pencocok()
    return _P


BUKAN_KODE = {"IHSG", "BUMN", "BUMD", "OPEC", "NATO", "NASA", "IATA", "MSCI", "KSEI", "BPJS", "APBN", "APBD", "UMKM", "RKAB", "PNBP", "RUPS", "KPPU", "PLTU", "PLTS", "PLTA", "PLTP", "PSEL", "FOMC", "NYSE", "BPKP", "LPEI", "LPEM", "HMETD", "ESDM"}
KENAL = set()                                           # kode di luar daftar emiten yang pernah ditulis dalam kurung, mis. "(KIAS)"


# Nama yang belum ada di daftar emiten atau daftar panggilan.
NAMA_LAIN = {"Adhi Karya": "ADHI", "Wijaya Karya": "WIKA", "Avian Brands": "AVIA", "Bank Banten": "BEKS", "Keramika Indonesia": "KIAS", "Dana Brata": "TEBE", "Waskita Karya": "WSKT", "Garuda Indonesia": "GIAA", "Bank Mandiri": "BMRI"}


def kenali(arts):
    KENAL.update(k for k in load("mcap.json", {}).get("items", {}) if re.fullmatch("[A-Z]{4}", k))
    for a in arts:
        KENAL.update(w for w in re.findall(r"\(([A-Z]{4})\)", a["title"]) if w not in BUKAN_KODE)


def kode_di(judul):
    """Kode saham dari judul: dalam kurung, huruf besar, nama lengkap, atau nama panggilan. Urut kemunculan."""
    P = pencocok()
    ada = P.cocok(judul)
    ada |= {m.group(1) for m in KODE4.finditer(judul) if m.group(1) in KENAL and m.group(1) not in KATA4 and not (m.group(1) == "WIKA" and re.match(r" (Gedung|Beton|Realty)", judul[m.end():]))}
    ada |= {k for n, k in NAMA_LAIN.items() if n in judul}
    if "WEGE" in ada or "WTON" in ada:
        ada.discard("WIKA")
    pos = lambda k: min([judul.find(x) for x in [k] + P.alias.get(k, []) + [P.nama.get(k, k)] if judul.find(x) >= 0] or [999])
    return sorted(ada, key=pos)


def layak(a, HARD, SOFT, CORP, RELEVAN):
    t = a["title"]
    if SAMPAH.search(t) or len(t.split()) < 4:
        return False
    if besar(t)[0]:
        return True
    if HARD.search(t) or (SOFT.search(t) and not CORP.search(t)):
        return False
    teks = t if a.get("media") == "Bloomberg Technoz" else t + " " + a.get("desc", "")
    return bool(RELEVAN.search(teks) or KEBIJAKAN.search(t) or kode_di(t))


# ---------- penggabungan ----------
GANTI = [(re.compile(p), r) for p, r in [
    (r"\bBRI Danareksa( Sekuritas)?\b|\bBRIDS\b", "danareksa"), (r"\bAmerika Serikat\b|\bAS\b|\bGedung Putih\b", "usaa"), (r"\b(Cina|Tiongkok)\b", "china"),
    (r"(?i)\bdolar as\b", "dolarusd"), (r"(?i)\bbatu bara\b", "batubara"), (r"(?i)\bright issue\b", "rights issue"), (r"(?i)\bdevisa hasil ekspor\b", "dhe"),
    (r"(?i)\bbunga acuan\b|\bsuku bunga\b|\bbi[- ]rate\b", "sukubunga"), (r"(?i)\bcip\b|\bchips\b", "chip"), (r"(?i)\bruu\b", "uu"), (r"(?i)\btahun baru\b", ""), (r"(?i)\bkaleidoskop 20\d\d:?", "")]]
HENTI = set("""yang dan di ke dari untuk pada dengan ini itu dalam akan jadi atau juga karena oleh sebagai bisa lebih masih telah sudah hingga sampai capai tahun hari bulan pekan
per rp us juta miliar triliun persen saham emiten tbk pt siap siapkan bakal naik turun ada tak tidak cek simak berapa begini apa kata soal usai jelang terbaru baru lagi para bagi saat sejak
kini mulai masuk punya buat bukan tapi malah justru makin kian agar supaya sang satu dua tiga empat lima jumbo resmi hari akhir awal depan tetap fokus potensi berpotensi biaya lewat dapat bagikan tebar pekan ungkap sebut dorong perkuat genjot gelar raih
senin selasa rabu kamis jumat sabtu minggu januari februari maret april mei juni juli agustus september oktober november desember 2025 2026 2027 the of""".split())
ANGKA = re.compile(r"(?<![\w/])(\d{1,3}(?:[.,]\d{1,3})+|\d{2,})(?![\w/])")


def kata(judul, kodes):
    s = judul
    P = pencocok()
    for k in kodes:                                     # nama perusahaan -> kodenya
        for n in sorted([P.nama.get(k, "")] + P.alias.get(k, []), key=len, reverse=True):
            if len(n) >= 3:
                s = re.sub(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", k, s, flags=re.I if len(n) > 5 else 0)
    for rx, r in GANTI:
        s = rx.sub(r, s)
    out = set()
    for w in re.findall(r"[a-z0-9]+", s.lower()):
        if len(w) < 3 or w in HENTI or w.isdigit():
            continue
        for ak in ("nya", "kan"):
            if w.endswith(ak) and len(w) - len(ak) >= 4:
                w = w[: -len(ak)]
        m = re.match(r"(?:meng|meny|mem|men|me|di|ter|ber)([a-z]{4,})$", w)
        if m:
            w = m.group(1)
        out.add(w)
    return out


def angka(judul):
    """Angka khas (nilai, persen, level). Tahun dan tanggal tidak dihitung."""
    out = set()
    for m in ANGKA.finditer(re.sub(r"\(\d{1,2}/\d{1,2}(/\d+)?\)|\b\d{1,2}\s(jan|feb|mar|apr|mei|jun|jul|agu|sep|okt|nov|des)\w*", " ", judul, flags=re.I)):
        v = m.group(1)
        if re.fullmatch(r"20[123]\d", v) or len(re.sub(r"\D", "", v)) < 2:
            continue
        out.add(v.replace(".", ","))
    return out


def siap(arts):
    for a in arts:
        a["tickers"] = kode_di(a["title"])
        a["tok"] = kata(a["title"], a["tickers"])
        a["ang"] = angka(a["title"])
        a["bes"], a["bbt"] = besar(a["title"])
        a["pok"] = pokok(a["title"])
        a["neg"] = {re.sub(r"cina|tiongkok", "china", x.lower()) for x in re.findall(NEGARA, a["title"], re.I)} - {"as", "amerika"}
    df = Counter(w for a in arts for w in a["tok"])
    n = max(1, len(arts))
    idf = {w: math.log(1 + n / c) for w, c in df.items()}
    for a in arts:
        a["vec"] = {w: idf[w] for w in a["tok"]}
        a["norm"] = math.sqrt(sum(v * v for v in a["vec"].values())) or 1.0
    return df


def mirip(a, b):
    s = a["vec"].keys() & b["vec"].keys()
    return sum(a["vec"][w] * b["vec"][w] for w in s) / (a["norm"] * b["norm"]), s


ATURAN = [("dhe", R(r"\bdhe\b|devisa\ hasil")), ("rkab", R(r"\brkab\b|kuota\ produksi")), ("pnbp", R(r"tambang.*(pnbp|royalti|jatah\ negara)|pnbp.*tambang|jatah\ negara")),
          ("bbm", R(r"(bbm|pertalite).*(subsidi|naik|harga)|subsidi\ bbm")), ("dsi", R(r"ekspor\ satu\ pintu|\bnadi\b|tata\ kelola\ ekspor|sumberdaya\ indonesia")), ("chip", R(r"(ekspor|pembatasan)\ (ekspor\ )?(cip|chip)|pembatasan\ chip"))]
LISTA = R(r"^\W*(\d+|deretan|daftar|sejumlah|empat|lima|tiga|enam|tujuh)\ (calon\ )?(saham|emiten)|saham\ (pilihan|murah)|\bada\ \d+\ emiten")


def pokok(t):
    return next((k for k, rx in ATURAN if rx.search(t)), None)


def sama(a, b, df, ev):
    ta, tb = set(a["tickers"]), set(b["tickers"])
    if bool(LISTA.search(a["title"])) != bool(LISTA.search(b["title"])) and (ta or tb):
        return False
    if a["pok"] and a["pok"] == b["pok"] and not (ta or tb):
        return True
    if a["bes"] and a["bes"] == b["bes"]:
        if a["bes"] in ("rupiah", "bursa"):
            return True
        if a["bes"] == "perang" and a["neg"] & b["neg"]:
            return True
    # Perang: berita susulan sering tanpa kata "serang" ("Respons Kuba", "Wamenlu Kuba").
    if (a["bes"] == "perang" or b["bes"] == "perang") and a["neg"] & b["neg"] & {"kuba", "iran", "venezuela", "taiwan"} and not (ta | tb):
        return True
    sim, s = mirip(a, b)
    if ta and tb and not ta & tb:
        return sim >= 0.62
    na = a["ang"] & b["ang"]
    khas = [w for w in s if df[w] <= 12]
    if na and len(khas) >= 1 and sim >= 0.12 and any(len(re.sub(r"\D", "", x)) >= 3 for x in na):
        return True
    if ta & tb:
        ea, eb = ev(a["title"]), ev(b["title"])
        if ea and eb and not ea & eb:
            return sim >= 0.45
        if ea & eb - {"kinerja"}:
            return sim >= 0.14
        lain = [w for w in s if w.upper() not in ta | tb]
        return sim >= 0.2 and len(lain) >= 1 and min(len(a["tok"]), len(b["tok"])) >= 4
    if ta or tb:
        return sim >= 0.45 and len(khas) >= 3
    return sim >= 0.38 and len(khas) >= 2


def gabung(arts, ev):
    arts = sorted(arts, key=lambda a: a["time"])
    seen, bersih = {}, []
    for a in arts:                                      # media yang sama, judul yang sama: satu artikel
        k = (a["media"], re.sub(r"[^a-z0-9]+", "", re.sub(r"kaleidoskop 20\d\d", "", a["title"].lower()))[:70])
        if k in seen:
            if "news.google.com" in seen[k]["url"] and "news.google.com" not in a["url"]:
                seen[k]["url"] = a["url"]
            continue
        seen[k] = a
        bersih.append(a)
    df = siap(bersih)
    ev0, ev = ev, lambda t: ev0(t) | ({"float"} if re.search(r"free float", t, re.I) else set())
    groups = []
    for a in bersih:
        best, nilai = None, 0
        for g in groups:
            c = [b for b in g if sama(a, b, df, ev)]
            if c and len(c) / len(g) >= (0.34 if len(g) > 3 else 0.01):
                v = len(c) / len(g) + max(mirip(a, b)[0] for b in c)
                if v > nilai:
                    best, nilai = g, v
        if best is None:
            groups.append([a])
        else:
            best.append(a)
    return groups


UMPAN = R(r"\?|!|\bsimak\b|\bcek\b|\bbegini\b|ini\ (alasan|penyebab|daftar|dia|kata|proyeksi|prospek|sentimen|respons)|\bternyata\b|\bintip\b|wajib\ tahu|ada\ apa|babak\ belur|mengganas|\bmenguji\b")


RAMAL = R(r"\bbisa\b|berpotensi|prediksi|proyeksi|diproyeksi|diramal|dibayangi|^\W*(dampak|respons|ketegangan|menakar|menanti)|ekonom|optimistis")


def judul_wakil(g):
    """Judul yang paling mewakili: mirip dengan judul lain di topik yang sama, bukan judul pancingan."""
    if len(g) == 1:
        return g[0]
    def nilai(a):
        s = sum(mirip(a, b)[0] for b in g if b is not a) / (len(g) - 1)
        n = len(a["title"])
        return s - (0.35 if UMPAN.search(a["title"]) else 0) + (0.12 if a["ang"] else 0) + (0.12 if a["bes"] else 0) - (0.1 if n > 105 or n < 48 else 0) - (0.3 if RAMAL.search(a["title"]) else 0)
    return max(g, key=lambda a: (round(nilai(a), 4), a["time"]))


# ---------- kategori ----------
ASING = R(r"\bthe\ fed\b|\btrump\b|wall\ street|\bchina\b|\bcina\b|tiongkok|jepang|\beropa\b|rusia|ukraina|\bkuba\b|\biran\b|israel|singapura|malaysia|\bopec|gedung\ putih|nvidia|openai|\bhormuz\b|vietnam|india\b|\bkorea\b|amerika|\bas\b(?=\ )|bursa\ asia|samsung|\becb\b|houthi|lebanon|turki|arab")
LOKAL = R(r"\bri\b|indonesia|rupiah|\bbei\b|\bihsg\b|\bojk\b|\bbi\b|emiten|bank\ indonesia|danantara|pemerintah|prabowo|menkeu|airlangga|jakarta|\btbk\b|\besdm\b|purbaya|bapanas|\bumkm\b")
RX_REG = R(r"suspensi|suspend|\buma\b|delisting|free\ float|\bhsc\b|\bsanksi\b|\bdenda\b|manipulasi|goreng\ saham|papan\ pemantauan|full\ call|\bkppu\b|gugat|korupsi|kejaksaan|\bpkpu\b|pailit|\bpojk\b")
RX_ATUR = R(r"\bojk\b|\bbei\b|bursa\ efek|\baturan\b|regulasi|\bizin\b|undang|\buu\b|\bpmk\b|perpres|\bpp\ no|ketentuan|kebijakan\ (tata\ kelola|ekspor)|pengawasan|\blps\b|wajib|larang")
RX_AKSI = R(r"dividen|rights?\s*issue|hmetd|buyback|\bipo\b|penawaran\ umum|akuisisi|caplok|merger|penggabungan|gabungkan|divestasi|\brups|stock\ split|tender\ offer|private\ placement|obligasi|sukuk|\bmtn\b|pinjaman|sindikasi|suntik|"
            r"ekspansi|pabrik|kontrak|kerja\ sama|gandeng|direksi|komisaris|\bdirut\b|pengendali|anak\ usaha|spin.?off|listing|jaminan|konversi\ (utang|piutang)|kepemilikan|lepas\ .*saham|borong|proyek|investasi")
RX_KIN = R(r"\blaba\b|\brugi\b|pendapatan|penjualan|kinerja|\bebitda\b|produksi|target|volume|kapasitas|okupansi|kredit|margin|prospek|tumbuh|membukukan|catat")
RX_MAKRO = R(r"suku\ bunga|\bbi[\s-]rate\b|inflasi|\bpdb\b|ekonomi|\bapbn\b|anggaran|pajak|\bppn\b|cukai|ekspor|impor|neraca|cadangan\ devisa|\bdhe\b|rupiah|\bkurs\b|harga\ minyak|\bbbm\b|danantara|\bbumn\b|stimulus|subsidi|\bpmi\b|utang\ pemerintah|\bsbn\b|surat\ utang|\bpnbp\b|royalti|\brkab\b|upah|investasi|harga\ (emas|pangan|beras|komoditas)|emas|daya\ beli|tarif")


def kategori(judul, semua, kodes, bes):
    if bes in ("rupiah", "bunga", "pejabat", "bencana", "bursa", "peringkat"):
        return "Global" if bes == "bunga" and not LOKAL.search(semua) and ASING.search(semua) else "Makro"
    if bes == "kebijakan":
        return "Regulasi"
    if bes in ("perang", "minyak", "komoditas"):
        return "Global"
    if kodes:
        if RX_REG.search(judul):
            return "Regulasi"
        aksi = len(RX_AKSI.findall(semua))
        kin = len(RX_KIN.findall(semua))
        return "Aksi korporasi" if aksi and aksi >= kin * 0.6 else "Kinerja"
    if ASING.search(judul) and not LOKAL.search(judul):
        return "Global"
    if RX_REG.search(judul) or RX_ATUR.search(judul):
        return "Regulasi"
    if re.search(r"\bIPO\b|akuisisi|merger|obligasi|sukuk|dividen", judul, re.I) and not RX_MAKRO.search(judul):
        return "Aksi korporasi"
    if RX_MAKRO.search(judul):
        return "Makro"
    return "Industri"


# ---------- dampak ----------
RX_BERAT = R(r"rights?\s*issue|private\ placement|akuisisi|caplok|merger|tender\ offer|delisting|suspensi|gagal\ bayar|\bpailit\b|\bpkpu\b|divestasi|pengendali\ baru|stock\ split|konversi\ (utang|piutang)|ambil\ alih|dilepas")
RX_SEDANG = R(r"dividen|buyback|obligasi|sukuk|kontrak|\blaba\b|\brugi\b|pendapatan|pinjaman|jaminan|proyek|capex|\brups|free\ float|kerja\ sama|gandeng|akuisisi|kuota|\bizin\b|penjualan")
RX_DATA = R(r"inflasi|\bpdb\b|neraca\ (dagang|perdagangan|pembayaran)|cadangan\ devisa|\bpmi\b|\bsbn\b|surat\ utang|\bapbn\b|\bbbm\b|\brkab\b|royalti|\bpnbp\b|\bdhe\b|suku\ bunga|\bbi[\s-]rate\b|\bthe\ fed\b|wall\ street|\bmsci\b|net\ sell|arus\ modal")
RX_RINGAN = R(r"\bsimak\b|\bcek\b|\bintip\b|\bprofil\b|\bbedah\b|\bmengenal\b|kaleidoskop|\btips\b|\bcara\b|ini\ (daftar|dia)|deretan|\bdaftar\b|rekomendasi|target\ harga|saham\ pilihan|\bpilihan\b|\bprospek\b|penghargaan|raih\ .*award|\bcsr\b|beasiswa|\bumkm\b|digitalisasi|jadwal|opini|menakar|menguji|"
             r"strategi|perluas\ pasar|festival|mengintip|jelang\ tutup\ tahun|dampak\ el\ nino|terungkap|nama-namanya|\blibur\b|wealth\ management|literasi|edukasi|natal|anak\ usaha$|dari\ anak\ usaha|\bkrl\b|\blrt\b|tahun\ baru|restorasi|\bpetani\b|perajin|lestari|pelanggan|diversifikasi")


def dampak(judul, semua, kodes, kat, bes, bbt, nmedia, nart, mcap):
    """Bobot 0-10 dan alasan. Alasan adalah kode pendek yang diterjemahkan aplikasi."""
    s, why = 0.0, []
    if bes:
        s += bbt
        why.append("b:" + bes)
    if nmedia > 1:
        s += min(3, (nmedia - 1) * 1.1)
        why.append("m:" + str(nmedia))
    s += min(1.6, 0.45 * math.log2(nart)) if nart > 1 else 0
    if kodes:
        berat, sedang = RX_BERAT.search(semua), RX_SEDANG.search(semua)
        s += 2.6 if berat else 1.5 if sedang else 0.6
        if berat:
            why.append("a:berat")
        mc = max((mcap.get(k, 0) for k in kodes), default=0)
        if mc >= 1e14:
            s += 1.1
            why.append("u:besar")
        elif mc >= 1e13:
            s += 0.5
    elif not bes:
        s += 1.4 if RX_DATA.search(judul) else 0.3
        if kat == "Regulasi" and re.search(r"\bojk\b|\bbei\b|free float|saham|emiten|ekspor|tambang", judul, re.I):
            s += 0.8
        if kat == "Industri":
            s -= 0.5
    if RX_RINGAN.search(judul) and not bes:
        s -= 1.5
    if re.search(r"\d[\d.,]*\s?(triliun|miliar|%|persen|t\b)", semua, re.I) and not bes:
        s += 0.4
    return round(max(0.0, min(10.0, s)), 2), why


# ---------- agenda ----------
BULAN = {b: i + 1 for i, x in enumerate("jan feb mar apr mei jun jul agu sep okt nov des".split()) for b in [x]}
TGL = re.compile(r"(?<!\d)(\d{1,2})(?:\s*[-–]\s*\d{1,2})?\s+(jan|feb|mar|apr|mei|jun|jul|agu|sep|okt|nov|des)[a-z]*\.?(?:\s+(20\d\d))?", re.I)
JENIS = [
    ("cum", ("Cum date dividen", "Dividend cum date"), R(r"cum[\s-]?(date|dividen)")),
    ("bayar", ("Dividen dibayar", "Dividend paid"), R(r"(pembayaran|dibayar\w*|bayar).{0,24}dividen|dividen.{0,24}(dibayar|cair)|^\s*pembayaran|tanggal\ pembayaran")),
    ("rups", ("RUPS", "Shareholder meeting"), R(r"\brupslb?\b|rapat\ umum\ pemegang\ saham")),
    ("rights", ("Rights issue", "Rights issue"), R(r"(perdagangan|pelaksanaan|cum|periode).{0,20}(hmetd|rights?\ issue)|(hmetd|rights?\ issue).{0,30}(berlangsung|dimulai|diperdagangkan)")),
    ("ipo", ("IPO: masa penawaran atau pencatatan", "IPO offer or listing"), R(r"(masa\ penawaran|penawaran\ umum|book\ ?building|pencatatan|listing|melantai).{0,40}")),
    ("split", ("Stock split", "Stock split"), R(r"stock\ split|pemecahan\ saham")),
    ("tender", ("Tender offer", "Tender offer"), R(r"tender\ offer|penawaran\ tender")),
    ("aturan", ("Aturan mulai berlaku", "Rule takes effect"), R(r"(mulai\ berlaku|\bberlaku\b|efektif)")),
    ("tenggat", ("Tenggat", "Deadline"), R(r"tenggat|paling\ lambat|batas\ (akhir|waktu)|jatuh\ tempo")),
]


def tanggal(m, acuan):
    d, b, y = int(m.group(1)), BULAN[m.group(2).lower()[:3]], m.group(3)
    try:
        if y:
            return date(int(y), b, d)
        x = date(acuan.year, b, d)
        return x if x >= acuan - timedelta(days=60) else date(acuan.year + 1, b, d)
    except ValueError:
        return None


PASAR = R(r"ekspor|impor|saham|bursa|emiten|pajak|\bppn\b|cukai|royalti|tambang|sawit|batu\ ?bara|nikel|\bbank|\bojk\b|\bbei\b|indeks|free\ float|\bbbm\b|\bchip\b|modal|asuransi")
SINGKAT = re.compile(r"\b[A-Z]{2,}(?:-[A-Z]{2,})?\b")


def agenda(topics, ringkas, now, emiten, hari=45):
    """[{d: tanggal, j: jenis, k: kode saham, n: judul berita, p: kalimat yang memuat tanggal, id, u}] dari hari ini sampai `hari` ke depan.
    Tanggal harus tertulis di judul atau ringkasan; "pekan ini" tidak ditebak."""
    t0, akhir = now.date(), now.date() + timedelta(days=hari)
    out, kode_ok = {}, set(emiten)

    def tambah(d, j, kodes, **x):
        if not d or not (t0 <= d <= akhir):
            return
        for k in (kodes or [""])[:4]:
            key = (d.isoformat(), j, k or x.get("n", "")[:40])
            lama = out.get(key)
            if not lama or (x.get("ai") and not lama.get("ai")):
                out[key] = {"d": d.isoformat(), "j": j, "k": k, **{a: b for a, b in x.items() if b and a != "ai"}, **({"ai": 1} if x.get("ai") else {})}

    def urai(teks, kodes, acuan, **x):
        for kal in re.split(r"(?<=[.;])\s+|;\s*", teks):
            for m in TGL.finditer(kal):
                kiri = re.split(r",|;|\bdan\b", kal[: m.start()])[-1][-70:]
                lok = kiri + " " + kal[m.end(): m.end() + 24]
                j = next((c for c, _, rx in JENIS if rx.search(kiri)), None) or next((c for c, _, rx in JENIS if c not in ("ipo", "bayar") and rx.search(lok)), None)
                if not j:
                    continue
                ks = [k for k in KODE4.findall(kal) if k in kode_ok] or kodes
                if j in ("cum", "bayar", "rups", "rights", "ipo", "split", "tender") and not ks:
                    continue
                if j in ("aturan", "tenggat") and not ks and not re.search(r"\b(20\d\d)\b", m.group(0)):
                    continue
                tambah(tanggal(m, acuan), j, ks, p=kal.strip(), **x)

    for t in topics:
        for s in t["sources"]:
            urai(s["title"], kode_di(s["title"]), datetime.fromisoformat(s["time"]).date(), id=t["id"], u=s["url"], m=s["media"], n=s["title"])
    batas = (now - timedelta(days=30)).isoformat()
    for i, it in ringkas.items():
        if it.get("at", "") < batas:
            continue
        ac = datetime.fromisoformat(it["at"]).date()
        ks = kode_di(it.get("title", ""))[:3]
        u = (it.get("urls") or [""])[0]
        for g in it.get("agenda") or []:
            try:
                tambah(date.fromisoformat(g["d"]), g.get("j") or "lain", [g["k"]] if g.get("k") in kode_ok else [], id=i, u=u, n=g.get("n"), ai=1)
            except (KeyError, ValueError, TypeError):
                continue
        for p in it.get("points") or []:
            urai(p, ks, ac, id=i, u=u, n=it.get("title"))
    # Aturan atau tenggat yang sama ditulis beberapa berita: ambil satu, yang kalimatnya paling lengkap.
    hasil = []
    for x in sorted(out.values(), key=lambda x: (x["d"], x["j"], x["k"], -len(x.get("p", "")))):
        if x["j"] in ("aturan", "tenggat"):
            tx = x.get("p", "") + " " + x.get("n", "")
            if not x["k"] and not PASAR.search(tx):
                continue
            sg, tk = set(SINGKAT.findall(tx)) - {"RI", "AS", "OJK", "BEI", "ESDG", "PT"}, kata(tx, [])
            pk = pokok(tx)
            if any(y["d"] == x["d"] and y["j"] == x["j"] and ((pk and pk == y["_p"]) or sg & y["_s"] or len(tk & y["_t"]) >= max(3, 0.3 * min(len(tk), len(y["_t"])))) for y in hasil if "_s" in y):
                continue
            x["_s"], x["_t"], x["_p"] = sg, tk, pk
        hasil.append(x)
    for x in hasil:
        x.pop("_s", None)
        x.pop("_t", None)
        x.pop("_p", None)
    # Rilis data dan rapat bank sentral dari kalender halaman Macroeconomy (nama dalam bahasa Inggris, diterjemahkan aplikasi).
    M = load("macro_live.json", {})
    for g in ("id", "global"):
        for c in (M.get(g) or {}).get("calendar") or []:
            try:
                d = date.fromisoformat(c["date"])
            except (KeyError, ValueError, TypeError):
                continue
            if t0 <= d <= t0 + timedelta(days=21):
                hasil.append({"d": c["date"], "j": "makro", "k": "", "n": c.get("name", ""), "m": c.get("publisher", "")})
    return sorted(hasil, key=lambda x: x["d"])[:80]


def topik(g):
    """Satu kelompok artikel -> topik."""
    import hashlib
    w = judul_wakil(g)
    hit = Counter(k for a in g for k in a["tickers"])
    # Kode yang hanya muncul di sebagian kecil judul (mis. daftar "BBCA, BBNI, BBRI") tidak ikut mewakili topik besar.
    kodes = [k for k, n in sorted(hit.items(), key=lambda x: (-x[1], (w["tickers"] + [x[0]]).index(x[0])))
             if n >= max(1, len(g) * 0.25)][:6]
    bes = Counter(a["bes"] for a in g if a["bes"]).most_common(1)
    bes = bes[0][0] if bes and (bes[0][1] >= len(g) * 0.3) else None
    if bes in ("rupiah", "bursa", "perang", "bunga", "peringkat", "pejabat"):
        kodes = []
    semua = " ".join(a["title"] for a in g)
    ds = next((a for a in [w] + g if a.get("desc")), None)
    return {
        "id": hashlib.sha1(g[0]["url"].encode()).hexdigest()[:12], "title": w["title"], "category": kategori(w["title"], semua, kodes, bes), "tickers": kodes,
        "summary": ds["desc"] if ds else "", "summaryFrom": ds["media"] if ds else None, "_bes": bes, "_bbt": next((b for c, b, *_ in BESAR if c == bes), 0),
        "sources": [{"media": a["media"], "time": a["time"], "url": a["url"], "title": a["title"]} for a in g],
    }


def nilai_topik(t, mcap):
    bes, bbt = t.pop("_bes"), t.pop("_bbt")
    semua = " ".join(s["title"] for s in t["sources"])
    t["w"], t["why"] = dampak(t["title"], semua, t["tickers"], t["category"], bes, bbt, len({s["media"] for s in t["sources"]}), len(t["sources"]), mcap)
    return t
