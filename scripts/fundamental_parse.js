  // ---- Pembaca PDF laporan keuangan (tanpa AI; angka hanya dari teks PDF) ----
  const FSR_NUMRE = /^\(?-?\d{1,3}(\.\d{3})*(,\d+)?\s*\)?$/;
  function fsrNumParse(s) {
    s = String(s).replace(/\s+/g, ""); if (s === "-" || s === "–" || s === "—") return 0n;
    const neg = /^\(.*\)$/.test(s) || /^-\d/.test(s); s = s.replace(/[()]/g, "").replace(/^-/, "");
    if (!/^\d{1,3}(\.\d{3})*$/.test(s) && !/^\d+$/.test(s)) return null;
    const b = BigInt(s.replace(/\./g, "")); return neg ? -b : b;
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
  const FSR_CONT_END = /(\-|,|\b(dan|dari|yang|untuk|ke|kepada|dengan|atau|di|pada|atas|dalam|sebagai|tanggal|per|nilai|sebesar))$|\d$|\($/i;
  function fsrIsCont(prev, cur, prevX, curX) {
    if (!prev) return false;
    if (/^[a-z(]/.test(cur)) return true;
    if (FSR_CONT_END.test(prev)) return true;
    const up = (s) => s === s.toUpperCase() && /[A-Z]/.test(s);
    if (up(prev) && up(cur) && curX >= prevX - 1) return true;
    if (/^(total|jumlah|kas neto|sub-?total)\b/i.test(prev) && curX > prevX) return true;
    if (!/\s/.test(prev) && curX > prevX) return true;
    return false;
  }
  const fsrNJ = (a, b) => (!a ? b : !b ? a : /,$/.test(a) ? a + b : a + "," + b);
  // Satu halaman laporan → baris {label, notes, v:[cur,cmp], page, y}
  function fsrStmtPage(pg, ctx) {
    const L = fsrLines(pg.items);
    let hi = L.findIndex((l) => l.its.some((i) => /^Catatan/i.test(i.s)));
    if (hi < 0) return { rows: [], cols: null };
    const hl = L[hi], cat = hl.its.find((i) => /^Catatan/i.test(i.s)), dh = hl.its.filter((i) => /(19|20)\d\d/.test(i.s));
    if (dh.length < 1) return { rows: [], cols: null };
    const noteX = cat.x - 16, valX = Math.max(cat.x + cat.w + 12, dh[0].x - 30), mid = dh.length > 1 ? (dh[0].x + dh[0].w + dh[1].x) / 2 : 1e9, enX = (dh[dh.length - 1].x + dh[dh.length - 1].w) + 16;
    const cols = dh.map((i) => i.s.replace(/\s*\/\s*$/, "").trim());
    const out = []; let frag = null, frags = [];
    const flushFrag = () => { if (frag) { frags.push(frag); frag = null; } };
    for (let k = hi + 2; k < L.length; k++) {
      const l = L[k], lab = [], nts = [], v1 = [], v2 = [], en = [];
      let lastV = null; l.its.forEach((i) => { const c = i.x + i.w / 2, z = i.s.trim(); if (z === ")" && lastV && i.x < enX + 10) { lastV.push(i); return; } if (i.x < noteX) lab.push(i); else if (i.x >= enX) en.push(i); else if (c >= valX && !(/^[0-9a-z,]+$/.test(z) && !/^\d{1,3}$/.test(z) && i.x < dh[0].x)) { lastV = c < mid ? v1 : v2; lastV.push(i); } else nts.push(i); });
      const t = fsrJoin(lab), nt = fsrJoin(nts).replace(/\s+/g, ""), lx = lab.length ? lab[0].x : null;
      if (/^Lihat Catatan|merupakan bagian|^See accompanying|^Catatan \d+ atas laporan/i.test(t)) break;
      if (!t && !nt && !v1.length && !v2.length) continue;
      const s1 = fsrJoin(v1).replace(/\s+/g, ""), s2 = fsrJoin(v2).replace(/\s+/g, ""), hasV = !!(s1 || s2);
      if (!hasV) {
        if (t && frag && !frag.t && frag.n) { frag = { t, x: lx, n: fsrNJ(frag.n, nt), y: l.y }; }
        else if (t && frag && fsrIsCont(frag.t, t, frag.x, lx)) { frag.t += " " + t; frag.n = fsrNJ(frag.n, nt); }
        else if (t) { let carry = ""; if (frag && /,$/.test(frag.n || "")) { const m = /^(.*?)([^,]*(?:,[^,]*)*,)$/.exec(frag.n); carry = frag.n; frag.n = ""; } flushFrag(); frag = { t, x: lx, n: fsrNJ(carry, nt), y: l.y }; }
        else if (nt && frag) frag.n = fsrNJ(frag.n, nt);
        else if (nt) { flushFrag(); frag = { t: "", x: 0, n: nt, y: l.y }; }
        continue;
      }
      let label = t, notes = nt, x = lx, y0 = l.y, parent = null;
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
    const nm = (txt.match(/PT\s+[A-Z0-9 .&\-]+?\s+Tbk/) || [])[0] || "";
    const unit = /dalam\s+jutaan\s+rupiah/i.test(txt) ? 1000000n : /dalam\s+ribuan\s+rupiah/i.test(txt) ? 1000n : 1n;
    const cur = /dolar\s+amerika|US\$|USD/i.test((txt.match(/\(Disajikan dalam[^)]*\)/i) || [""])[0]) ? "USD" : /Rupiah/i.test(txt) ? "IDR" : "?";
    const audit = /tidak\s+diaudit|unaudited/i.test(txt) ? "Tidak diaudit" : /laporan\s+auditor\s+independen|independent\s+auditor/i.test(txt) ? "Diaudit" : "Tidak disebutkan";
    return { name: nm.replace(/\s+/g, " ").trim(), unit, cur, audit };
  }
  const FSR_MON = { januari: 1, februari: 2, maret: 3, april: 4, mei: 5, juni: 6, juli: 7, agustus: 8, september: 9, oktober: 10, november: 11, desember: 12 };
  function fsrDate(s) { const m = /(\d{1,2})\s+([A-Za-z]+)\s+((?:19|20)\d\d)/.exec(s || ""); if (!m || !FSR_MON[m[2].toLowerCase()]) return null; return m[3] + "-" + String(FSR_MON[m[2].toLowerCase()]).padStart(2, "0") + "-" + m[1].padStart(2, "0"); }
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
    return idx;
  }
  // Isi satu catatan: baris angka + cuplikan teks (dari judul hingga catatan berikutnya, maks 6 halaman)
  // Tabel multi-kolom (mis. informasi segmen): sel angka berjejer dengan jarak kolom, tanpa teks di antaranya
  const FSR_FMT = /^\(?-?\d{1,3}(\.\d{3})+(,\d+)?\s*\)?$|^\(?-?\d+,\d+\s*\)?$/;
  function fsrMatCells(l, p) {
    const lim = p.w * 0.86, its = l.its.filter((i) => i.x > 150 && i.x + i.w / 2 < lim), isc = (i) => { const z = i.s.trim(); return FSR_NUMRE.test(z) || z === "-" || z === ")"; };
    const a = its.findIndex(isc); if (a < 0) return null; let b = its.length - 1; while (b > a && !isc(its[b])) b--;
    const mid = its.slice(a, b + 1); if (mid.some((i) => !isc(i))) return null;
    const cells = []; mid.forEach((i) => { const z = i.s.trim(); if (z === ")") { if (cells.length) cells[cells.length - 1].s += ")"; return; } cells.push({ s: z, r: i.x + i.w, x: i.x }); });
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
          T = null; const hdr = []; for (let k = li - 1, gy = l.y; k >= 0 && hdr.length < 6; k--) { const q = LS[k]; if (gy - q.y > 24 || q.y < 125 || q.its.some((i) => i.x <= 150 || FSR_FMT.test(i.s.trim()))) break; hdr.unshift(k); gy = q.y; }
          const capK = hdr.find((k) => /(19|20)\d\d/.test(fsrTxt(LS[k]))), hl = hdr.filter((k) => k !== capK).map((k) => LS[k]), anc = mc.cells.map((c) => c.r);
          const cols = anc.map((a, k) => { const its = []; hl.forEach((q) => q.its.forEach((i) => { const c = i.x + i.w / 2; if (Math.abs(c - (a - 30)) < 36 && anc.every((b, m) => m === k || Math.abs(c - (a - 30)) <= Math.abs(c - (b - 30)))) its.push({ y: q.y, x: i.x, s: i.s.trim() }); })); const raw = its.sort((x, y) => x.y - y.y || x.x - y.x).map((i) => i.s).join(" ").replace(/\s+/g, " ").trim(); return raw.includes("/") && raw.split("/")[0].trim() ? raw.split("/")[0].trim() : raw; });
          if (!hl.length || cols.some((c) => !c)) mc = null;
          else {
            const capT = capK != null ? fsrTxt(LS[capK]) : "";
            T = { cap: capT ? capT.split(" / ")[0].replace(/\s+/g, " ").trim() + (/lanjutan/i.test(capT) ? " (lanjutan)" : "") : "", anc, cols, rows: [], last: l.y, page: pn, y: l.y }; tbs.push(T);
            hdr.forEach((k) => { const z = txk.indexOf(pn + ":" + k); if (z >= 0) { tx.splice(z, 1); txk.splice(z, 1); } });
          }
        }
        if (mc && T) {
          const vals = T.anc.map(() => null); mc.cells.forEach((c) => { const j = T.anc.reduce((m, a, k) => (Math.abs(a - c.r) < Math.abs(T.anc[m] - c.r) ? k : m), 0); if (Math.abs(T.anc[j] - c.r) <= 30) vals[j] = c.s === "-" ? 0n : fsrNumParse(c.s); });
          let lb = fsrJoin(l.its.filter((i) => i.x + i.w / 2 < mc.x0 - 4 && i.x < p.w * 0.5)); const pv = T.rows[T.rows.length - 1];
          if (pv && pv.head && l.y - pv.y < 14 && /^[a-z]/.test(lb)) { lb = pv.label + " " + lb; T.rows.pop(); }
          T.rows.push({ label: lb, v: vals, page: pn, y: l.y }); T.last = l.y; return;
        }
        if (T) {
          if (l.y - T.last < 22 && !l.its.some((i) => FSR_NUMRE.test(i.s.trim()) && i.x > 150) && (l.its.some((i) => i.x <= 150) || !l.its.some((i) => i.x < p.w * 0.72))) {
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
        const t = fsrJoin(lb);
        if (!vals.length) { const tt = fsrJoin(l.its.filter((i) => i.x < p.w * 0.5)); if (tt && !/^(\d{1,2}\s+\w+\s+)?(19|20)\d\d/.test(tt) && !/^\(Disajikan/.test(tt) && !/^[A-Z][a-z]+ \d{1,2}, (19|20)\d\d/.test(tt) && tx.join(" ").length < 900 && !(/^\d{1,2}\.\s+[A-Z]/.test(tt) && /lanjutan/i.test(tt))) { tx.push(tt); txk.push(pn + ":" + li); } return; }
        rows.push({ label: t, v: vals.slice(0, 2).map((x) => (x ? fsrNumParse(x.s) : null)), page: pn, y: l.y });
      });
    }
    const tot = rows.filter((r) => /^(total|jumlah|neto|sub-?total)$/i.test(r.label)).pop() || null;
    return { ...h, rows, total: tot, cl, tb: tbs.filter((T) => T.rows.some((r) => !r.head)).map((T) => ({ cap: T.cap, cols: T.cols, page: T.page, rows: T.rows })), text: tx.join(" ").replace(/\s+/g, " ").slice(0, 900) };
  }
  function fsrParse(pages, file) {
    pages.forEach((p) => { const head = fsrLines(p.items).filter((l) => l.y < 130).map(fsrTxt).join(" "); p.kind = fsrKind(head); p.empty = !p.items.some((i) => i.s.trim()); });
    const meta = fsrMeta(pages), st = {};
    ["neraca", "lr", "ak"].forEach((k) => {
      const ps = pages.filter((p) => p.kind === k && pages.findIndex((q) => q.kind === "calk") > pages.indexOf(p) - 1); let cols = null, rows = [];
      ps.forEach((p) => { const r = fsrStmtPage(p); if (r.cols && !cols) cols = r.cols; rows = rows.concat(r.rows); });
      if (meta.unit !== 1n) rows.forEach((r) => { r.v = r.v.map((x) => (x == null ? x : x * meta.unit)); });
      st[k] = { cols: cols || [], rows, pages: ps.map((p) => p.n) };
    });
    const idx = fsrNoteIndex(pages), refs = new Set();
    ["neraca", "lr", "ak"].forEach((k) => st[k].rows.forEach((r) => (r.notes || "").split(",").forEach((t) => { if (/^\d+$/.test(t)) refs.add(t); })));
    const notes = {}; Object.keys(idx).forEach((n) => { const r = fsrNoteRows(pages, idx, n); if (r) notes[n] = r; });
    const per = fsrDate(st.neraca.cols[0]) || fsrDate(st.lr.cols[0]);
    const lrHead = pages.filter((p) => p.kind === "lr").slice(0, 1).map((p) => fsrLines(p.items).filter((l) => l.y < 140).map(fsrTxt).join(" ")).join(" ");
    const span = /Sembilan Bulan/i.test(lrHead) ? "9 bulan" : /Enam Bulan/i.test(lrHead) ? "6 bulan" : /Tiga Bulan/i.test(lrHead) ? "3 bulan" : /Tahun/i.test(lrHead) ? "12 bulan" : "";
    return { meta, st, notes, per, span, nPages: pages.length, empty: pages.filter((p) => p.empty).map((p) => p.n), kinds: pages.map((p) => p.kind), file, eng: (() => { const e = { neraca: [], lr: [], ak: [] }; pages.forEach((p) => { const h = fsrLines(p.items).filter((l) => l.y < 200).map(fsrTxt).join(" ").toUpperCase(); if (/STATEMENTS? OF FINANCIAL POSITION|BALANCE SHEETS?/.test(h)) e.neraca.push(p.n); if (/STATEMENTS? OF (PROFIT OR LOSS|COMPREHENSIVE INCOME|INCOME)/.test(h)) e.lr.push(p.n); if (/STATEMENTS? OF CASH FLOWS?/.test(h)) e.ak.push(p.n); }); return e; })() };
  }
  function fsrKeys(st) {
    const find = (k, re, from) => { const r = ((st[k] ? st[k].rows : []) || []).slice(from || 0).find((x) => re.test(x.label)); return r || null; };
    return {
      aset: find("neraca", /^(TOTAL|JUMLAH) ASET$/i), liab: find("neraca", /^(TOTAL|JUMLAH) LIABILITAS$/i), ek: find("neraca", /^(TOTAL|JUMLAH) EKUITAS$/i), le: find("neraca", /^(TOTAL|JUMLAH) LIABILITAS DAN EKUITAS$/i),
      kasN: find("neraca", /^Kas dan setara kas$/i),
      pend: find("lr", /^PENDAPATAN|^PENJUALAN/i), laba: find("lr", /LABA (NETO|BERSIH) (PERIODE|TAHUN) BERJALAN$/i) || find("lr", /^LABA (NETO|BERSIH)/i),
      kasAw: find("ak", /KAS DAN SETARA KAS AWAL/i), kas: find("ak", /KAS DAN SETARA KAS AKHIR/i),
      op: find("ak", /Aktivitas Operasi$/i), inv: find("ak", /Aktivitas Investasi$/i), fin: find("ak", /Aktivitas Pendanaan$/i)
    };
  }
  function fsrChecks(R) {
    const k = R.key, v = (r) => (r && r.v[0] != null ? r.v[0] : null), C = [];
    const add = (t, a, b, extra) => C.push({ t, ok: a != null && b != null ? a === b : null, d: a != null && b != null ? a - b : null, ...extra });
    add("Aset = Liabilitas + Ekuitas", v(k.aset), v(k.liab) != null && v(k.ek) != null ? v(k.liab) + v(k.ek) : null);
    add("Kas akhir arus kas = kas neraca", v(k.kas), v(k.kasN));
    const n = (k.kas && (k.kas.notes || "").split(",").find((x) => /^\d+$/.test(x))) || "4", nt = R.notes[n];
    add("Kas akhir = total Catatan " + n, v(k.kas), nt && nt.total ? nt.total.v[0] : null);
    if (k.kasAw && k.op && k.inv && k.fin) add("Kas awal + operasi + investasi + pendanaan = kas akhir", v(k.kasAw) + v(k.op) + v(k.inv) + v(k.fin), v(k.kas));
    // subtotal: baris "Total ..." = jumlah baris sejak judul/total sebelumnya (neraca), dicek bila cocok
    let sub = 0, subOk = 0; const bad = [];
    const rs = R.st.neraca.rows; let acc = [0n, 0n], cnt = 0;
    rs.forEach((r) => { if (/^(total|jumlah|sub-?total)\b/i.test(r.label)) { if (cnt > 1 && !/^(TOTAL|JUMLAH) (ASET|LIABILITAS|EKUITAS|LIABILITAS DAN EKUITAS)$/i.test(r.label)) { sub++; if (r.v[0] === acc[0]) subOk++; else bad.push(r.label); } acc = [0n, 0n]; cnt = 0; } else if (r.v[0] != null) { acc[0] += r.v[0]; cnt++; } });
    C.push({ t: "Subtotal = jumlah baris (neraca)", ok: sub ? subOk === sub : null, d: null, note: sub ? subOk + " dari " + sub + " cocok" + (bad.length ? " · cek: " + bad.join(", ") : "") : "tidak ada subtotal terbaca" });
    const unread = ["neraca", "lr", "ak"].reduce((a, s) => a + R.st[s].rows.filter((r) => r.bad).length, 0);
    C.push({ t: "Angka gagal dibaca", ok: unread === 0, d: null, note: unread ? unread + " angka ditandai" : "tidak ada" });
    return C;
  }
