// Pengumpul cuitan untuk Social Media Analytics. TEMPEL isi berkas ini apa adanya sebagai teks javascript_tool di tab X
// (X memblokir fetch ke luar dan eval, jadi tidak bisa dimuat dari GitHub). Hanya membaca halaman: tanpa klik, suka, atau kirim.
//   __mulai("2026-12-28", "2026-12-29")  menjalankan semua pencarian di latar (sejak tanggal WIB, sampai sebelum tanggal ini); jangan navigate sesudahnya
//   __cek()         kemajuan: "12/16 kandidat 140" atau "selesai kandidat 190 halaman 24"
//   __hal(n)        halaman n (mulai 0) daftar kandidat, <= 980 karakter: tema~id~akun~suka~repost~balasan~teks
//   __baca([id..])  teks lebih panjang (450 karakter) untuk beberapa id
window.__q = [
  ["ihsg", '(IHSG OR "bursa saham" OR "pasar saham") lang:in', 20], ["asing", 'asing (saham OR IHSG OR "net buy" OR "net sell") lang:in', 8],
  ["rupiah", '(rupiah OR "cadangan devisa") (dolar OR kurs OR BI OR devisa) lang:in', 20],
  ["aksi", '(dividen OR IPO OR RUPS OR akuisisi OR buyback OR "rights issue" OR delisting) (saham OR emiten) lang:in', 8],
  ["grup", '("Prajogo Pangestu" OR "grup Prajogo" OR "saham konglomerat" OR konglomerasi OR "grup Bakrie" OR "grup Salim" OR Hapsoro) (saham OR emiten) lang:in', 3],
  ["grup", '(BREN OR CUAN OR BRPT OR PTRO OR TPIA OR RATU OR RAJA OR BUMI OR DEWA OR DSSA) (saham OR IHSG) lang:in', 3],
  ["kebijakan", '(MSCI OR OJK OR BEI OR "free float" OR RKAB OR royalti OR DSI) (saham OR pasar OR emiten OR investor) lang:in', 8],
  ["bunga", '("BI Rate" OR "suku bunga" OR "Bank Indonesia") lang:in', 8], ["bunga", '(Fed OR FOMC) (rates OR policy OR inflation) lang:en', 300],
  ["ai", '(Nvidia OR OpenAI OR "AI stocks" OR semiconductor) (stock OR shares OR market OR earnings) lang:en', 400],
  ["minyak", '(oil OR OPEC OR Hormuz) (prices OR crude OR supply) lang:en', 400],
  ["komoditas", '(batubara OR "batu bara" OR nikel OR sawit OR CPO OR emas OR tembaga) (harga OR ekspor OR saham OR smelter) lang:in', 12],
  ["komoditas", '(coal OR nickel OR "palm oil" OR copper OR gold) (price OR prices OR export OR demand) lang:en', 400],
  ["emiten", '(BBCA OR BBRI OR BMRI OR BBNI OR TLKM OR ASII OR ANTM OR ADRO OR AADI OR GOTO OR UNVR OR ICBP) lang:in', 3],
  ["emiten", '(PTBA OR INCO OR MBMA OR AMMN OR EMAS OR AKRA OR INET OR MAPI OR BRIS OR DOID OR DMAS OR TOTL OR WINS OR WIFI) saham lang:in', 2],
  ["emiten", '(MDKA OR ITMG OR HRUM OR PANI OR PGAS OR MEDC OR ENRG OR SMGR OR JPFA OR CPIN OR KLBF OR TOBA) saham lang:in', 2]];
