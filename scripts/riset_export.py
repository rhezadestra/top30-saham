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
NOTE = "Bahan riset dari sumber publik, bukan rekomendasi beli atau jual. Cek angka penting di sumbernya."
# Judul bagian dalam bahasa Inggris; isi laporan tetap bahasa Indonesia.
SEC_EN = {"laporan": "Full Stock Research Report", "kinerja": "Earnings Call Breakdown", "redflag": "Red Flag Detector",
          "moat": "Competitive Moat Analysis", "valuasi": "Valuation Comparison", "katalis": "Stock Catalyst Calendar",
          "manajemen": "Management Quality Review", "debat": "Bull vs. Bear Debate", "pemula": "Beginner Stock Checklist",
          "kepemilikan": "Analisa Transaksi Kepemilikan Saham", "tesis": "Matriks Tesis", "angka": "Financial Deep Dive", "harapan": "What the Price Implies", "industri": "Industry & Cycle Map",
          "pantau": "Monitoring Plan & Questions for Management", "perubahan": "What Changed Since the Last Report"}
title_of = lambda s: SEC_EN.get(s.get("id"), s.get("judul", ""))
BULAN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()


def at_label(r):
    """Tanggal laporan; bila sudah diperbarui: tanggal update + tanggal riset awal."""
    return ("Updated " + when(r["updated"]) + " (first researched " + when(r["at"]) + ")") if r.get("updated") else when(r["at"])


def when(iso):
    d = datetime.fromisoformat(iso)
    return f"{d.day} {BULAN[d.month - 1]} {d.year}, {d:%H.%M} WIB"


# ---------- Markdown terbatas -> blok (dengan penanda sentimen negatif) ----------
NEG_RE = re.compile(r"(bear|risiko(?!\s*naik)|\brisk|bahaya|red\s*flag|ancaman|threat|downside|kelemahan|kekhawatiran|khawatir|negatif|devil|advokat setan|pesimis|tantangan|hambatan|concern|penurunan|melemah|merosot|jebakan|kontra\b|waspada|dicermati|\bminus\b|\brugi\b|\blemah\b|melambat)", re.I)
BULL_START = re.compile(r"^\s*\**\s*(analis\s+)?(bull|upside|optimis|kekuatan|keunggulan)", re.I)
STATUS_LEGEND = re.compile(r"^\s*\U0001F7E2")  # baris legenda status 🟢/🟡/🔴 bukan kalimat negatif
INTI = re.compile(r"^\s*\*\*Intinya:")  # kesimpulan pembuka bagian: ditonjolkan biru, bukan merah


def lebar(rows):
    """Tabel yang perlu halaman mendatar: >= 10 kolom, atau >= 8 kolom dengan isi panjang (mis. Matriks Tesis)."""
    n = len(rows[0])
    return n >= 10 or n >= 8 and sum(len(c) for r in rows for c in r) / len(rows) > 130


is_neg = lambda t: not STATUS_LEGEND.match(t) and not INTI.match(t) and not BULL_START.match(t) and bool(NEG_RE.search(t))
# Status Matriks Tesis: emoji tidak ada di font PDF, jadi diganti titik berwarna.
STATUS_DOT = {"\U0001F7E2": "#1E8E5A", "\U0001F7E1": "#C99A06", "\U0001F534": "#C0392B"}
ASTRAL = re.compile("[\U00010000-\U0010FFFF\uFE0F]")


