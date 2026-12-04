// Dijalankan di tab https://www.idx.co.id/id/perusahaan-tercatat/data-kepemilikan-saham/ (Claude in Chrome,
// javascript_tool). Mengunduh xlsx "Pemegang Saham di Atas 5%" terbaru langsung di halaman IDX, membacanya tanpa
// pustaka luar, lalu membandingkan dengan data/ownership.json di GitHub. Hasil: teks diff ringkas
// (baris U/D/E + CHECK) untuk diterapkan oleh scripts/ownership_apply_diff.py.
// Atur OPS.offset/limit untuk mengambil hasil per bagian bila teks terlalu panjang.
(async (OPS) => {
  const links = [...document.querySelectorAll('a[href*="lima-persen"]')].map((a) => a.pathname);
  if (!links.length) return "ERROR: tautan lima-persen tidak ditemukan di halaman";
  const path = OPS.path || links[0];
  const buf = new Uint8Array(await (await fetch(path, { cache: "no-store" })).arrayBuffer());
  const dv = new DataView(buf.buffer);
  let eocd = buf.length - 22; while (eocd > 0 && dv.getUint32(eocd, true) !== 0x06054b50) eocd--;
  const n = dv.getUint16(eocd + 10, true); let p = dv.getUint32(eocd + 16, true); const ent = {};
  for (let i = 0; i < n; i++) {
    const meth = dv.getUint16(p + 10, true), cs = dv.getUint32(p + 20, true), nl = dv.getUint16(p + 28, true), xl = dv.getUint16(p + 30, true), cl = dv.getUint16(p + 32, true), lo = dv.getUint32(p + 42, true);
    ent[new TextDecoder().decode(buf.subarray(p + 46, p + 46 + nl))] = { meth, cs, lo }; p += 46 + nl + xl + cl;
  }
  async function read(name) {
    const e = ent[name]; if (!e) return null;
    const off = e.lo + 30 + dv.getUint16(e.lo + 26, true) + dv.getUint16(e.lo + 28, true), raw = buf.subarray(off, off + e.cs);
    if (e.meth === 0) return new TextDecoder().decode(raw);
    return await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).text();
  }
  const X = (s) => new DOMParser().parseFromString(s, "application/xml");
  const ssx = await read("xl/sharedStrings.xml");
  const ss = ssx ? [...X(ssx).getElementsByTagName("si")].map((si) => [...si.getElementsByTagName("t")].map((t) => t.textContent).join("")) : [];
  const sheetName = Object.keys(ent).filter((k) => /^xl\/worksheets\/sheet\d+\.xml$/.test(k)).sort()[0];
  const sx = X(await read(sheetName));
  const col = (r) => { let c = 0; for (const ch of r.replace(/\d+/g, "")) c = c * 26 + ch.charCodeAt(0) - 64; return c - 1; };
  const rows = [...sx.getElementsByTagName("row")].map((row) => {
    const a = [];
    for (const c of row.getElementsByTagName("c")) {
      const t = c.getAttribute("t"), v = c.getElementsByTagName("v")[0], is = c.getElementsByTagName("is")[0];
      a[col(c.getAttribute("r"))] = t === "s" ? ss[+v.textContent] : t === "b" ? (v && v.textContent === "1" ? "TRUE" : "FALSE") : t === "inlineStr" ? (is ? is.textContent : "") : v ? v.textContent : null;
    }
    return a;
  });
  const hi = rows.findIndex((r) => r[0] === "No" && r[1] === "Kode Efek");
  if (hi < 0) return "ERROR: header tabel tidak ditemukan";
  const tgl = (s) => { const m = String(s || "").toUpperCase().match(/(\d{1,2})-([A-Z]{3})-(\d{4})/); const M = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]; return m ? m[3] + "-" + String(M.indexOf(m[2]) + 1).padStart(2, "0") + "-" + m[1].padStart(2, "0") : ""; };
  const periode = tgl(rows[hi][14]), num = (v) => { if (v == null) return null; const s = String(v).replace(/,/g, "").trim(); return s === "" || s === "-" || isNaN(+s) ? null : +s; };
  const key = (s) => s.toUpperCase().replace(/[^A-Z0-9 ]/g, " ").split(/\s+/).filter((t) => t && !["PT", "P", "T", "TBK", "PERSERO"].includes(t)).join(" ");
  const cur = [];
  for (const r of rows.slice(hi + 2)) {
    if (!r[1] || r[0] == null || r[0] === "" || !r[4]) continue;
    const nama = String(r[4]).replace(/\s+/g, " ").trim().replace(/\s*-\s*NOSID\d+$|\s+ID\d{9,}$/, "");
    const lb = num(r[15]), pc = num(r[16]); if (lb == null || pc == null) continue;
    cur.push({ tk: String(r[1]).trim().toUpperCase(), em: String(r[2] || "").trim(), nama, k: key(nama), b: r[8] ? 1 : 0, dom: String(r[9] || "").trim(), la: r[10] === "A" ? "A" : "L", lb: Math.round(lb), pc: Math.round(pc * 100) / 100 });
  }
  const base = await (await fetch("https://raw.githubusercontent.com/rhezadestra/top30-saham/main/data/ownership.json", { cache: "no-store" })).json();
  const bm = new Map(), btk = new Set();
  for (const e of base.emiten) { btk.add(e.ticker); for (const h of e.pemegang) bm.set(e.ticker + "|" + key(h.nama), h); }
  const out = [], seen = new Set(), newTk = new Map();
  for (const c of cur) {
    const id = c.tk + "|" + c.k; seen.add(id);
    if (!btk.has(c.tk)) newTk.set(c.tk, c.em);
    const h = bm.get(id);
    if (h && h.lembar === c.lb && Math.abs(h.persen - c.pc) < 0.005 && (h.lokal_asing === "Asing") === (c.la === "A")) continue;
    out.push(["U", c.tk, c.nama, c.b, c.dom, c.la, c.lb, c.pc].join("|"));
  }
  for (const id of bm.keys()) if (!seen.has(id)) out.push("D|" + id);
  for (const [tk, em] of newTk) out.push("E|" + tk + "|" + em);
  const sumPc = cur.reduce((s, c) => s + Math.round(c.pc * 100), 0), sumLb = cur.reduce((s, c) => s + BigInt(c.lb), 0n);
  const head = "PERIODE|" + periode + "\nFILE|" + path + "\nBASE|" + base.periode + "\nCHECK|" + cur.length + "|" + sumPc + "|" + sumLb.toString() + "\nLINES|" + out.length;
  const body = out.slice(OPS.offset || 0, (OPS.offset || 0) + (OPS.limit || 400)).join("\n");
  return head + "\n" + body;
})({ offset: 0, limit: 400 });
