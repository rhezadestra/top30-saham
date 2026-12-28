#!/usr/bin/env node
// Data ringan untuk Beranda: data/beranda.json. Tanpa AI dan tanpa jaringan. Dijalankan GitHub Actions (beranda.yml) tiap data KSEI atau dokumen IDX berubah.
//   own  cerita kepemilikan teratas tiap emiten, dari data bulanan (>=1%) dan harian (>=5%), memakai kode yang sama dengan halaman Ownership
//   dok  dokumen IDX yang penting (dividen, aksi korporasi, transaksi, utang, dan lainnya yang ditandai) 45 hari terakhir
// node scripts/beranda_data.js
const fs = require("fs"), path = require("path"), A = path.join(__dirname, ".."), H = fs.readFileSync(path.join(A, "claude/proto.html"), "utf8");
const ambil = (n, v) => { const b = H.slice(H.indexOf("// " + n + "-START"), H.indexOf("// " + n + "-END")); return (0, eval)("(" + b.slice(b.indexOf("const " + v + " = ") + v.length + 9, b.lastIndexOf(";")).trim() + ")"); };
const rx = H.match(/const OW_RX = (\{[\s\S]*?\n\s+pe: [^\n]*\});/); global.OW_RX = (0, eval)("(" + rx[1] + ")");
global.ow = { lib: [] }; global.owIDB = { all: async () => [], put() {} }; global.owClone = (o) => JSON.parse(JSON.stringify(o)); global.getJSON = async (f) => JSON.parse(fs.readFileSync(path.join(A, f), "utf8"));
global.esc = (s) => s; let BHS = "id"; global.moLang = () => BHS; global.moT = (a, b) => (BHS === "en" && b != null ? b : a); global.owN = (v, d = 0) => Number(v || 0).toLocaleString(BHS === "en" ? "en-US" : "id-ID", { minimumFractionDigits: d, maximumFractionDigits: d }); global.owDate = (x) => x; global.moCut = (s, n) => (s.length > n ? s.slice(0, n - 1).trimEnd() + "…" : s);
const sk = H.match(/const SINGKAT = [^\n]+/)[0].replace(/^const SINGKAT = /, "").replace(/;?\s*$/, ""), nmX = H.match(/\n    const nm = \(s, n\) => \{ s = String\(s\)[^\n]+/)[0].trim().replace(/^const nm = /, "").replace(/;$/, "");
global.O3 = { nm: (0, eval)("(() => { const SINGKAT = " + sk + "; return " + nmX + "; })()") };
const PW = JSON.parse(fs.readFileSync(path.join(A, "data/harga_mingguan.json"), "utf8")); global.owPx = (e) => { const a = (PW.items[e.ticker] || []).filter(Boolean); return a[a.length - 1] || 0; };
global.OWX = { saham(e) { const o = e.pemegang.find((p) => !p.baru && p.persen - p.delta_persen > 0.5 && p.persen > 0.5); if (!o) return 0; const a = o.lembar / o.persen, b = (o.lembar - o.delta_lembar) / (o.persen - o.delta_persen); return b > 0 ? (a / b - 1) * 100 : 0; } };
global.KS = ambil("KS", "KS"); const CR = ambil("CR", "CR");
const teks = (h) => String(h).replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, " ").trim();
(async () => {
  await KS.muat(); const L = KS.daftar(), own = {}, info = {};
  const AL = JSON.parse(fs.readFileSync(path.join(A, "data/ksei/alasan.json"), "utf8")).items || [];
  for (const amb of [1, 5]) {
    const x = L.filter((v) => v.ambang === amb).pop(); if (!x) continue;
    const susun = () => { const d = KS.doc(x); return { ambang: d.ambang, ctl: d.ctl, periode: d.periode, periodeLalu: d.periode_lalu, em: d.emiten.map((e) => ({ ...e, m: { lembarB: e.lembar_beredar }, keluar: e.keluar.map((k) => ({ ...k, persen: 0, lembar: 0, delta_persen: -k.persen_lalu, delta_lembar: -k.lembar_lalu, keluar: true })) })) }; };
    BHS = "id"; const D = susun(), X = CR.semua(D).L, kid = X.map((s) => teks(CR.kal(s, D))); BHS = "en"; const ken = X.map((s) => teks(CR.kal(s, D))); BHS = "id";
    info[amb] = [D.periodeLalu, D.periode];
    X.forEach((s, i) => { const t = s.e.ticker, r = AL.find((q) => q.k === t && (q.p || []).some((p) => p === D.periode || p === "h:" + D.periode)); (own[t] = own[t] || []).push([amb, s.j, Math.round((s.v || 0) / 1e9), kid[i], ken[i]].concat(r ? [[r.id, r.en, r.u]] : [])); });
  }
  const dok = {}, dir = path.join(A, "data/dokumen"), lalu = new Date(Date.now() - 45 * 864e5).toISOString().slice(0, 10);
  for (const f of fs.readdirSync(dir)) { if (!/^[A-Z]{4}\.json$/.test(f)) continue; const d = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")), q = (d.info || []).filter((r) => r[3] && r[0] >= lalu).slice(0, 6).map((r) => [r[0], r[1], r[2], (r[4] || [])[0] || ""]); if (q.length) dok[f.slice(0, 4)] = q; }
  let kup = ""; try { kup = JSON.parse(fs.readFileSync(path.join(A, "data/ksei/status.json"), "utf8")).up || ""; } catch (e) {}
  const out = { ksei: info, kup, own, dok }, P = path.join(A, "data/beranda.json"); let lama = null; try { lama = JSON.parse(fs.readFileSync(P, "utf8")); } catch (e) {}
  if (lama) { const { up, ...z } = lama; if (JSON.stringify(z) === JSON.stringify(out)) { console.log("tidak ada perubahan"); return; } }
  const w = new Date(Date.now() + 7 * 36e5).toISOString().slice(0, 19) + "+07:00"; fs.writeFileSync(P, JSON.stringify({ up: w, ...out }));
  console.log("OK", Object.keys(own).length, "emiten bercerita,", Object.keys(dok).length, "emiten berdokumen,", fs.statSync(P).size, "bita");
})();
