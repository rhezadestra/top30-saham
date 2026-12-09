"""Cover riset gaya institusional (halaman pertama laporan).

Template dan ilustrasi SVG diambil dari claude/proto.html (blok /*RCOVER*/ ... /*/RCOVER*/), jadi aplikasi dan PDF
memakai sumber yang sama.

Pakai:
  python3 scripts/riset_cover.py check ID       -> validasi cover di data/riset/ID.json
  python3 scripts/riset_cover.py html ID out.html
Fungsi cover_pdf(r, path) dipakai riset_export.py untuk membuat halaman cover PDF (butuh Playwright + Chromium).
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS = ["Kinerja", "Pendorong", "Risiko", "Utang", "Kepemilikan", "Perlu dicek"]
LIM_JUDUL, LIM_ISI = 50, 150


def assets():
    s = open(os.path.join(ROOT, "claude", "proto.html"), encoding="utf-8").read()
    m = re.search(r"/\*RCOVER\*/(.*?)/\*/RCOVER\*/", s, re.S)
    return json.loads(m.group(1))


def check(c):
    e, ok = [], lambda v: isinstance(v, str) and v.strip() != ""
    if not isinstance(c, dict):
        return ["cover bukan objek"]
    for k in ("tanggal", "ticker", "nama_emiten", "sektor", "judul_tesis"):
        if not ok(c.get(k)):
            e.append(k + " kosong")
    if ok(c.get("judul_tesis")) and len(c["judul_tesis"]) > LIM_JUDUL:
        e.append(f"judul_tesis > {LIM_JUDUL} karakter")
    if ok(c.get("tanggal")) and c["tanggal"] != c["tanggal"].upper():
        e.append("tanggal harus huruf kapital")
    for g, ks in (("harga", ("nilai", "tanggal", "catatan")), ("valuasi", ("pe", "pbv", "margin_ebitda")), ("skor", ("red_flag", "manajemen", "orang_dalam"))):
        if not isinstance(c.get(g), dict):
            e.append(g + " tidak ada"); continue
        for k in ks:
            if not ok(str(c[g].get(k) if c[g].get(k) is not None else "")):
                e.append(f"{g}.{k} kosong")
    rk = c.get("ringkasan")
    if not isinstance(rk, list) or len(rk) != 6:
        e.append("ringkasan harus tepat 6 butir")
    else:
        for i, x in enumerate(rk):
            if not isinstance(x, dict) or x.get("label") != LABELS[i]:
                e.append(f"ringkasan[{i}].label harus {LABELS[i]}")
            if not isinstance(x, dict) or not ok(x.get("isi")):
                e.append(f"ringkasan[{i}].isi kosong")
            elif len(x["isi"]) > LIM_ISI:
                e.append(f"ringkasan[{i}].isi > {LIM_ISI} karakter ({len(x['isi'])})")
    kp = c.get("kpi")
    if not isinstance(kp, list) or len(kp) != 4:
        e.append("kpi harus tepat 4 butir")
    else:
        for i, x in enumerate(kp):
            for k in ("label", "nilai", "catatan"):
                if not isinstance(x, dict) or not ok(x.get(k)):
                    e.append(f"kpi[{i}].{k} kosong")
    return e


def illu(c, svg):
    if c.get("ilustrasi") in svg:
        return c["ilustrasi"]
    s = str(c.get("sektor", "")).lower()
    has = lambda ws: any(w in s for w in ws)
    if has(["nikel", "nickel", "baterai", "battery"]): return "nikel"
    if has(["jasa pertambangan", "kontraktor tambang", "mining contractor", "mining services"]): return "tambang"
    if has(["batu bara", "batubara", "coal"]): return "batubara"
    if has(["lepas pantai", "offshore", "pelayaran", "kapal", "shipping"]): return "offshore"
    if has(["kawasan industri", "industrial estate", "industrial park"]): return "kawasan"
    if has(["konstruksi", "construction", "kontraktor"]): return "konstruksi"
    if has(["internet", "isp", "broadband", "wi-fi", "wifi", "fiber"]): return "internet"
    if has(["telekom", "telco", "telecom", "digital", "menara", "data center"]): return "telko"
    if has(["bank", "keuangan", "finans", "financ", "asuransi", "multifinance", "sekuritas"]): return "bank"
    if has(["energi", "energy", "batu bara", "batubara", "coal", "tambang", "mining", "minyak", "oil", "gas", "listrik", "nikel", "aluminium", "logam", "metal"]): return "energi"
    if has(["konsumer", "consumer", "ritel", "retail", "makanan", "minuman", "food", "barang konsumsi", "fmcg"]): return "konsumer"
    if has(["properti", "property", "real estate", "konstruksi", "construction", "kawasan", "perumahan"]): return "properti"
    return "umum"


def fill(c):
    a = assets()
    def get(p):
        o = c
        for k in re.sub(r"\[(\d+)\]", r".\1", p).split("."):
            if o is None: return None
            o = o[int(k)] if isinstance(o, list) else o.get(k)
        return o
    out = a["tpl"].replace("{{ilustrasi_svg}}", a["svg"][illu(c, a["svg"])])
    out = re.sub(r"\{\{([a-z_]+(?:\[\d\])?(?:\.[a-z_]+)?)\}\}", lambda m: html.escape("n/a" if get(m.group(1)) in (None, "") else str(get(m.group(1)))), out)
    assert "{{" not in out, "placeholder tersisa"
    return out


def page_html(c):
    return ("<!doctype html><html><head><meta charset='utf-8'><style>@page{size:A4;margin:0}html,body{margin:0;padding:0}"
            ".rcv-page{print-color-adjust:exact;-webkit-print-color-adjust:exact;break-after:page;overflow:hidden}</style></head><body>" + fill(c) + "</body></html>")


def cover_pdf(r, path):
    """Tulis cover satu halaman A4 ke path. Kembalikan True bila berhasil."""
    c = r.get("cover")
    if not c or check(c):
        return False
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 794, "height": 1123})
        pg.set_content(page_html(c), wait_until="load")
        try: pg.wait_for_load_state("networkidle", timeout=4000)
        except Exception: pass
        pg.pdf(path=path, format="A4", print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"}, page_ranges="1")
        b.close()
    return True


if __name__ == "__main__":
    cmd, rid = sys.argv[1], sys.argv[2]
    r = json.load(open(os.path.join(ROOT, "data", "riset", rid + ".json"), encoding="utf-8"))
    errs = check(r.get("cover"))
    if cmd == "check":
        print("OK" if not errs else "GAGAL:\n- " + "\n- ".join(errs)); sys.exit(1 if errs else 0)
    if cmd == "html":
        open(sys.argv[3], "w", encoding="utf-8").write(page_html(r["cover"])); print("ok")


def stamp_logo(path, skip_first=True):
    """Tempel logo Destra Media kecil di pojok kanan atas tiap halaman isi PDF (cover sudah punya logo sendiri)."""
    import io
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    logo = os.path.join(ROOT, "assets", "logo-destra-mark.png")
    if not os.path.exists(logo):
        return False
    rd = PdfReader(path); w = PdfWriter(); img = ImageReader(logo); iw, ih = img.getSize()
    for i, pg in enumerate(rd.pages):
        if not (skip_first and i == 0):
            W, H = float(pg.mediabox.width), float(pg.mediabox.height)
            lw = 20; lh = lw * ih / iw
            buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H))
            c.drawImage(img, W - 22 - lw, H - 14 - lh, lw, lh, mask="auto"); c.save()
            buf.seek(0); pg.merge_page(PdfReader(buf).pages[0])
        w.add_page(pg)
    tmp = path + ".logo.pdf"; w.write(tmp); os.replace(tmp, path)
    return True
