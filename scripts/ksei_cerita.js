#!/usr/bin/env node
// Daftar cerita kepemilikan terbesar dari data/ksei/, memakai kode yang sama dengan aplikasi (blok KS dan CR di claude/proto.html).
// node scripts/ksei_cerita.js [jumlah] [periode, mis. 2026-11-30 atau 5:2026-12-23]
const fs = require("fs"), path = require("path"), A = path.join(__dirname, ".."), H = fs.readFileSync(path.join(A, "claude/proto.html"), "utf8");
const ambil = (n, v) => { const b = H.slice(H.indexOf("// " + n + "-START"), H.indexOf("// " + n + "-END")); return (0, eval)("(" + b.slice(b.indexOf("const " + v + " = ") + v.length + 9, b.lastIndexOf(";")).trim() + ")"); };
const rx = H.match(/const OW_RX = (\{[\s\S]*?\n\s+pe: [^\n]*\});/); global.OW_RX = (0, eval)("(" + rx[1] + ")");
global.ow = { lib: [] }; global.owIDB = { all: async () => [], put() {} }; global.owClone = (o) => JSON.parse(JSON.stringify(o)); global.getJSON = async (f) => JSON.parse(fs.readFileSync(path.join(A, f), "utf8"));
global.esc = (s) => s; global.moLang = () => "id"; global.moT = (a) => a; global.owN = (v, d = 0) => Number(v || 0).toLocaleString("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d }); global.owDate = (x) => x; global.O3 = { nm: (s) => s };
const PW = JSON.parse(fs.readFileSync(path.join(A, "data/harga_mingguan.json"), "utf8")); global.owPx = (e) => { const a = (PW.items[e.ticker] || []).filter(Boolean); return a[a.length - 1] || 0; };
global.OWX = { saham(e) { const o = e.pemegang.find((p) => !p.baru && p.persen - p.delta_persen > 0.5 && p.persen > 0.5); if (!o) return 0; const a = o.lembar / o.persen, b = (o.lembar - o.delta_lembar) / (o.persen - o.delta_persen); return b > 0 ? (a / b - 1) * 100 : 0; } };
global.KS = ambil("KS", "KS"); const CR = ambil("CR", "CR");
(async () => {
  await KS.muat(); const L = KS.daftar(), w = process.argv[3], x = w ? L.find((v) => (v.ambang === 5 ? "5:" : "") + v.periode === w) : L.filter((v) => v.ambang === 1).pop(); if (!x) throw new Error("periode tidak ada: " + L.map((v) => (v.ambang === 5 ? "5:" : "") + v.periode).join(", "));
  const d = KS.doc(x), D = { ambang: d.ambang, ctl: d.ctl, periode: d.periode, periodeLalu: d.periode_lalu, em: d.emiten.map((e) => ({ ...e, m: { lembarB: e.lembar_beredar }, keluar: e.keluar.map((k) => ({ ...k, persen: 0, lembar: 0, delta_persen: -k.persen_lalu, keluar: true })) })) };
  const X = CR.semua(D).L; console.log(D.periodeLalu + " → " + D.periode + " · " + X.length + " cerita"); X.slice(0, +process.argv[2] || 12).forEach((s) => console.log(s.e.ticker, "[" + CR.J[s.j][0] + "]", "Rp" + (s.v / 1e12).toFixed(2) + " T", CR.kal(s, D).replace(/<\/?b>/g, "")));
})();
