#!/usr/bin/env python3
"""Ubah laporan riset data/riset/ID.json menjadi ID.pdf (tombol Download > PDF).

File Word (.docx) dibuat langsung di browser, jadi di sini hanya opsional (--docx).
Pakai: python3 scripts/riset_export.py ID [ID ...] [--docx]      (tanpa ID: semua laporan yang belum punya PDF)
Butuh python-docx dan reportlab. Font Unicode: DejaVu Sans jika ada, selain itu Helvetica.
"""
import json
import os
import re
import sys
from datetime import datetime
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "riset")
NOTE = "Bahan riset dari sumber publik, bukan rekomendasi beli atau jual. Dibuat dengan AI dan bisa keliru; cek angka penting di sumbernya."
# Judul bagian dalam bahasa Inggris; isi laporan tetap bahasa Indonesia.
SEC_EN = {"laporan": "Full Stock Research Report", "kinerja": "Earnings Call Breakdown", "redflag": "Red Flag Detector",
          "moat": "Competitive Moat Analysis", "valuasi": "Valuation Comparison", "katalis": "Stock Catalyst Calendar",
          "manajemen": "Management Quality Review", "debat": "Bull vs. Bear Debate", "pemula": "Beginner Stock Checklist",
          "kepemilikan": "Analisa Transaksi Kepemilikan Saham", "tesis": "Matriks Tesis"}
title_of = lambda s: SEC_EN.get(s.get("id"), s.get("judul", ""))
BULAN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()


def when(iso):
    d = datetime.fromisoformat(iso)
    return f"{d.day} {BULAN[d.month - 1]} {d.year}, {d:%H.%M} WIB"


# ---------- Markdown terbatas -> blok (dengan penanda sentimen negatif) ----------
NEG_RE = re.compile(r"(bear|risiko(?!\s*naik)|\brisk|bahaya|red\s*flag|ancaman|threat|downside|kelemahan|kekhawatiran|khawatir|negatif|devil|advokat setan|pesimis|tantangan|hambatan|concern|penurunan|melemah|merosot|jebakan|kontra\b|waspada|dicermati|\bminus\b|\brugi\b|\blemah\b|melambat)", re.I)
BULL_START = re.compile(r"^\s*\**\s*(analis\s+)?(bull|upside|optimis|kekuatan|keunggulan)", re.I)
STATUS_LEGEND = re.compile(r"^\s*\U0001F7E2")  # baris legenda status 🟢/🟡/🔴 bukan kalimat negatif
is_neg = lambda t: not STATUS_LEGEND.match(t) and not BULL_START.match(t) and bool(NEG_RE.search(t))
# Status Matriks Tesis: emoji tidak ada di font PDF, jadi diganti titik berwarna.
STATUS_DOT = {"\U0001F7E2": "#1E8E5A", "\U0001F7E1": "#C99A06", "\U0001F534": "#C0392B"}
ASTRAL = re.compile("[\U00010000-\U0010FFFF\uFE0F]")


def col_widths(rows, total, min_w):
    """Lebar kolom: rata untuk tabel kecil; proporsional ke panjang isi untuk tabel lebar (>= 6 kolom)."""
    n = len(rows[0])
    if n < 6:
        return [total / n] * n
    clean = lambda c: re.sub(r"\[\d+\]|\*\*", "", c)
    wt = [max(sum(len(clean(r[ci])) for r in rows[1:]) / max(1, len(rows) - 1), len(rows[0][ci]) * 1.0, 3) for ci in range(n)]
    wt = [min(w, 60) for w in wt]
    fixed = [False] * n
    for _ in range(n):
        free = total - sum(min_w for f in fixed if f)
        s = sum(w for w, f in zip(wt, fixed) if not f)
        out = [min_w if f else free * w / s for w, f in zip(wt, fixed)]
        low = [i for i in range(n) if not fixed[i] and out[i] < min_w]
        if not low:
            return out
        for i in low:
            fixed[i] = True
    return out
