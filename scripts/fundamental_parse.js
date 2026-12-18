  // ---- Pembaca PDF laporan keuangan (tanpa AI; angka hanya dari teks PDF) ----
  const FSR_NUMRE = /^\(?-?\d{1,3}(\.\d{3})*(,\d+)?\s*\)?$/;
  function fsrNumParse(s) {
    s = String(s).replace(/\s+/g, ""); if (s === "-" || s === "–" || s === "—") return 0n;
    const neg = /^\(.*\)$/.test(s) || /^-\d/.test(s); s = s.replace(/[()]/g, "").replace(/^-/, "");
    if (!/^\d{1,3}(\.\d{3})*$/.test(s) && !/^\d+$/.test(s)) return null;
    const b = BigInt(s.replace(/\./g, "")); return neg ? -b : b;
  }
  function fsrDecScale(s, unit) {
    s = String(s).replace(/\s+/g, ""); const neg = /^\(.*\)$/.test(s) || /^-\d/.test(s); s = s.replace(/[()]/g, "").replace(/^-/, "");
    const m = /^(\d{1,3}(?:\.\d{3})*|\d+),(\d+)$/.exec(s); if (!m) return null;
    const d = m[2].length; let sc = 1n; for (let i = 0; i < d; i++) sc *= 10n; if (unit % sc !== 0n) return null;
    const b = (BigInt(m[1].replace(/\./g, "")) * sc + BigInt(m[2])) * (unit / sc); return neg ? -b : b;
  }
  const fsrJoin = (its) => { let o = "", last = null; its.sort((a, b) => a.x - b.x).forEach((i) => { if (last && i.x - (last.x + last.w) > 1.2 && !/^[,.)]/.test(i.s) && !/\($/.test(o)) o += " "; o += i.s; last = i; }); return o.replace(/\s+/g, " ").trim(); };
  function fsrLines(items) {
    const its = items.filter((i) => i.s && i.s.trim()).slice().sort((a, b) => a.y - b.y || a.x - b.x), L = [];
    its.forEach((i) => { const l = L.length && Math.abs(L[L.length - 1].y - i.y) < 1.6 ? L[L.length - 1] : null; if (l) l.its.push(i); else L.push({ y: i.y, its: [i] }); });
    L.forEach((l) => l.its.sort((a, b) => a.x - b.x)); return L;
  }
  const fsrTxt = (l) => fsrJoin(l.its.slice());
  function fsrKind(head) {
    const t = head.toUpperCase();
    if (/LAPORAN POSISI KEUANGAN|NERACA/.test(t)) return "neraca";
    if (/LAPORAN LABA RUGI|LAPORAN PENGHASILAN KOMPREHENSIF/.test(t)) return "lr";
    if (/LAPORAN PERUBAHAN EKUITAS/.test(t)) return "eq";
    if (/LAPORAN ARUS KAS/.test(t)) return "ak";
    if (/CATATAN ATAS LAPORAN KEUANGAN/.test(t)) return "calk";
    return null;
  }
  function fsrKindEn(lines) {
    for (const l of lines) {
      const t = fsrTxt(l).toUpperCase().replace(/^(PT\s.*?TBK\s+)?/, "").trim();
      if (/^(THE )?NOTES TO (THE )?(CONSOLIDATED )?(INTERIM )?(CONDENSED )?FINANCIAL STATEMENTS/.test(t)) return "calk";
      if (/^(CONSOLIDATED )?(INTERIM )?(CONDENSED )?STATEMENTS? OF CHANGES IN (STOCKHOLDERS['’]?|SHAREHOLDERS['’]?|OWNERS['’]?)? ?EQUITY/.test(t)) return "eq";
      if (/^(CONSOLIDATED )?(INTERIM )?(CONDENSED )?STATEMENTS? OF CASH FLOWS?/.test(t)) return "ak";
      if (/^(CONSOLIDATED )?(INTERIM )?(CONDENSED )?(STATEMENTS? OF FINANCIAL (POSITION|CONDITION)|BALANCE SHEETS?)/.test(t)) return "neraca";
      if (/^(CONSOLIDATED )?(INTERIM )?(CONDENSED )?STATEMENTS? OF (PROFIT OR LOSS|PROFIT AND LOSS|INCOME|COMPREHENSIVE INCOME|OPERATIONS|EARNINGS)/.test(t)) return "lr";
    }
    return null;
  }
  // Format angka Inggris (1,234.56) → format Indonesia (1.234,56), supaya seluruh pembaca di bawahnya tetap sama
  function fsrLocale(pages) {
    let en = 0, id = 0;
    pages.forEach((p) => p.items.forEach((i) => { const z = i.s.trim(); if (/^\(?-?\d{1,3}(,\d{3})+(\.\d+)?\)?$/.test(z) || /^\(?-?\d+\.\d{1,2}\)?$/.test(z) && !/^\(?-?\d{1,3}\.\d{3}\)?$/.test(z)) en++; else if (/^\(?-?\d{1,3}(\.\d{3})+(,\d+)?\)?$/.test(z) || /^\(?-?\d+,\d{1,2}\)?$/.test(z) && !/^\(?-?\d{1,3},\d{3}\)?$/.test(z)) id++; }));
    if (en <= id) return "id";
    pages.forEach((p) => p.items.forEach((i) => { const z = i.s.trim(); if (/^\(?-?\d{1,3}(,\d{3})*(\.\d+)?\)?$|^\(?-?\d+\.\d+\)?$/.test(z)) { i.s = i.s.replace(/[.,]/g, (c) => (c === "," ? "." : ",")); i.sw = 1; } }));
    return "en";
  }
  const FSR_CONT_END = /(\-|,|\b(dan|dari|yang|untuk|ke|kepada|dengan|atau|di|pada|atas|dalam|sebagai|tanggal|per|nilai|sebesar))$|\d$|\($/i;
  function fsrIsCont(prev, cur, prevX, curX) {
    if (!prev) return false;
    if (/^[a-z(]/.test(cur)) return true;
    if (FSR_CONT_END.test(prev)) return true;
    const up = (s) => s === s.toUpperCase() && /[A-Z]/.test(s);
    if (up(prev) && up(cur) && curX >= prevX - 1 && !/^(ASSETS?|LIABILITIES|EQUITY|ASET|LIABILITAS|EKUITAS)( AND (EQUITY|EKUITAS)| DAN EKUITAS)?$/i.test(prev)) return true;
    if (/^(total|jumlah|kas neto|sub-?total)\b/i.test(prev) && curX > prevX) return true;
    if (!/\s/.test(prev) && curX > prevX && !/^(ASSETS?|LIABILITIES|EQUITY|ASET|LIABILITAS|EKUITAS|REVENUES?|INCOME|EXPENSES?)$/i.test(prev)) return true;
    return false;
  }
  const fsrNJ = (a, b) => (!a ? b : !b ? a : /,$/.test(a) ? a + b : a + "," + b);
  // Satu halaman laporan → baris {label, notes, v:[cur,cmp], page, y}
  // Kepala kolom yang tergabung dalam satu item teks ("Notes 30 September 2026 31 December 2025") dipecah per kolom
  function fsrSplitHdr(its) {
    const DRE = "\\d{1,2}\\s+[A-Za-z]+\\s+(?:19|20)\\d\\d|[A-Za-z]+\\s+\\d{1,2},\\s*(?:19|20)\\d\\d|(?:19|20)\\d\\d", out = [];
    its.forEach((i) => {
      const z = i.s, nm = /^(Catatan|Notes?)\s+(?=\S)/i.exec(z), re = new RegExp("(" + DRE + ")", "g"), dm = z.match(re) || [];
      if (!dm.length || (dm.length < 2 && !nm) || z.length > 120 || z.replace(re, "").replace(/^(Catatan|Notes?)/i, "").replace(/(\/|\s)/g, "")) { out.push(i); return; }
      const parts = []; let pos = 0; if (nm) { parts.push([0, nm[1].length]); pos = nm[0].length; }
      let m; re.lastIndex = pos; while ((m = re.exec(z))) parts.push([m.index, m.index + m[0].length]);
      const len = z.length; parts.forEach(([a, b]) => out.push({ ...i, s: z.slice(a, b), x: i.x + (i.w * a) / len, w: (i.w * (b - a)) / len }));
    });
    return out;
  }
  function fsrStmtPage(pg, ctx) {
    const L = fsrLines(pg.items); L.forEach((l, k) => { if (k < 40) l.its = fsrSplitHdr(l.its); });
    const YR = /(19|20)\d\d/;
    let hi = L.findIndex((l) => l.its.some((i) => /^Catatan/i.test(i.s))), idHdr = hi >= 0 && L[hi].its.some((i) => YR.test(i.s)), cat = null, noNote = false, dl = null;
    if (!idHdr) {
      // laporan berbahasa Inggris / tanpa kolom "Catatan": kolom "Notes" bila ada, kalau tidak, baris dengan ≥2 tanggal
      hi = L.findIndex((l, k) => k < 40 && l.its.some((i) => /^Notes?$/i.test(i.s.trim())));
      if (hi >= 0) { dl = [hi, hi + 1, hi + 2].find((k) => L[k] && L[k].its.some((i) => YR.test(i.s) && i.x > pg.w * 0.3)); if (dl == null) hi = -1; else if (dl > hi && L[dl].its.some((i) => FSR_NUMRE.test(i.s.trim()))) hi = -1; }
      if (hi < 0) { hi = L.findIndex((l, k) => k < 40 && l.its.filter((i) => YR.test(i.s) && i.x > pg.w * 0.3 && (/\d{1,2}\s+[A-Za-z]+\s+(19|20)\d\d|[A-Za-z]+\s+\d{1,2},\s*(19|20)\d\d|^(19|20)\d\d\s*\/?$/.test(i.s.trim()))).length >= 2); noNote = hi >= 0; }
      if (hi < 0) return { rows: [], cols: null };
    }
    if (dl == null) dl = hi;
    const hl = L[hi], dlL = L[dl]; cat = noNote ? null : hl.its.find((i) => /^(Catatan|Notes?)/i.test(i.s.trim()));
    const dh = dlL.its.filter((i) => YR.test(i.s) && i.x > (cat ? cat.x : pg.w * 0.3));
    if (dh.length < 1) return { rows: [], cols: null };
    // tanggal yang terpotong dua baris ("30 September" / "2026"): sambung bagian atasnya ke tahun
    // bagian atas tanggal ("30 September" / "31 Desember/") di 1–2 baris di atas baris tahun
    dh.forEach((y) => { if (!/^(19|20)\d\d\s*\/?$/.test(y.s.trim())) return; const c = y.x + y.w / 2, up = []; for (let k = Math.max(0, dl - 2); k < dl; k++) { if (dl - k > 1 && k < hi) continue; L[k].its.forEach((i) => { const z = i.s.trim(), ic = i.x + i.w / 2; if (Math.abs(ic - c) < 45 && /^\d{1,2}\s+[A-Za-z]+\/?$|^[A-Za-z]+\/?$/.test(z) && !/^(Catatan|Notes?)/i.test(z)) up.push(z.replace(/\/$/, "")); }); } if (up.length) y.s = up[up.length - 1] + " " + y.s.trim(); });
    if (false) dh.forEach((y) => { const c = y.x + y.w / 2, up = []; for (let k = hi; k < dl; k++) L[k].its.forEach((i) => { if (i !== cat && Math.abs(i.x + i.w / 2 - c) < 50 && !/^(Catatan|Notes?)/i.test(i.s.trim())) up.push(i.s.trim()); }); if (up.length) y.s = up.join(" ") + " " + y.s.trim(); });
    const hdr2 = L[dl + 1] && /(19|20)\d\d/.test(fsrTxt(L[dl + 1])) && !L[dl + 1].its.some((i) => FSR_NUMRE.test(i.s.trim())) && fsrTxt(L[dl + 1]).length < 90;
    const noteX = cat ? cat.x - 16 : dh[0].x - 60, valX = cat ? Math.max(cat.x + cat.w + 12, dh[0].x - 30) : dh[0].x - 30, mid = dh.length > 1 ? (dh[0].x + dh[0].w + dh[1].x) / 2 : 1e9, enX = (dh[dh.length - 1].x + dh[dh.length - 1].w) + 16;
    const cols = dh.map((i) => i.s.replace(/\s*\/\s*$/, "").trim());
    const out = []; let frag = null, frags = [];
    const flushFrag = () => { if (frag) { frags.push(frag); frag = null; } };
    for (let k = dl + (hdr2 ? 2 : 1); k < L.length; k++) {
      const l = L[k], lab = [], nts = [], v1 = [], v2 = [], en = [];
      let lastV = null; l.its.forEach((i) => { const c = i.x + i.w / 2, z = i.s.trim(); if (z === ")" && lastV && i.x < enX + 10) { lastV.push(i); return; } if (i.x < noteX) lab.push(i); else if (i.x >= enX || (c >= valX && /[A-Za-z]{3,}/.test(z))) en.push(i); else if (c >= valX && !(/^[0-9a-z,]+$/.test(z) && !/^\d{1,3}$/.test(z) && !i.sw && i.x < dh[0].x)) { lastV = c < mid ? v1 : v2; lastV.push(i); } else nts.push(i); });
      const t = fsrJoin(lab), nt = fsrJoin(nts).replace(/\s+/g, ""), lx = lab.length ? lab[0].x : null;
      if (/^Lihat Catatan|^Catatan atas laporan keuangan|merupakan bagian|^See accompanying|^Catatan \d+ atas laporan|accompanying notes|integral part of these/i.test(t)) break;
      if (!t && !nt && !v1.length && !v2.length) continue;
      const s1 = fsrJoin(v1).replace(/\s+/g, "").replace(/^[-–—]{2,3}$/, "-"), s2 = fsrJoin(v2).replace(/\s+/g, "").replace(/^[-–—]{2,3}$/, "-"), hasV = !!(s1 || s2);
      if (!hasV) {
        if (t && frag && !frag.t && frag.n) { frag = { t, x: lx, n: fsrNJ(frag.n, nt), y: l.y }; }
        else if (t && frag && fsrIsCont(frag.t, t, frag.x, lx)) { frag.t += " " + t; frag.n = fsrNJ(frag.n, nt); }
        else if (t) { let carry = ""; if (frag && /,$/.test(frag.n || "")) { const m = /^(.*?)([^,]*(?:,[^,]*)*,)$/.exec(frag.n); carry = frag.n; frag.n = ""; } flushFrag(); frag = { t, x: lx, n: fsrNJ(carry, nt), y: l.y }; }
        else if (nt && frag) frag.n = fsrNJ(frag.n, nt);
        else if (nt) { flushFrag(); frag = { t: "", x: 0, n: nt, y: l.y }; }
        continue;
      }
      let label = t || fsrJoin(en), notes = nt, x = lx, y0 = l.y, parent = null;
      if (frag && !frag.t && frag.n) { notes = fsrNJ(frag.n, nt); frag = null; }
      else if (frag && (!t || fsrIsCont(frag.t, t, frag.x, lx))) { label = (frag.t + " " + t).trim(); notes = fsrNJ(frag.n, nt); x = frag.x; y0 = frag.y; frag = null; }
      flushFrag();
      // induk: fragmen terakhir tanpa angka dengan indentasi lebih kecil
      let pn = ""; for (let j = frags.length - 1; j >= 0; j--) { if (frags[j].x < x - 1 && frags[j].t) { parent = frags[j].t; pn = (frags[j].n || "").replace(/,+$/, ""); break; } if (frags[j].x <= x + 1) break; }
      const n1 = s1 ? fsrNumParse(s1) : null, n2 = s2 ? fsrNumParse(s2) : null;
      const dec = /^\(?\d+,\d+\)?$/.test(s1 || s2 || "");
      const nn = notes.replace(/,+$/, "").replace(/^-+/, "");
      out.push({ label: label.replace(/\s+/g, " "), parent, notes: [...new Set(fsrNJ(nn, pn).split(",").filter(Boolean))].join(","), inh: pn ? pn.split(",").filter((z) => z && !nn.split(",").includes(z)).join(",") : "", v: [n1, n2], raw: [s1, s2], dec, page: pg.n, y: y0, x, en: fsrJoin(en), bad: !dec && ((s1 && n1 === null) || (s2 && n2 === null)) });
    }
    return { rows: out, cols };
  }
  function fsrMeta(pages) {
    const txt = pages.slice(0, 15).map((p) => fsrLines(p.items).map(fsrTxt).join("\n")).join("\n");
    const nm = (txt.match(/PT\s+[A-Z0-9 .&\-]+?\s+Tbk/) || txt.match(/PT\s+[A-Za-z0-9 .&\-]{3,60}?\s+Tbk/) || txt.match(/(?:^|\n)([A-Z][A-Za-z0-9 .&\-]{2,60}?\s+(?:Tbk|Ltd\.?|Limited|Inc\.?|Corporation|Corp\.?|PLC|Plc))\b/) || [])[0] || "";
    const dl = txt.match(/\((?:Disajikan|Dinyatakan|Expressed|Stated|Presented|Amounts?|In)\b[^)]*\)/gi) || [], dm = dl.filter((x) => /^\((Disajikan|Dinyatakan|Expressed|Stated|Presented)/i.test(x)), decl = (dm.length ? dm : dl).join(" ");
    const unit = /(dalam|in)\s+(dolar|rupiah|US\s+dollars?|dollars?)\b/i.test(decl) && !/(jutaan|ribuan|miliar|millions?|thousands?|billions?)/i.test(decl) ? 1n : /dalam\s+jutaan\s+rupiah/i.test(txt) ? 1000000n : /dalam\s+ribuan\s+rupiah/i.test(txt) ? 1000n : /(dalam\s+miliar|in\s+billions?|billions?\s+of)/i.test(decl) ? 1000000000n : /(dalam\s+jutaan|in\s+millions?|millions?\s+of)/i.test(decl) ? 1000000n : /(dalam\s+ribuan|in\s+thousands?|thousands?\s+of)/i.test(decl) ? 1000n : 1n;
    const cur = /dolar\s+amerika|dolar\s+AS\b|US\$|USD|U\.?S\.?\s+dollars?|united\s+states\s+dollars?/i.test((txt.match(/\(Disajikan dalam[^)]*\)/i) || [decl])[0]) ? "USD" : /Rupiah|\bIDR\b|\bRp\b/i.test(decl || txt) ? "IDR" : "?";
    const audit = /tidak\s+diaudit|unaudited/i.test(txt) ? "Tidak diaudit" : /laporan\s+auditor\s+independen|independent\s+auditor/i.test(txt) ? "Diaudit" : "Tidak disebutkan";
    return { name: nm.replace(/\s+/g, " ").trim(), unit, cur, audit };
  }
  const FSR_MON = { januari: 1, februari: 2, maret: 3, april: 4, mei: 5, juni: 6, juli: 7, agustus: 8, september: 9, oktober: 10, november: 11, desember: 12, january: 1, february: 2, march: 3, may: 5, june: 6, july: 7, august: 8, october: 10, december: 12, sept: 9 };
  function fsrDate(s) {
    s = s || ""; let m = /(\d{1,2})\s+([A-Za-z]+)\s+((?:19|20)\d\d)/.exec(s), d, mo, y;
    if (m) { d = m[1]; mo = m[2]; y = m[3]; } else { m = /([A-Za-z]+)\s+(\d{1,2}),?\s+((?:19|20)\d\d)/.exec(s); if (!m) return null; mo = m[1]; d = m[2]; y = m[3]; }
    if (!FSR_MON[mo.toLowerCase()]) return null; return y + "-" + String(FSR_MON[mo.toLowerCase()]).padStart(2, "0") + "-" + d.padStart(2, "0");
  }
  function fsrNoteIndex(pages) {
    const idx = {}; let cur = null, ord = 0;
    pages.forEach((p) => { if (p.kind !== "calk") return; fsrLines(p.items).forEach((l) => {
      const f = l.its[0]; if (!f || f.x > 110) return; const t = fsrJoin(l.its.filter((i) => i.x < p.w * 0.5)).replace(/\s+/g, " ");
      let m = /^(\d{1,2})\.\s*([A-Z][^a-z]{3,})$/.exec(t);
      if (m && !/LANJUTAN|CONTINUED/i.test(m[2])) { cur = m[1]; if (!idx[cur]) idx[cur] = { n: cur, title: m[2].replace(/\s*\(.*$/, "").trim(), page: p.n, y: l.y, o: ord++, lv: 1 }; return; }
      if (m) { cur = m[1]; return; }
      m = /^([a-z])\.\s*([A-Z][^.]{3,80})$/.exec(t);
      const SW = /^(dan|dengan|di|ke|atas|untuk|yang|dari|terhadap|pada|selaku|atau|dalam|sebagai|oleh)$/;
      if (m) { const ws = m[2].replace(/\(.*?\)/g, " ").split(/\s+/).filter((w) => w && !SW.test(w)), cap = ws.filter((w) => /^[A-Z0-9“"(]/.test(w)).length; if (ws.length > 9 || cap / Math.max(1, ws.length) < 0.6) m = null; }
      if (m && /^[iv]$/.test(m[1]) && !idx[cur + String.fromCharCode(m[1].charCodeAt(0) - 1)]) m = null;
      if (m && cur && f.x < 110) { const k = cur + m[1]; if (!idx[k] && !/lanjutan|continued/i.test(m[2])) idx[k] = { n: k, title: m[2].trim(), page: p.n, y: l.y, o: ord++, lv: 2, parent: cur }; }
    }); });
    if (Object.keys(idx).length < 5) {
      // judul catatan huruf biasa ("1. General information"): hanya yang berurutan 1,2,3…
      let nx = 1;
      pages.forEach((p) => { if (p.kind !== "calk") return; fsrLines(p.items).forEach((l) => {
        const f = l.its[0]; if (!f || f.x > 110 || l.y < 60) return; const t = fsrJoin(l.its.filter((i) => i.x < p.w * 0.6)).replace(/\s+/g, " ");
        const m = /^(\d{1,2})\.\s+([A-Z][A-Za-z0-9,'’&\-\/ ]{3,70})$/.exec(t);
        if (m && +m[1] === nx && !idx[m[1]]) { idx[m[1]] = { n: m[1], title: m[2].replace(/\s*\(.*$/, "").trim(), page: p.n, y: l.y, o: nx, lv: 1 }; nx++; }
      }); });
    }
    return idx;
  }
  // Isi satu catatan: baris angka + cuplikan teks (dari judul hingga catatan berikutnya, maks 6 halaman)
  // Tabel multi-kolom (mis. informasi segmen): sel angka berjejer dengan jarak kolom, tanpa teks di antaranya
  const FSR_FMT = /^\(?-?\d{1,3}(\.\d{3})+(,\d+)?\s*\)?$|^\(?-?\d+,\d+\s*\)?$/;
  function fsrMatCells(l, p) {
    const lim = p.w * 0.86, its = l.its.filter((i) => i.x > 150 && i.x + i.w / 2 < lim), isc = (i) => { const z = i.s.trim(); return FSR_NUMRE.test(z) || /^[-–—]{1,3}$/.test(z) || z === ")"; };
    const a = its.findIndex(isc); if (a < 0) return null; let b = its.length - 1; while (b > a && !isc(its[b])) b--;
    const mid = its.slice(a, b + 1); if (mid.some((i) => !isc(i))) return null;
    const cells = []; mid.forEach((i) => { let z = i.s.trim(); if (z === ")") { if (cells.length) cells[cells.length - 1].s += ")"; return; } if (/^[-–—]{2,3}$/.test(z)) z = "-"; cells.push({ s: z, r: i.x + i.w, x: i.x }); });
    if (cells.length < 3 || !cells.some((c) => FSR_FMT.test(c.s))) return null;
    return { cells, x0: mid[0].x, x1: mid[mid.length - 1].x + mid[mid.length - 1].w };
  }
  function fsrNoteRows(pages, idx, n) {
    const h = idx[n]; if (!h) return null;
    const all = Object.values(idx).sort((a, b) => a.o - b.o), nx = all.find((x) => x.o > h.o && (h.lv === 1 ? x.lv === 1 : true));
    const rows = [], tx = [], txk = [], tbs = []; let cl = null;
    for (let pn = h.page; pn <= Math.min(h.page + 5, nx ? nx.page : h.page + 5); pn++) {
      const p = pages[pn - 1]; if (!p || p.kind !== "calk") break;
      const LS = fsrLines(p.items); let cc = null, T = null;
      LS.forEach((l, li) => {
        if (pn === h.page && l.y <= h.y) return; if (nx && pn === nx.page && l.y >= nx.y) return; if (l.y < 125 || l.y > p.h - 60) return;
        let mc = fsrMatCells(l, p);
        if (mc && T && l.y - T.last <= 40 && mc.cells.every((c) => T.anc.some((a) => Math.abs(a - c.r) <= 30))) { /* baris lanjutan tabel yang sama */ } else if (mc) {
          // tabel baru: wajib punya judul kolom di atasnya, jumlah judul = jumlah kolom angka; kalau tidak, biarkan dibaca seperti biasa
          T = null; const hdr = [], lab = []; for (let k = li - 1, gy = l.y, sk = 0; k >= 0 && hdr.length < 6; k--) { const q = LS[k]; if (gy - q.y > 24 || q.y < 125 || q.its.some((i) => FSR_FMT.test(i.s.trim()))) break; if (q.its.some((i) => i.x <= 150)) { if (++sk > 2 || hdr.length) break; lab.unshift(k); gy = q.y; continue; } hdr.unshift(k); gy = q.y; }
          const capK = hdr.find((k) => /(19|20)\d\d/.test(fsrTxt(LS[k]))), hl = hdr.filter((k) => k !== capK).map((k) => LS[k]), anc = mc.cells.map((c) => c.r);
          const cols = anc.map((a, k) => { const its = []; hl.forEach((q) => q.its.forEach((i) => { const c = i.x + i.w / 2; if (Math.abs(c - (a - 30)) < 36 && anc.every((b, m) => m === k || Math.abs(c - (a - 30)) <= Math.abs(c - (b - 30)))) its.push({ y: q.y, x: i.x, s: i.s.trim() }); })); const raw = its.sort((x, y) => x.y - y.y || x.x - y.x).map((i) => i.s).join(" ").replace(/\s+/g, " ").trim(); return raw.includes("/") && raw.split("/")[0].trim() ? raw.split("/")[0].trim() : raw; });
          if (!hl.length || cols.some((c) => !c)) mc = null;
          else {
            const capT = capK != null ? fsrTxt(LS[capK]) : "";
            T = { cap: capT ? capT.split(/\s*\/\s+/)[0].replace(/\s*\/$/, "").replace(/\s+/g, " ").trim() + (/lanjutan/i.test(capT) ? " (lanjutan)" : "") : "", anc, cols, rows: [], last: l.y, page: pn, y: l.y }; tbs.push(T);
            hdr.forEach((k) => { const z = txk.indexOf(pn + ":" + k); if (z >= 0) { tx.splice(z, 1); txk.splice(z, 1); } });
            if (hdr.length) lab.forEach((k) => { const q = LS[k], lt = fsrJoin(q.its.filter((i) => i.x < p.w * 0.5)); if (lt) T.rows.push({ label: lt, v: [], head: true, page: pn, y: q.y }); const z = txk.indexOf(pn + ":" + k); if (z >= 0) { tx.splice(z, 1); txk.splice(z, 1); } });
          }
        }
        if (mc && T) {
          const vals = T.anc.map(() => null), raws = T.anc.map(() => null); mc.cells.forEach((c) => { const j = T.anc.reduce((m, a, k) => (Math.abs(a - c.r) < Math.abs(T.anc[m] - c.r) ? k : m), 0); if (Math.abs(T.anc[j] - c.r) <= 30) { vals[j] = c.s === "-" ? 0n : fsrNumParse(c.s); raws[j] = c.s; } });
          let lb = fsrJoin(l.its.filter((i) => i.x + i.w / 2 < mc.x0 - 4 && i.x < p.w * 0.5)); const pv = T.rows[T.rows.length - 1];
          if (pv && pv.head && l.y - pv.y < 14 && /^[a-z]/.test(lb)) { lb = pv.label + " " + lb; T.rows.pop(); }
          T.rows.push({ label: lb, v: vals, raw: raws, page: pn, y: l.y }); T.last = l.y; return;
        }
        if (T) {
          if (l.y - T.last < 30 && !l.its.some((i) => FSR_NUMRE.test(i.s.trim()) && i.x > 150) && (l.its.some((i) => i.x <= 150) || !l.its.some((i) => i.x < p.w * 0.72))) {
            const tt = fsrJoin(l.its.filter((i) => i.x < p.w * 0.5)); T.last = l.y; if (!tt) return;
            const pv = T.rows[T.rows.length - 1]; if (pv && pv.head && l.y - pv.y < 14) pv.label += " " + tt; else T.rows.push({ label: tt, v: [], head: true, page: pn, y: l.y }); T.rows[T.rows.length - 1].y = l.y; return;
          }
          T = null;
        }
        const hd = l.its.filter((i) => i.x > 150 && /(19|20)\d\d\s*\/?\s*$/.test(i.s.trim()) && /\d{1,2}\s+[A-Za-z]+\s+(19|20)\d\d|^(19|20)\d\d/.test(i.s.trim()));
        if (hd.length >= 1 && hd.length <= 4 && !l.its.some((i) => FSR_NUMRE.test(i.s.trim()) && /\./.test(i.s))) { if (!cl) cl = hd.slice().sort((a, b) => a.x - b.x).slice(0, 2).map((i) => i.s.trim().replace(/\s*\/\s*$/, "").replace(/\s+/g, " ")); const xs = hd.map((i) => i.x + i.w / 2).sort((a, b) => a - b); if (!cc || hd.length >= 2 || Math.abs(xs[0] - cc[0]) > 5) cc = xs.slice(0, 2); return; }
        let nm, lb, vals = [];
        if (cc) {
          const lo = cc[0] - 75, hi = cc[cc.length - 1] + 45; let last = null;
          nm = l.its.filter((i) => { const z = i.s.trim(), c = i.x + i.w / 2; return c > lo && c < hi && (FSR_NUMRE.test(z) || z === "-" || z === ")"); });
          nm.forEach((i) => { const z = i.s.trim(), c = i.x + i.w / 2, k = cc.length > 1 && Math.abs(c - cc[1]) < Math.abs(c - cc[0]) ? 1 : 0; if (z === ")") { if (last) last.s += ")"; return; } vals[k] = vals[k] ? { s: vals[k].s + z } : { s: z }; last = vals[k]; });
          lb = l.its.filter((i) => i.x + i.w / 2 < lo && i.x < p.w * 0.5);
          vals = [vals[0] || null, vals[1] || null];
          if (!vals[0] && !vals[1]) vals = [];
        } else {
          const half = p.w * 0.6, idt = l.its.filter((i) => i.x < half); nm = idt.filter((i) => FSR_NUMRE.test(i.s.trim()) && i.x > 150); lb = idt.filter((i) => !nm.includes(i) && i.s.trim() !== ")" && i.x < 210);
          let c = null; nm.concat(idt.filter((i) => i.s.trim() === ")" && i.x > 150)).sort((a, b) => a.x - b.x).forEach((i) => { if (i.s.trim() === ")") { if (c) c.s += ")"; } else { c = { s: i.s.trim() }; vals.push(c); } });
        }
        let t = fsrJoin(lb);
        if (!vals.length && cc) {
          // judul kelompok di dalam tabel catatan (mis. "Penjualan Batubara - Pihak Ketiga", "Emas - Pihak Ketiga")
          const li0 = l.its.filter((i) => i.x < p.w * 0.5), hh = fsrJoin(li0), hx = li0.length ? li0[0].x : 0;
          if (hh && hh.length <= 70 && !/[.;]$/.test(hh) && !/^\d{1,2}\s+[A-Za-z]+\/?$|^[A-Za-z]+\s+\d{1,2},?\s*((19|20)\d\d)?$|^(19|20)\d\d|^\(?(Disajikan|Dinyatakan|Expressed)|lanjutan|continued/i.test(hh) && hx < p.w * 0.4 && !/^\d{1,2}\.\s/.test(hh)) {
            const pv = rows[rows.length - 1];
            if (pv && pv.head && l.y - pv.y < 16 && (/[-\/–]$/.test(pv.label) || /^[a-z(]/.test(hh) || hx > pv.x + 2)) { pv.label = (pv.label + " " + hh).replace(/\s+/g, " "); pv.y = l.y; }
            else rows.push({ label: hh, v: [], head: true, page: pn, y: l.y, x: hx, li, txn: tx.length });
            if (!(pv && pv.head && pv.y === l.y)) { /* teks tetap disimpan untuk narasi bila ternyata bukan judul tabel */ }
            tx.push(hh); txk.push(pn + ":" + li); return;
          }
        }
        if (!vals.length) { const tt = fsrJoin(l.its.filter((i) => i.x < p.w * 0.5)); if (tt && !/^(\d{1,2}\s+\w+\s+)?(19|20)\d\d/.test(tt) && !/^\(Disajikan/.test(tt) && !/^[A-Z][a-z]+ \d{1,2}, (19|20)\d\d/.test(tt) && tx.join(" ").length < 900 && !(/^\d{1,2}\.\s+[A-Z]/.test(tt) && /lanjutan/i.test(tt))) { tx.push(tt); txk.push(pn + ":" + li); } return; }
        { const pv = rows[rows.length - 1]; if (pv && pv.head && l.y - pv.y < 14 && (/^[a-z(]/.test(t) || !t || /[-\/–]$/.test(pv.label))) { rows.pop(); t = (pv.label + " " + t).trim(); const z = tx.lastIndexOf(pv.label); if (z >= 0) { tx.splice(z, 1); txk.splice(z, 1); } } }
        rows.push({ label: t, v: vals.slice(0, 2).map((x) => (x ? fsrNumParse(x.s) : null)), raw: vals.slice(0, 2).map((x) => (x ? x.s : null)), page: pn, y: l.y });
      });
    }
    // judul kelompok hanya dipertahankan bila langsung diikuti baris angka (atau sub-judul) di halaman yang sama, ≤ 40 pt di bawahnya
    for (let k = rows.length - 1; k >= 0; k--) { const r = rows[k]; if (!r.head) continue; const nx = rows[k + 1]; if (!nx || nx.page !== r.page || nx.y - r.y > 40 || /^(total|jumlah|sub[- ]?(total|jumlah))$/i.test(nx.label)) rows.splice(k, 1); }
    const keepH = new Set(rows.filter((r) => r.head).map((r) => r.label)); for (let k = tx.length - 1; k >= 0; k--) if (keepH.has(tx[k])) { tx.splice(k, 1); txk.splice(k, 1); }
    while (rows.length && rows[rows.length - 1].head) rows.pop();
    for (let k = rows.length - 1; k >= 0; k--) if (rows[k].head && (k === rows.length - 1 || (rows[k + 1].head && rows[k + 1].x <= rows[k].x + 2))) rows.splice(k, 1);
    const tot = rows.filter((r) => !r.head && /^(total|jumlah|neto|sub-?total)$/i.test(r.label)).pop() || null;
    return { ...h, rows, total: tot, cl, tb: tbs.filter((T) => T.rows.some((r) => !r.head)).map((T) => ({ cap: T.cap, cols: T.cols, page: T.page, rows: T.rows })), text: tx.join(" ").replace(/\s+/g, " ").slice(0, 900) };
  }
  // Gabungkan potongan glyph yang terpisah tanpa jarak (mis. "202"+"6", "2v,2"+"5", "Tb"+"k").
  function fsrGlue(pages) {
    pages.forEach((p) => {
      const its = p.items.slice().sort((a, b) => a.y - b.y || a.x - b.x), out = [];
      its.forEach((i) => { const q = out[out.length - 1];
        if (q && Math.abs(q.y - i.y) < 0.8 && i.x - (q.x + q.w) < (i.s[0] === ")" ? 1.6 : 0.8) && i.x - (q.x + q.w) > -1.5 && (/[A-Za-z0-9,.]$/.test(q.s) && /^[A-Za-z0-9]/.test(i.s) || /\d$/.test(q.s) && /^([.,](\d|$)|\))/.test(i.s))) { q.s += i.s; q.w = i.x + i.w - q.x; }
        else out.push({ ...i }); });
      // "(" yang berdiri sendiri di kiri angka (rata kanan) + ")" di kanan: gabungkan jadi angka negatif
      out.forEach((o, k) => { if (o.s.trim() !== "(") return;
        const n = out.find((j, m) => m > k && Math.abs(j.y - o.y) < 0.8 && j.x > o.x && j.x - (o.x + o.w) < 70 && /^-?[\d.,]+\)$/.test(j.s.trim()));
        if (n && !out.some((j) => j !== o && j !== n && Math.abs(j.y - o.y) < 0.8 && j.x > o.x && j.x < n.x)) { n.s = "(" + n.s.trim(); o.s = ""; } });
      p.items = out.filter((o) => o.s !== "");
    });
  }
  // Salinan sumber CALK: semua teks tiap halaman CALK dengan posisi aslinya (tanpa kop dan nomor halaman yang berulang)
  function fsrSrcPack(pages) {
    const out = {}, r1 = (x) => Math.round(x * 10) / 10;
    pages.forEach((p) => {
      if (p.kind !== "calk") return;
      let hc = 125; p.items.forEach((i) => { if (i.y < 240 && /^\((Disajikan|Dinyatakan|Expressed|Stated|Presented)/i.test(i.s.trim())) hc = Math.max(hc, i.y + 4); });
      const its = p.items.filter((i) => i.y > hc && i.y < p.h - 58).map((i) => [i.s, r1(i.x), r1(i.y), r1(i.w), r1(i.f || 0)]);
      if (its.length) out[p.n] = { w: r1(p.w), h: r1(p.h), i: its };
    });
    return out;
  }
  function fsrParse(pages, file) {
    fsrGlue(pages);
    const loc = fsrLocale(pages);
    pages.forEach((p) => { const LL = fsrLines(p.items), head = LL.filter((l) => l.y < 130).map(fsrTxt).join(" "); p.kind = fsrKind(head) || fsrKindEn(LL.filter((l) => l.y < 170)); p.empty = !p.items.some((i) => i.s.trim()); });
    const meta = fsrMeta(pages), st = {}; meta.loc = loc;
    ["neraca", "lr", "ak"].forEach((k) => {
      const ci = pages.findIndex((q) => q.kind === "calk"), ps = pages.filter((p) => p.kind === k && (ci < 0 || ci > pages.indexOf(p) - 1)); let cols = null, rows = [];
      ps.forEach((p) => { try { const r = fsrStmtPage(p); if (r.cols && !cols) cols = r.cols; rows = rows.concat(r.rows); } catch (e) { (meta.errs = meta.errs || []).push("hal. " + p.n + ": " + (e && e.message)); } });
      if (meta.unit !== 1n) rows.forEach((r) => {
        r.v = r.v.map((x) => (x == null ? x : x * meta.unit));
        // angka berdesimal pada laporan dalam jutaan/ribuan (mis. 1.234,5): skala eksak, kecuali baris per saham
        if (!/per saham|per share|earnings per|\bEPS\b/i.test(r.label)) { let ch = false; (r.raw || []).forEach((s, i) => { if (r.v[i] == null && s) { const x = fsrDecScale(s, meta.unit); if (x != null) { r.v[i] = x; ch = true; } } }); if (ch) { r.dec = false; r.bad = (r.raw[0] && r.v[0] == null) || (r.raw[1] && r.v[1] == null); } }
      });
      st[k] = { cols: cols || [], rows, pages: ps.map((p) => p.n) };
    });
    const idx = fsrNoteIndex(pages), refs = new Set();
    ["neraca", "lr", "ak"].forEach((k) => st[k].rows.forEach((r) => (r.notes || "").split(",").forEach((t) => { if (/^\d+$/.test(t)) refs.add(t); })));
    const notes = {}; Object.keys(idx).forEach((n) => { try { const r = fsrNoteRows(pages, idx, n); if (r) notes[n] = r; } catch (e) { (meta.errs = meta.errs || []).push("catatan " + n + ": " + (e && e.message)); } });
    if (meta.unit !== 1n) Object.values(notes).forEach((n) => { const f = (r) => { if (/per saham|per share/i.test(r.label)) return; r.v = r.v.map((x, i) => (x != null ? x * meta.unit : r.raw && r.raw[i] ? fsrDecScale(r.raw[i], meta.unit) : x)); }; n.rows.forEach(f); (n.tb || []).forEach((T) => T.rows.forEach(f)); });
    const per = fsrDate(st.neraca.cols[0]) || fsrDate(st.lr.cols[0]);
    const lrHead = pages.filter((p) => p.kind === "lr").slice(0, 1).map((p) => fsrLines(p.items).filter((l) => l.y < 170).map(fsrTxt).join(" ")).join(" ");
    const span = /(Sembilan|Nine)\W{0,4}(Bulan|Months?)/i.test(lrHead) ? "9 bulan" : /(Enam|Six)\W{0,4}(Bulan|Months?)/i.test(lrHead) ? "6 bulan" : /(Tiga|Three)\W{0,4}(Bulan|Months?)/i.test(lrHead) ? "3 bulan" : /Tahun|Years? Ended|Twelve[- ]Months?/i.test(lrHead) ? "12 bulan" : "";
    let src = {}; try { src = fsrSrcPack(pages); } catch (e) { src = {}; }
    return { meta, st, notes, per, span, src, nPages: pages.length, empty: pages.filter((p) => p.empty).map((p) => p.n), kinds: pages.map((p) => p.kind), file, eng: (() => { const e = { neraca: [], lr: [], ak: [] }; pages.forEach((p) => { const h = fsrLines(p.items).filter((l) => l.y < 200).map(fsrTxt).join(" ").toUpperCase(); if (/STATEMENTS? OF FINANCIAL POSITION|BALANCE SHEETS?/.test(h)) e.neraca.push(p.n); if (/STATEMENTS? OF (PROFIT OR LOSS|COMPREHENSIVE INCOME|INCOME)/.test(h)) e.lr.push(p.n); if (/STATEMENTS? OF CASH FLOWS?/.test(h)) e.ak.push(p.n); }); return e; })() };
  }
  // ---- Bacaan ulang oleh Claude (cadangan): halaman laporan yang gagal dibaca aturan tetap ----
  // Aturan tetap selalu jalan lebih dulu. Claude hanya dipanggil untuk laporan yang kosong / ada angka ditandai /
  // neraca tidak seimbang. Setiap angka dari Claude wajib tercetak persis di halaman itu; yang tidak ada ditolak.
  function fsrAiWeak(R, pages) {
    const w = []; R.key = fsrKeys(R.st); const ck = fsrChecks(R);
    ["neraca", "lr", "ak"].forEach((k) => {
      const S = R.st[k], bad = S.rows.filter((r) => r.bad).length, bal = k === "neraca" && ck.some((c) => /^Aset = /.test(c.t) && c.ok === false);
      if (S.rows.length && !bad && !bal) return;
      let ps = pages.filter((p) => p.kind === k); if (!ps.length) ps = pages.filter((p) => (R.eng && R.eng[k] || []).includes(p.n));
      ps = ps.filter((p) => !p.empty).slice(0, 4); if (ps.length) w.push({ k, pages: ps, why: !S.rows.length ? "kosong" : bad ? bad + " angka gagal dibaca" : "neraca tidak seimbang" });
    });
    return w;
  }
  const FSR_AI_KIND = { neraca: "neraca (laporan posisi keuangan)", lr: "laporan laba rugi dan penghasilan komprehensif lain", ak: "laporan arus kas" };
  function fsrAiText(pg) { return fsrLines(pg.items).map((l) => l.its.map((i) => i.s.trim()).join(" | ")).join("\n"); }
  function fsrAiPrompt(wk) {
    return "Kamu membaca teks mentah halaman laporan keuangan perusahaan Indonesia yang diekstrak dari PDF (tiap baris = satu baris di halaman, potongan dipisah \" | \"; potongan bisa terbelah, mis. \"202\" + \"6\" atau \"(\" terpisah dari angkanya). " +
      "Tugas: ekstrak " + FSR_AI_KIND[wk.k] + " ke JSON. Balas HANYA JSON tanpa teks lain, bentuk persis: {\"cols\":[\"tanggal kolom berjalan\",\"tanggal kolom pembanding\"],\"rows\":[{\"l\":\"nama akun (bahasa Indonesia bila ada)\",\"n\":\"nomor catatan atau kosong\",\"v\":[\"angka kolom berjalan\",\"angka kolom pembanding\"]}]}. " +
      "Aturan: (1) salin angka PERSIS seperti tercetak di teks (titik ribuan, kurung untuk negatif, tanda \"-\" untuk nol); jangan menghitung, membulatkan, menjumlah, atau mengarang; (2) bila angka tidak ada di baris itu, isi null; (3) abaikan teks bahasa Inggris, judul halaman, catatan kaki, dan nomor catatan sebagai angka; (4) pertahankan urutan baris; baris judul tanpa angka boleh dilewati; (5) kolom pertama angka = periode berjalan, kedua = pembanding.\n\n" +
      wk.pages.map((p) => "=== HALAMAN " + p.n + " ===\n" + fsrAiText(p)).join("\n\n");
  }
  // Terapkan jawaban Claude ke R.st[k]. Angka yang tidak tercetak di halaman ditolak (null + bad). Mengembalikan jumlah baris diterima.
  function fsrAiApply(R, wk, reply) {
    let J = null; try { const t = String(reply || ""), a = t.indexOf("{"), b = t.lastIndexOf("}"); J = a >= 0 && b > a ? JSON.parse(t.slice(a, b + 1)) : null; } catch (e) { J = null; }
    if (!J || !Array.isArray(J.rows)) return 0;
    const norm = (z) => String(z).replace(/[\s()]/g, ""), hay = norm(wk.pages.map((p) => p.items.map((i) => i.s).join("")).join("|"));
    const unit = R.meta.unit, out = [];
    J.rows.forEach((r) => {
      const l = String(r && r.l || "").replace(/\s+/g, " ").trim(); if (!l || !Array.isArray(r.v)) return;
      const raw = [0, 1].map((i) => (r.v[i] == null || r.v[i] === "" ? null : String(r.v[i]).trim())), v = [null, null], bad = [false, false];
      raw.forEach((x, i) => { if (x == null) return; const nx = norm(x.replace(/^-(?=\d)/, "")), found = nx === "-" || nx === "–" ? true : hay.includes(nx);
        let n = found ? fsrNumParse(x) : null; if (n != null) n *= unit; else if (found && unit !== 1n && !/per saham|per share/i.test(l)) { n = fsrDecScale(x, unit); }
        if (n == null) bad[i] = true; v[i] = n; });
      if (v[0] == null && v[1] == null && !bad[0] && !bad[1]) return;
      out.push({ label: l, parent: null, notes: String(r.n || "").replace(/[^\d,]/g, ""), inh: "", v, raw, dec: false, page: wk.pages[0].n, y: 0, bad: bad[0] || bad[1], ai: true });
    });
    if (!out.length) return 0;
    const old = R.st[wk.k], oldBad = old.rows.filter((r) => r.bad).length, newBad = out.filter((r) => r.bad).length;
    const bak = old.rows; old.rows = out; if (Array.isArray(J.cols) && J.cols.length && !(old.cols && old.cols.length)) old.cols = J.cols.map(String).slice(0, 2);
    R.key = fsrKeys(R.st); const ck = fsrChecks(R);
    const better = !bak.length || newBad < oldBad || (newBad === oldBad && ck.every((c) => c.ok !== false)) || (wk.why === "neraca tidak seimbang" && ck.some((c) => /^Aset = /.test(c.t) && c.ok === true));
    if (!better) { old.rows = bak; return 0; }
    if (!R.per) R.per = fsrDate((R.st.neraca.cols || [])[0]) || fsrDate((R.st.lr.cols || [])[0]);
    return out.length;
  }
  function fsrKeys(st) {
    const find = (k, re, from) => { const r = ((st[k] ? st[k].rows : []) || []).slice(from || 0).find((x) => re.test(x.label)); return r || null; };
    return {
      aset: find("neraca", /^(TOTAL|JUMLAH) (ASET|ASSETS)$/i), liab: find("neraca", /^(TOTAL|JUMLAH) (LIABILITAS|LIABILITIES)$/i), ek: find("neraca", /^(TOTAL|JUMLAH) (EKUITAS|(STOCKHOLDERS['’]?|SHAREHOLDERS['’]?|OWNERS['’]? )?EQUITY)$/i), le: find("neraca", /^(TOTAL|JUMLAH) (LIABILITAS DAN EKUITAS|LIABILITIES AND (STOCKHOLDERS['’]? |SHAREHOLDERS['’]? )?EQUITY)$/i),
      kasN: find("neraca", /^(Kas dan setara kas|Kas dan bank|Kas|Cash and cash equivalents|Cash and banks?|Cash)$/i),
      pend: find("lr", /^PENDAPATAN|^PENJUALAN|^(NET )?(REVENUES?|SALES)\b/i), laba: find("lr", /LABA (NETO|BERSIH) (PERIODE|TAHUN) BERJALAN$/i) || find("lr", /^LABA (PERIODE|TAHUN) BERJALAN$/i) || find("lr", /^(NET )?(PROFIT|INCOME|EARNINGS)( FOR THE (PERIOD|YEAR))?$/i) || find("lr", /^LABA (NETO|BERSIH)|^(NET )?PROFIT FOR THE (PERIOD|YEAR)/i),
      kasAw: find("ak", /KAS DAN (SETARA KAS|BANK) (PADA )?AWAL|CASH AND (CASH EQUIVALENTS|BANKS?)( AT)? (THE )?(BEGINNING|START)/i), kas: find("ak", /KAS DAN (SETARA KAS|BANK) (PADA )?AKHIR|CASH AND (CASH EQUIVALENTS|BANKS?)( AT)? (THE )?END/i),
      fx: find("ak", /^(efek|pengaruh|dampak) (perubahan )?(nilai )?(kurs|selisih kurs|tukar)|^terhadap kas dan (setara kas|bank)$|^effects? of (foreign )?exchange/i), op: find("ak", /Aktivitas Operasi$|Operating Activities$/i), inv: find("ak", /Aktivitas Investasi$|Investing Activities$/i), fin: find("ak", /Aktivitas Pendanaan$|Financing Activities$/i)
    };
  }
  function fsrChecks(R) { try { return fsrChecksRaw(R); } catch (e) { return [{ t: "Pemeriksaan otomatis", ok: null, d: null, note: "tidak bisa dijalankan (" + (e && e.message || "galat") + ")" }]; } }
  function fsrChecksRaw(R) {
    const k = R.key, v = (r) => (r && r.v[0] != null ? r.v[0] : null), C = [];
    const add = (t, a, b, extra) => C.push({ t, ok: a != null && b != null ? a === b : null, d: a != null && b != null ? a - b : null, ...extra });
    add("Aset = Liabilitas + Ekuitas", v(k.aset), v(k.liab) != null && v(k.ek) != null ? v(k.liab) + v(k.ek) : null);
    add("Kas akhir arus kas = kas neraca", v(k.kas), v(k.kasN));
    const n = (k.kas && (k.kas.notes || "").split(",").find((x) => /^\d+$/.test(x))) || "4", nt = R.notes[n];
    const ntT = nt ? (nt.rows || []).filter((r) => /^(jumlah|total)\b/i.test(r.label) && r.v && r.v[0] != null) : [], ntM = ntT.find((r) => r.v[0] === v(k.kas));
    add("Kas akhir = total Catatan " + n, v(k.kas), ntM ? ntM.v[0] : nt && nt.total ? nt.total.v[0] : null);
    if (k.kasAw && k.op && k.inv && k.fin && [k.kasAw, k.op, k.inv, k.fin].every((r) => v(r) != null)) add("Kas awal + operasi + investasi + pendanaan" + (k.fx ? " + selisih kurs" : "") + " = kas akhir", v(k.kasAw) + v(k.op) + v(k.inv) + v(k.fin) + (k.fx && v(k.fx) != null ? v(k.fx) : 0n), v(k.kas));
    // subtotal: baris "Total ..." = jumlah baris sejak judul/total sebelumnya (neraca), dicek bila cocok
    let sub = 0, subOk = 0; const bad = [];
    const rs = R.st.neraca.rows; let acc = [0n, 0n], cnt = 0;
    rs.forEach((r) => { if (/^(total|jumlah|sub-?total)\b/i.test(r.label)) { if (cnt > 1 && !/^(TOTAL|JUMLAH) (ASET|ASSETS|LIABILITAS|LIABILITIES|EKUITAS|EQUITY|LIABILITAS DAN EKUITAS|LIABILITIES AND EQUITY)$/i.test(r.label)) { sub++; if (r.v[0] === acc[0]) subOk++; else bad.push(r.label); } acc = [0n, 0n]; cnt = 0; } else if (r.v[0] != null) { acc[0] += r.v[0]; cnt++; } });
    C.push({ t: "Subtotal = jumlah baris (neraca)", ok: sub ? subOk === sub : null, d: null, note: sub ? subOk + " dari " + sub + " cocok" + (bad.length ? " · cek: " + bad.join(", ") : "") : "tidak ada subtotal terbaca" });
    const unread = ["neraca", "lr", "ak"].reduce((a, s) => a + R.st[s].rows.filter((r) => r.bad).length, 0);
    C.push({ t: "Angka gagal dibaca", ok: unread === 0, d: null, note: unread ? unread + " angka ditandai" : "tidak ada" });
    return C;
  }