def col_widths(rows, total, min_w, char_w=4.7, pad=10):
    """Lebar kolom: rata untuk tabel kecil; untuk tabel lebar (>= 6 kolom) proporsional ke panjang isi,
    dan tiap kolom minimal selebar kata terpanjangnya supaya kata tidak terpotong."""
    n = len(rows[0])
    if n < 6:
        return [total / n] * n
    clean = lambda c: re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", re.sub(r"\[\d+\]|\*\*", "", c))
    longest = [max((len(w) for r in rows for w in clean(r[ci]).split()), default=1) for ci in range(n)]
    avg = [sum(len(clean(r[ci])) for r in rows[1:]) / max(1, len(rows) - 1) for ci in range(n)]
    # kolom pendek (#, Pilar, Status, tanggal) tidak boleh memotong kata; kolom teks panjang cukup proporsional
    mins = [max(min_w, longest[ci] * char_w + pad) if avg[ci] <= 30 else min_w for ci in range(n)]
    if sum(mins) > total * .6:
        mins = [m * total * .6 / sum(mins) for m in mins]
    wt = [min(60, max(avg[ci], len(rows[0][ci]), 3)) for ci in range(n)]
    fixed = [False] * n
    out = []
    for _ in range(n):
        free = total - sum(m for m, f in zip(mins, fixed) if f)
        s = sum(w for w, f in zip(wt, fixed) if not f)
        out = [mins[i] if fixed[i] else free * wt[i] / s for i in range(n)]
        low = [i for i in range(n) if not fixed[i] and out[i] < mins[i]]
        if not low:
            return out
        for i in low:
            fixed[i] = True
    return out


neg_col = lambda h: bool(NEG_RE.search(h)) and not re.search(r"(naik|upside|bull|menghapus)", h, re.I)


def blocks(md, sec_id=""):
    """Hasil: daftar dict. t: h/p/ul/ol/table; neg = bagian bernada negatif (diberi garis merah)."""
    L = (md or "").replace("\r", "").split("\n")
    out, i, allneg, region = [], 0, sec_id == "redflag", False
    calm = sec_id == "tesis"  # Matriks Tesis: sinyal lewat status 🟢🟡🔴, paragraf tidak diberi kotak merah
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
                    items.append({"v": v, "neg": not calm and (allneg or region or is_neg(v))})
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
        out.append({"t": "p", "v": v, "neg": not calm and (allneg or region or is_neg(v))})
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
    meta = doc.add_paragraph(at_label(r) + " · Riset AI")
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
def fig_at(bls, s):
    """Letak grafik, sama dengan riAt() di claude/proto.html."""
    p = next((k for k, b in enumerate(bls) if b["t"] == "h" and b["v"] == s.get("di")), -1) if s.get("di") else -1
    for k in range(p + 1, len(bls)):
        if bls[k]["t"] == "h":
            break
        if bls[k]["t"] == "table":
            return k
    return p + 1


def infografis(r, path):
    """Segarkan grafik otomatis dari tabel laporan, simpan ke JSON, lalu buat gambarnya. Gagal di sini tidak menggagalkan PDF."""
    try:
        import riset_infografis as ri
        ri.derive(r)
        err = ri.check(r)
        if err:
            bad = {int(re.search(r"\d+", e).group()) for e in err}
            print("infografis dilewati (perbaiki lalu ulangi):\n  - " + "\n  - ".join(err))
            r["infografis"] = [x for i, x in enumerate(r["infografis"]) if i not in bad]
        ri.simpan(r, path)
        return ri.png(r)
    except Exception as e:  # noqa: BLE001
        print("infografis tidak masuk PDF:", e)
        return {}