neg_col = lambda h: bool(NEG_RE.search(h)) and not re.search(r"(naik|upside|bull)", h, re.I)


def blocks(md, sec_id=""):
    """Hasil: daftar dict. t: h/p/ul/ol/table; neg = bagian bernada negatif (diberi garis merah)."""
    L = (md or "").replace("\r", "").split("\n")
    out, i, allneg, region = [], 0, sec_id == "redflag", False
    is_sep = lambda r: re.match(r"^\s*\|?\s*:?-{2,}", r) and re.match(r"^[\s|:-]+$", r)
    cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
    special = re.compile(r"^\s*(#{1,6}\s|\||[-*•]\s|\d+[.)]\s)")
    while i < len(L):
        l = L[i]
        if not l.strip():
            i += 1
            continue
        m = re.match(r"^\s*#{1,6}\s+(.*)$", l)
        if m:
            region = is_neg(m.group(1)) and not re.search("bull", m.group(1), re.I)
            out.append({"t": "h", "v": m.group(1), "neg": allneg or region})
            i += 1
            continue
        if re.match(r"^\s*\|", l):
            rows = []
            while i < len(L) and re.match(r"^\s*\|", L[i]):
                rows.append(L[i])
                i += 1
            rows = [cells(r) for r in rows if not is_sep(r)]
            if rows:
                n = max(len(r) for r in rows)
                rows = [r + [""] * (n - len(r)) for r in rows]
                out.append({"t": "table", "rows": rows, "neg": allneg or region, "negcols": [neg_col(h) for h in rows[0]],
                            "negrows": [ri > 0 and (allneg or region or is_neg(r[0])) for ri, r in enumerate(rows)]})
            continue
        done = False
        for kind, pat in (("ul", r"^\s*[-*•]\s+"), ("ol", r"^\s*\d+[.)]\s+")):
            if re.match(pat, l):
                items = []
                while i < len(L) and re.match(pat, L[i]):
                    v = re.sub(pat, "", L[i])
                    items.append({"v": v, "neg": allneg or region or is_neg(v)})
                    i += 1
                out.append({"t": kind, "items": items})
                done = True
                break
        if done:
            continue
        p = [L[i].strip()]
        i += 1
        while i < len(L) and L[i].strip() and not special.match(L[i]) and not re.match(r"^\s*\*\*[^*]{1,40}:?\*\*", L[i]):
            p.append(L[i].strip())
            i += 1
        v = " ".join(p)
        out.append({"t": "p", "v": v, "neg": allneg or region or is_neg(v)})
    return out


