// Dijalankan di tab https://www.idx.co.id/id/perusahaan-tercatat/data-kepemilikan-saham/ (Claude in Chrome, javascript_tool).
// Membaca berkas "Pemegang Saham di Atas 1%" (bulanan) dan "di Atas 5%" (harian) langsung di halaman IDX, tanpa menyimpan apa pun ke komputer,
// lalu memadatkannya (kamus nama + selisih antarperiode + gzip) supaya bisa dibaca lewat get_page_text dan disimpan oleh scripts/ksei_merge.py.
// Panggil dengan { punya: [nama berkas yang sudah ada di data/ksei/index.json] }. Hasil: jumlah halaman; cetak tiap halaman dengan window.__hal(n).
async (OPS) => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), had = new Set(OPS.punya || []);
  const sel = document.querySelector("select.footer__row-count__select");
  if (sel) { sel.value = [...sel.options].pop().value; sel.dispatchEvent(new Event("change", { bubbles: true })); await sleep(2500); }
  const link = (k) => [...new Set([...document.querySelectorAll('a[href*="' + k + '"]')].map((a) => a.pathname))], nm = (p) => p.split("/").pop();
  const s1 = link("satu-persen"), s5 = link("lima-persen");
  if (!s1.length) return "ERROR: tautan satu-persen tidak ditemukan di halaman";
  async function xlsx(path) {
    const re = await fetch(path, { cache: "no-store" }); if (!re.ok) throw new Error(nm(path) + " " + re.status);
    const buf = new Uint8Array(await re.arrayBuffer()), dv = new DataView(buf.buffer);
    let eo = buf.length - 22; while (eo > 0 && dv.getUint32(eo, true) !== 0x06054b50) eo--; if (eo <= 0) throw new Error(nm(path) + " bukan xlsx");
    const n = dv.getUint16(eo + 10, true); let p = dv.getUint32(eo + 16, true); const ent = {};
    for (let i = 0; i < n; i++) { const nl = dv.getUint16(p + 28, true); ent[new TextDecoder().decode(buf.subarray(p + 46, p + 46 + nl))] = { m: dv.getUint16(p + 10, true), cs: dv.getUint32(p + 20, true), lo: dv.getUint32(p + 42, true) }; p += 46 + nl + dv.getUint16(p + 30, true) + dv.getUint16(p + 32, true); }
    const rd = async (k) => { const e = ent[k]; if (!e) return null; const o = e.lo + 30 + dv.getUint16(e.lo + 26, true) + dv.getUint16(e.lo + 28, true), raw = buf.subarray(o, o + e.cs); return e.m === 0 ? new TextDecoder().decode(raw) : await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).text(); };
    const X = (t) => new DOMParser().parseFromString(t, "application/xml"), T = (d, t) => [...d.getElementsByTagNameNS("*", t)];
    const sst = await rd("xl/sharedStrings.xml"), ss = sst ? T(X(sst), "si").map((si) => T(si, "t").map((t) => t.textContent).join("")) : [];
    const col = (r) => { let c = 0; for (const ch of r.replace(/\d+/g, "")) c = c * 26 + ch.charCodeAt(0) - 64; return c - 1; }, out = [];
    for (const k of Object.keys(ent).filter((k) => /^xl\/worksheets\/sheet\d+\.xml$/.test(k)).sort())
      out.push(...T(X(await rd(k)), "row").map((row) => { const a = []; T(row, "c").forEach((c) => { const t = c.getAttribute("t"), v = T(c, "v")[0]; a[col(c.getAttribute("r"))] = t === "s" ? ss[+v.textContent] : t === "b" ? (v && v.textContent === "1" ? "TRUE" : "FALSE") : t === "inlineStr" ? T(c, "t").map((x) => x.textContent).join("") : v ? v.textContent : null; }); return a; }));
    return out;
  }
  const cl = (v) => String(v == null ? "" : v).replace(/\s+/g, " ").trim(), num = (v) => { const s = cl(v).replace(/,/g, ""); return s === "" || s === "-" || isNaN(+s) ? null : +s; };
  const M = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
  const tgl = (v) => { const s = cl(v); if (/^\d{5}(\.\d+)?$/.test(s)) return new Date(Date.UTC(1899, 11, 30) + Math.floor(+s) * 864e5).toISOString().slice(0, 10); let m = s.toUpperCase().match(/(\d{1,2})[- ]([A-Z]{3})[A-Z]*[- ](\d{4})/); if (m) return m[3] + "-" + String(M.indexOf(m[2]) + 1).padStart(2, "0") + "-" + m[1].padStart(2, "0"); m = s.match(/(\d{4})-(\d\d)-(\d\d)/); if (m) return m[0]; m = s.match(/(\d\d)\/(\d\d)\/(\d{4})/); return m ? m[3] + "-" + m[2] + "-" + m[1] : ""; };
  // Baris: [kode, nama emiten, nama pemegang, klasifikasi, pengendali/afiliasi, L/A, domisili, lembar, persen]
  function satu(R) {
    const hi = R.findIndex((r) => r.includes("SHARE_CODE")); if (hi < 0) throw new Error("kepala tabel 1% tidak ditemukan");
    const H = R[hi].map((v) => cl(v).toUpperCase()), c = (k) => H.indexOf(k), g = (r, k) => (c(k) < 0 ? "" : cl(r[c(k)])); let per = ""; const L = [];
    for (const r of R.slice(hi + 1)) { const lb = num(r[c("TOTAL_HOLDING_SHARES")]), pc = num(r[c("PERCENTAGE")]); if (!g(r, "SHARE_CODE") || !g(r, "INVESTOR_NAME") || pc == null) continue; if (!per) per = tgl(r[c("DATE")]);
      L.push([g(r, "SHARE_CODE").toUpperCase(), g(r, "ISSUER_NAME"), g(r, "INVESTOR_NAME"), g(r, "INVESTOR_CLASSIFICATION"), g(r, "CONTROLLER_OR_AFFILIATE"), g(r, "LOCAL_FOREIGN"), g(r, "DOMICILE") || g(r, "NATIONALITY"), Math.round(lb || 0), Math.round(pc * 100) / 100]); }
    return { a: 1, per, L, H: H.join(",") };
  }
  function lima(R) {
    const hi = R.findIndex((r) => r[0] === "No" && r[1] === "Kode Efek"); if (hi < 0) throw new Error("kepala tabel 5% tidak ditemukan");
    const per = tgl(R[hi][14]), L = [];
    for (const r of R.slice(hi + 2)) { if (!r[1] || r[0] == null || r[0] === "" || !r[4]) continue; const lb = num(r[15]), pc = num(r[16]); if (lb == null || pc == null) continue;
      L.push([cl(r[1]).toUpperCase(), cl(r[2]), cl(r[4]).replace(/\s*-\s*NOSID\d+$|\s+ID\d{9,}$/, ""), r[8] ? "Individual" : "", "", cl(r[10]), cl(r[9]), Math.round(lb), Math.round(pc * 100) / 100]); }
    return { a: 5, per, L, H: "lima" };
  }
  try {
    const F = [];
    for (const p of s1.slice().reverse()) if (!had.has(nm(p))) { F.push({ f: nm(p), p, ...satu(await xlsx(p)) }); await sleep(300); }
    // Harian 5%: yang terbaru, ditambah satu yang bertanggal sama/terdekat sesudah periode bulanan terakhir (pembanding "sejak akhir bulan").
    const akhir = OPS.akhir || (F.length ? F[F.length - 1].per : ""), dt = (p) => (nm(p).match(/(\d{4}-\d\d-\d\d)/) || [])[1] || "";
    const pilih = s5.length ? [s5[0]] : []; if (akhir) { const c = s5.filter((p) => dt(p) > akhir).pop(); if (c && c !== s5[0]) pilih.unshift(c); }
    for (const p of pilih) if (!had.has(nm(p))) { F.push({ f: nm(p), p, ...lima(await xlsx(p)) }); await sleep(300); }
    if (!F.length) { window.__hal = null; return "TIDAK ADA YANG BARU"; }
    const K = [], ix = new Map(), S = [], sx = new Map(), s = (v) => { let i = sx.get(v); if (i == null) { i = S.length; sx.set(v, i); S.push(v); } return i; };
    const out = []; const prev = { 1: null, 5: null };
    for (const x of F) {
      const cur = new Map();
      x.L.forEach((r) => { const k = r.slice(0, 7).map(s).join(","); let i = ix.get(k); if (i == null) { i = K.length; ix.set(k, i); K.push(r.slice(0, 7).map(s)); } if (!cur.has(i)) cur.set(i, []); cur.get(i).push([r[7], r[8]]); });
      const pv = prev[x.a] || new Map(), ubah = [], hilang = [];
      for (const [i, v] of cur) { const o = pv.get(i); if (!o || JSON.stringify(o) !== JSON.stringify(v)) ubah.push([i, ...v.flat()]); }
      for (const i of pv.keys()) if (!cur.has(i)) hilang.push(i);
      out.push({ f: x.f, p: x.p, a: x.a, per: x.per, n: x.L.length, cek: String(x.L.reduce((t, r) => t + BigInt(r[7]), 0n)), ubah, hilang }); prev[x.a] = cur;
    }
    const tx = JSON.stringify({ v: 1, S, K, F: out }), gz = new Uint8Array(await new Response(new Blob([tx]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer());
    let b = ""; for (let i = 0; i < gz.length; i += 32766) b += btoa(String.fromCharCode(...gz.subarray(i, i + 32766)));
    const N = Math.ceil(b.length / 45000);
    // Halaman diawali baris # (pratinjau hasil jadi hemat) dan ditutup isi halaman pertama sebagai ganjalan, supaya panjangnya selalu
    // di atas 50.000 karakter dan hasil get_page_text tersimpan ke berkas, bukan tercetak ke percakapan. ksei_merge.py hanya membaca <<<n/N:…>>>.
    window.__hal = (n) => { const t = b.slice(n * 45000, (n + 1) * 45000), e = document.createElement("pre"); e.textContent = ("#".repeat(99) + "\n").repeat(24) + "<<<" + (n + 1) + "/" + N + ":" + t + ">>>\n" + (b.slice(0, 45000) + "~").repeat(Math.ceil(9000 / Math.min(45000, b.length)) + 1).slice(0, 60000 - t.length); document.body.innerHTML = ""; document.body.appendChild(e); return "halaman " + (n + 1) + " dari " + N; };
    return "OK " + N + " halaman · " + F.map((x) => x.per + " " + x.a + "% " + x.L.length).join(" · ");
  } catch (e) { return "ERROR " + e.message; }
}