window.__xe = async (n) => {
  const num = (s) => { const m = String(s).replace(/\s/g, "").match(/^([\d.,]+)([KMBkmb]|rb|jt)?$/i); if (!m) return 0; let v = parseFloat(m[1].replace(/\.(?=\d{3}(\D|$))/g, "").replace(",", ".")); const u = (m[2] || "").toLowerCase(); return Math.round(v * (u === "k" || u === "rb" ? 1e3 : u === "m" || u === "jt" ? 1e6 : u === "b" ? 1e9 : 1)); };
  const count = (l, w) => { const m = l.match(new RegExp("([\\d.,]+\\s*(?:[KMBkmb]|rb|jt)?)\\s+(?:" + w + ")", "i")); return m ? num(m[1]) : 0; };
  const seen = new Map(), grab = () => document.querySelectorAll("article").forEach((a) => {
    const k = [...a.querySelectorAll('a[href*="/status/"]')].map((x) => x.getAttribute("href").match(/^\/([A-Za-z0-9_]+)\/status\/(\d+)$/)).find(Boolean); if (!k || seen.has(k[2])) return;
    const g = a.querySelector('[role="group"][aria-label]'), l = g ? g.getAttribute("aria-label") : "", L = a.innerText.split("\n").map((s) => s.trim()).filter(Boolean), h = L.findIndex((s, i) => i < 8 && /^@[A-Za-z0-9_]+$/.test(s));
    if (/(^|\s)(Ad|Promoted|Iklan)(\s|$)/.test(L.slice(0, 8).join(" ")) || /Paid partnership|Parody account/i.test(a.innerText)) return;
    const B = L.slice(h >= 0 ? h + 2 : 2); while (B.length && /^[\d.,]+\s*([KMBkmb]|rb|jt)?$/.test(B[B.length - 1])) B.pop();
    seen.set(k[2], { id: k[2], h: k[1], l: count(l, "likes?|suka|menyukai"), r: count(l, "reposts?|retweets?|posting ulang"), re: count(l, "repl(?:y|ies)|balasan"), x: B.join(" ").replace(/https?:\/\/\S+/g, "").replace(/[=&?%#|~]/g, " ").replace(/\s+/g, " ").trim() }); });
  grab(); for (let i = 0; i < n; i++) { window.scrollBy(0, Math.round(innerHeight * 0.85)); await new Promise((r) => setTimeout(r, 1400)); grab(); } window.scrollTo(0, 0); return [...seen.values()];
};
window.__mulai = (since, until) => {
  window.__R = new Map(); window.__i = 0; window.__ok = false; window.__H = null; const lo = (BigInt(Date.parse(since + "T00:00:00+07:00")) - 1288834974657n) << 22n, s0 = new Date(Date.parse(since) - 864e5).toISOString().slice(0, 10);
  (async () => { for (const [k, q, f] of window.__q) { try { history.pushState({}, "", "/search?q=" + encodeURIComponent(q + " min_faves:" + f + " since:" + s0 + " until:" + until) + "&src=typed_query&f=top"); window.dispatchEvent(new PopStateEvent("popstate")); await new Promise((r) => setTimeout(r, 3500));
    (await window.__xe(4)).filter((t) => BigInt(t.id) >= lo && t.x.length > 25 && !window.__R.has(t.id)).sort((a, b) => b.l + b.r + b.re - a.l - a.r - a.re).slice(0, 14).forEach((t) => window.__R.set(t.id, { ...t, k })); } catch (e) { /* pencarian berikutnya */ } window.__i++; } window.__ok = true; })();
  return "berjalan";
};
window.__pg = () => { if (window.__H && window.__ok) return window.__H; const P = [""]; [...window.__R.values()].forEach((t) => { const s = [t.k, t.id, t.h, t.l, t.r, t.re, t.x.slice(0, 170)].join("~") + "\n"; if (P[P.length - 1].length + s.length > 980) P.push(""); P[P.length - 1] += s; }); if (window.__ok) window.__H = P; return P; };
window.__cek = () => (window.__ok ? "selesai kandidat " + window.__R.size + " halaman " + window.__pg().length : window.__i + "/" + window.__q.length + " kandidat " + window.__R.size);
window.__hal = (n) => window.__pg()[n] || "habis";
window.__baca = (ids) => ids.map((i) => { const t = window.__R.get(i); return t ? i.slice(-8) + "~" + t.x.slice(0, 450) : i + " tidak ada"; }).join("\n");
"siap"