def runs(text):
    """Pecah teks inline jadi (teks, tebal, url)."""
    parts, pos = [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*|\[([^\]]+)\]\((https://[^)\s]+)\)", text):
        if m.start() > pos:
            parts.append((text[pos:m.start()], False, None))
        if m.group(1) is not None:
            parts.append((m.group(1), True, None))
        else:
            parts.append((m.group(2), False, m.group(3)))
        pos = m.end()
    if pos < len(text):
        parts.append((text[pos:], False, None))
    return parts


# ---------- DOCX ----------
def to_docx(r, path):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: F401
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)

    def link(par, text, url):
        rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        h = OxmlElement("w:hyperlink")
        h.set(qn("r:id"), rid)
        run = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        c = OxmlElement("w:color")
        c.set(qn("w:val"), "2447C7")
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rpr.append(c)
        rpr.append(u)
        run.append(rpr)
        t = OxmlElement("w:t")
        t.text = text
        t.set(qn("xml:space"), "preserve")
        run.append(t)
        h.append(run)
        par._p.append(h)

    def fill(par, text):
        for t, bold, url in runs(text):
            if url:
                link(par, t, url)
            else:
                par.add_run(t).bold = bold

    doc.add_heading(f"{r['kode']} Research Report · {r.get('nama', '')}", 0)
    meta = doc.add_paragraph(when(r["at"]) + " · Riset AI")
    sk = r.get("skor") or {}
    if sk:
        meta.add_run(f" · Skor red flag {sk.get('redflag', '-')}/10 · Skor manajemen {sk.get('manajemen', '-')}/5"
                     + (f" · Skor sinyal orang dalam {sk['orangdalam']}/5" if sk.get("orangdalam") is not None else ""))
    for run in meta.runs:
        run.font.color.rgb = RGBColor(0x4A, 0x58, 0x6A)
    for i, x in enumerate(r.get("takeaways") or [], 1):
        if i == 1:
            doc.add_heading("Key Takeaways", 1)
        fill(doc.add_paragraph(style="List Number"), x)
    if r.get("ringkas"):
        p = doc.add_paragraph()
        fill(p, r["ringkas"])
        p.runs[0].italic = True if p.runs else None

    for n, s in enumerate(r.get("sections", []), 1):
        doc.add_heading(f"{n}. {title_of(s)}", 1)
        for bl in blocks(s.get("md", ""), s.get("id", "")):
            if bl["t"] == "h":
                doc.add_heading(re.sub(r"\*\*", "", bl["v"]), 2)
            elif bl["t"] == "p":
                fill(doc.add_paragraph(), bl["v"])
            elif bl["t"] in ("ul", "ol"):
                for it in bl["items"]:
                    fill(doc.add_paragraph(style="List Bullet" if bl["t"] == "ul" else "List Number"), it["v"])
            else:
                val = bl["rows"]
                t = doc.add_table(rows=len(val), cols=len(val[0]))
                t.style = "Light Grid Accent 1"
                for ri, row in enumerate(val):
                    for ci, cell in enumerate(row):
                        c = t.cell(ri, ci)
                        c.text = ""
                        fill(c.paragraphs[0], cell)
                        for run in c.paragraphs[0].runs:
                            run.font.size = Pt(9)
                            if ri == 0:
                                run.bold = True
                doc.add_paragraph()

    doc.add_heading("Sources", 1)
    for x in r.get("sumber", []):
        p = doc.add_paragraph(style="List Number")
        if str(x.get("url", "")).startswith("https://"):
            link(p, x.get("judul") or x["url"], x["url"])
        else:
            p.add_run(x.get("judul", ""))
        extra = " · ".join(v for v in (x.get("media"), x.get("tanggal")) if v)
        if extra:
            p.add_run(" · " + extra)
    p = doc.add_paragraph(NOTE)
    for run in p.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x75, 0x83, 0x96)
    doc.save(path)