def to_pdf(r, path, pics=None):
    pics = pics or {}
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.pagesizes import landscape
    from reportlab.platypus import (BaseDocTemplate, Frame, CondPageBreak, Image, KeepTogether, ListFlowable, ListItem, NextPageTemplate, PageBreak, PageTemplate,
                                    Paragraph, Spacer, Table, TableStyle)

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
    land_w = landscape(A4)[0] - 36 * mm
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

    def figs(sec):
        return [x for x in r.get("infografis") or [] if x.get("sec") == sec and x.get("id") in pics]

    def figure(x):
        import io
        data, w, h = pics[x["id"]]
        k = min(width / w, 610 / h)
        note = (x.get("catatan") or "") + (" Sumber: " + " ".join(f"[{n}]" for n in x["sumber"]) if x.get("sumber") else "")
        im = Image(io.BytesIO(data), w * k, h * k)
        im.hAlign = "LEFT"
        return KeepTogether([Spacer(1, 5), Paragraph(escape(x["judul"]), ParagraphStyle("figt", parent=S["h2"], textColor=accent, spaceAfter=6)), im, Spacer(1, 3), Paragraph(inline(note), ParagraphStyle("fign", parent=S["note"], spaceBefore=2, spaceAfter=9))])

    # Judul tidak boleh tertinggal sendirian di dasar halaman: minta ruang untuk isi atau grafik sesudahnya.
    def ruang(L):
        x = L[0] if L else None
        return CondPageBreak(min(640, 95 + min(width / pics[x["id"]][1] * pics[x["id"]][2], 610)) if x else 70)

    story = [Paragraph(escape(f"{r['kode']} Research Report · {r.get('nama', '')}"), S["title"])]
    sk = r.get("skor") or {}
    meta = at_label(r) + " · AI Research" + (f" · Red flag score {sk.get('redflag', '-')}/10 · Management score {sk.get('manajemen', '-')}/5" if sk else "") + (f" · Insider signal score {sk['orangdalam']}/5" if sk.get("orangdalam") is not None else "")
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
    if r.get("wawasan"):
        story.append(Paragraph("Sharp Insights", ParagraphStyle("ww", parent=S["h1"], textColor=colors.HexColor("#2447C7"))))
        for i, w in enumerate(r["wawasan"], 1):
            q = [Paragraph(f'{i}. {inline(w["judul"])}', S["h2"]), Paragraph(inline(w["isi"]), S["p"])]
            q += [Paragraph(f"<b>{a}:</b> {inline(w[b])}", S["cell"]) for a, b in (("Bukti", "bukti"), ("Salah bila", "salah")) if w.get(b)]
            story.append(KeepTogether(q + [Spacer(1, 6)]))
    if r.get("ringkas"):
        story.append(Paragraph(inline(r["ringkas"]), S["sum"]))
    story += [figure(x) for x in figs("ringkas")]
    if tk:
        story.append(PageBreak())
    for n, s in enumerate(r.get("sections", []), 1):
        judul = Paragraph(escape(f"{n}. {title_of(s)}"), S["h1"])
        sec_flow = []
        bls = blocks(s.get("md", ""), s.get("id", ""))
        # Tabel sangat lebar (>= 8 kolom, mis. Matriks Tesis) dicetak di halaman mendatar: dari subjudulnya
        # sampai sebelum subjudul berikutnya, lalu kembali ke halaman tegak.
        land_start, land_end = set(), set()
        for k, bl in enumerate(bls):
            if bl["t"] == "table" and lebar(bl["rows"]):
                st = k - 1 if k and bls[k - 1]["t"] == "h" else k
                en = next((j for j in range(k + 1, len(bls)) if bls[j]["t"] == "h"), len(bls))
                land_start.add(st)
                land_end.add(en)
        # Grafik tetap di halaman tegak: bila tabelnya di halaman mendatar, grafik diletakkan sebelum halaman itu.
        fig_k = {}
        for x in figs(s.get("id", "")):
            k = fig_at(bls, x)
            fig_k.setdefault(k - 1 if k - 1 in land_start else k, []).append(x)
        story += [ruang(fig_k.get(0) or (fig_k.get(1) if bls and bls[0]["t"] == "h" else None)), judul]
        in_land = False
        for k, bl in enumerate(bls):
            if k in land_end and in_land:
                sec_flow += [(NextPageTemplate("port"), False), (PageBreak(), False)]
                in_land = False
            sec_flow += [(figure(x), False) for x in fig_k.get(k, [])]
            if k in land_start and not in_land:
                sec_flow += [(NextPageTemplate("land"), False), (PageBreak(), False)]
                in_land = True
            if bl["t"] == "h":
                if not in_land and not bl["neg"]:
                    sec_flow.append((ruang(fig_k.get(k + 1)), False))
                sec_flow.append((Paragraph(inline(bl["v"]), S["h2"]), bl["neg"]))
            elif bl["t"] == "p":
                sec_flow.append((Paragraph(inline(bl["v"]), S["sum"] if INTI.match(bl["v"]) else S["p"]), bl["neg"] and not INTI.match(bl["v"])))
            elif bl["t"] in ("ul", "ol"):
                for k, it in enumerate(bl["items"], 1):
                    mark = "•" if bl["t"] == "ul" else f"{k}."
                    sec_flow.append((Paragraph(inline(it["v"]), ParagraphStyle("li", parent=S["p"], leftIndent=12, bulletIndent=2), bulletText=mark), it["neg"]))
            else:
                val = bl["rows"]
                wide = in_land
                ch = ParagraphStyle("chw", parent=S["cellh"], fontSize=7.4, leading=9.4) if wide else S["cellh"]
                cc = ParagraphStyle("cw", parent=S["cell"], fontSize=7.4, leading=9.4) if wide else S["cell"]
                data = [[Paragraph(inline(c), ch if ri == 0 else cc) for c in row] for ri, row in enumerate(val)]
                t = Table(data, colWidths=col_widths(val, (land_w if wide else width) - 18, 18, 5.1 if wide else 5.3), repeatRows=1)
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
        if in_land:
            sec_flow += [(NextPageTemplate("port"), False), (PageBreak(), False)]
        sec_flow += [(figure(x), False) for x in fig_k.get(len(bls), [])]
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
        c.drawRightString(c._pagesize[0] - 18 * mm, 10 * mm, f"Hal. {d.page}")
        c.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                          title=f"Riset {r['kode']}", author="Destranomic")
    def tpl(pid, size):
        fr = Frame(18 * mm, 18 * mm, size[0] - 36 * mm, size[1] - 34 * mm, id=pid)
        return PageTemplate(id=pid, frames=[fr], pagesize=size, onPage=footer)
    doc.addPageTemplates([tpl("port", A4), tpl("land", landscape(A4))])
    doc.build(story)