# ---------- PDF ----------
def to_pdf(r, path):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    base, bold = "Helvetica", "Helvetica-Bold"
    for reg, bd in (("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),):
        if os.path.exists(reg) and os.path.exists(bd):
            pdfmetrics.registerFont(TTFont("DV", reg))
            pdfmetrics.registerFont(TTFont("DV-B", bd))
            pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV", boldItalic="DV-B")
            base, bold = "DV", "DV-B"
    ink, ink2, accent = colors.HexColor("#132030"), colors.HexColor("#4A586A"), colors.HexColor("#2447C7")
    S = {
        "title": ParagraphStyle("t", fontName=bold, fontSize=18, leading=22, textColor=ink, spaceAfter=4),
        "meta": ParagraphStyle("m", fontName=base, fontSize=9, leading=12, textColor=ink2, spaceAfter=8),
        "sum": ParagraphStyle("s", fontName=base, fontSize=10, leading=14, textColor=ink, backColor=colors.HexColor("#E5EAFB"), borderPadding=6, spaceBefore=4, spaceAfter=10),
        "h1": ParagraphStyle("h1", fontName=bold, fontSize=13.5, leading=17, textColor=accent, spaceBefore=12, spaceAfter=5),
        "h2": ParagraphStyle("h2", fontName=bold, fontSize=11, leading=14, textColor=ink, spaceBefore=7, spaceAfter=3),
        "p": ParagraphStyle("p", fontName=base, fontSize=9.5, leading=13.5, textColor=ink, spaceAfter=5, alignment=TA_LEFT),
        "cell": ParagraphStyle("c", fontName=base, fontSize=7.8, leading=10, textColor=ink),
        "cellh": ParagraphStyle("ch", fontName=bold, fontSize=7.8, leading=10, textColor=ink),
        "note": ParagraphStyle("n", fontName=base, fontSize=8, leading=11, textColor=colors.HexColor("#758396"), spaceBefore=10),
    }

    cite = {}
    for k, x in enumerate(r.get("sumber", [])):
        u = x.get("url") or ""
        if u.startswith("https://"):
            cite[str(x.get("n") or k + 1)] = u
    cite_re = re.compile(r"\[(\d{1,3}(?:\s*[,;\u2013-]\s*\d{1,3})*)\]")

    def cite_links(t):
        def one(m):
            return "[" + re.sub(r"\d+", lambda d: f'<link href="{escape(cite[d.group(0)])}" color="#2447C7"><u>{d.group(0)}</u></link>' if d.group(0) in cite else d.group(0), m.group(1)) + "]"
        return cite_re.sub(one, t)

    def inline(text):
        out = []
        for t, b, url in runs(text):
            t = cite_links(escape(t))
            for e, col in STATUS_DOT.items():
                t = t.replace(e, f'<font color="{col}">\u25cf</font>')
            t = ASTRAL.sub("", t)
            if url:
                out.append(f'<link href="{escape(url)}" color="#2447C7"><u>{t}</u></link>')
            else:
                out.append(f"<b>{t}</b>" if b else t)
        return "".join(out)

    width = A4[0] - 36 * mm
    red, red_bg = colors.HexColor("#C0392B"), colors.HexColor("#FBE8E3")

    def redline(items):
        """Kelompokkan flowable bernada negatif berurutan ke dalam kotak bergaris merah di kiri."""
        out, grp = [], []
        def flush():
            if grp:
                box = Table([[grp[:]]], colWidths=[width])
                box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.2, red), ("BACKGROUND", (0, 0), (-1, -1), red_bg),
                                         ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                                         ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
                out.append(box)
                grp.clear()
        for f, neg in items:
            if neg:
                grp.append(f)
            else:
                flush()
                out.append(f)
        flush()
        return out
    story = [Paragraph(escape(f"{r['kode']} Research Report · {r.get('nama', '')}"), S["title"])]
    sk = r.get("skor") or {}
    meta = when(r["at"]) + " · AI Research" + (f" · Red flag score {sk.get('redflag', '-')}/10 · Management score {sk.get('manajemen', '-')}/5" if sk else "") + (f" · Insider signal score {sk['orangdalam']}/5" if sk.get("orangdalam") is not None else "")
    story.append(Paragraph(escape(meta), S["meta"]))
    tk = r.get("takeaways") or []
    if tk:
        story.append(Paragraph("Key Takeaways", ParagraphStyle("kt", parent=S["h1"], textColor=colors.HexColor("#2447C7"))))
        kst = ParagraphStyle("ktp", parent=S["p"], fontSize=10, leading=14.5, spaceAfter=5, leftIndent=14, firstLineIndent=-14)
        for i, x in enumerate(tk, 1):
            neg = bool(NEG_RE.search(x)) and not BULL_START.search(x)
            col = ' color="#B13A22"' if neg else ""
            story.append(Paragraph(f'<font color="#2447C7"><b>{i}.</b></font>&nbsp;&nbsp;<font{col}>{inline(x)}</font>', kst))
        story.append(Spacer(1, 6))
    if r.get("ringkas"):
        story.append(Paragraph(inline(r["ringkas"]), S["sum"]))
    if tk:
        story.append(PageBreak())
    for n, s in enumerate(r.get("sections", []), 1):
        story.append(Paragraph(escape(f"{n}. {title_of(s)}"), S["h1"]))
        sec_flow = []
        for bl in blocks(s.get("md", ""), s.get("id", "")):
            if bl["t"] == "h":
                sec_flow.append((Paragraph(inline(bl["v"]), S["h2"]), bl["neg"]))
            elif bl["t"] == "p":
                sec_flow.append((Paragraph(inline(bl["v"]), S["p"]), bl["neg"]))
            elif bl["t"] in ("ul", "ol"):
                for k, it in enumerate(bl["items"], 1):
                    mark = "•" if bl["t"] == "ul" else f"{k}."
                    sec_flow.append((Paragraph(inline(it["v"]), ParagraphStyle("li", parent=S["p"], leftIndent=12, bulletIndent=2), bulletText=mark), it["neg"]))
            else:
                val = bl["rows"]
                wide = len(val[0]) >= 8
                ch = ParagraphStyle("chw", parent=S["cellh"], fontSize=6.8, leading=8.6) if wide else S["cellh"]
                cc = ParagraphStyle("cw", parent=S["cell"], fontSize=6.8, leading=8.6) if wide else S["cell"]
                data = [[Paragraph(inline(c), ch if ri == 0 else cc) for c in row] for ri, row in enumerate(val)]
                t = Table(data, colWidths=col_widths(val, width - 18, 36 if wide else 22), repeatRows=1)
                ts = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE2EA")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3F5F8")),
                      ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
                for ci, nc in enumerate(bl["negcols"]):
                    if nc:
                        ts += [("BACKGROUND", (ci, 1), (ci, -1), red_bg), ("LINEBEFORE", (ci, 0), (ci, -1), 2, red)]
                for ri, nr in enumerate(bl["negrows"]):
                    if nr:
                        ts += [("LINEBEFORE", (0, ri), (0, ri), 2.2, red)]
                t.setStyle(TableStyle(ts))
                sec_flow.append((t, bl["neg"]))
                sec_flow.append((Spacer(1, 6), False))
        story += redline(sec_flow)
    story.append(Paragraph("Sources", S["h1"]))
    src = []
    for x in r.get("sumber", []):
        u = str(x.get("url", ""))
        title = escape(x.get("judul") or u)
        if u.startswith("https://"):
            title = f'<link href="{escape(u)}" color="#2447C7">{title}</link>'
        extra = " · ".join(v for v in (x.get("media"), x.get("tanggal")) if v)
        src.append(ListItem(Paragraph(title + (" · " + escape(extra) if extra else ""), S["cell"]), leftIndent=14))
    if src:
        story.append(ListFlowable(src, bulletType="1", bulletFontName=base, bulletFontSize=7.5, leftIndent=14))
    story.append(Paragraph(escape(NOTE), S["note"]))

    def footer(c, d):
        c.saveState()
        c.setFont(base, 7.5)
        c.setFillColor(ink2)
        c.drawString(18 * mm, 10 * mm, f"Destranomic · {r['kode']} Research Report")
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Hal. {d.page}")
        c.restoreState()

    SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                      title=f"Riset {r['kode']}", author="Destranomic").build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    want_docx = "--docx" in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not ids:
        ids = [f[:-5] for f in os.listdir(DIR) if f.endswith(".json") and f != "index.json"
               and not os.path.exists(os.path.join(DIR, f[:-5] + ".pdf"))]
    for i in ids:
        r = json.load(open(os.path.join(DIR, i + ".json"), encoding="utf-8"))
        to_pdf(r, os.path.join(DIR, i + ".pdf"))
        if want_docx:
            to_docx(r, os.path.join(DIR, i + ".docx"))
        print("ok", i, os.path.getsize(os.path.join(DIR, i + ".pdf")))


if __name__ == "__main__":
    main()