def add_cover(r, out):
    """Sisipkan cover (halaman 1) bila laporan punya "cover" yang sah. Gagal di sini tidak menggagalkan PDF isi."""
    if not r.get("cover"):
        return
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import riset_cover
        errs = riset_cover.check(r["cover"])
        if errs:
            print("cover dilewati (tidak sah):", "; ".join(errs)); return
        from pypdf import PdfReader, PdfWriter
        tmp = out + ".cover.pdf"
        if not riset_cover.cover_pdf(r, tmp):
            return
        w = PdfWriter()
        for f in (tmp, out):
            for pg in PdfReader(f).pages:
                w.add_page(pg)
        with open(out + ".tmp", "wb") as fh:
            w.write(fh)
        os.replace(out + ".tmp", out); os.remove(tmp)
        riset_cover.stamp_logo(out)
    except Exception as e:  # noqa: BLE001
        print("cover dilewati:", e)


def main():
    want_docx = "--docx" in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not ids:
        ids = [f[:-5] for f in os.listdir(DIR) if f.endswith(".json") and f != "index.json"
               and not os.path.exists(os.path.join(DIR, f[:-5] + ".pdf"))]
    for i in ids:
        src = os.path.join(DIR, i + ".json")
        r = json.load(open(src, encoding="utf-8"))
        out = os.path.join(DIR, i + ".pdf")
        pics = infografis(r, src)
        to_pdf(r, out, pics)
        add_cover(r, out)
        if want_docx:
            to_docx(r, os.path.join(DIR, i + ".docx"))
        print("ok", i, os.path.getsize(os.path.join(DIR, i + ".pdf")), "infografis:", len(pics))
    try:  # ringkasan kecil untuk peta, tabel, dan agenda di halaman Research
        import riset_ix
        riset_ix.main()
    except Exception as e:  # noqa: BLE001
        print("ix dilewati:", e)


if __name__ == "__main__":
    main()
