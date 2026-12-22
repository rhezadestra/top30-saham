// Pengumpul cuitan untuk Orbit Pasar. TEMPEL isi berkas ini apa adanya sebagai teks javascript_tool di tab X
// (X memblokir fetch ke luar dan eval, jadi tidak bisa dimuat dari GitHub). Mendefinisikan:
//   window.__xe(n)  menggulir n kali dan mengumpulkan cuitan yang tampil -> teks "HDR|...", satu baris per cuitan, "END"
//   window.__go(q, n)  pindah ke pencarian "Top" untuk kueri q tanpa memuat ulang halaman (SPA), lalu __xe(n)
// Kolom per baris, dipisah " | ": id | @akun | nama | suka | repost | balasan | waktu ISO (dari ID) | teks.
// Hanya membaca halaman: tidak ada klik, suka, atau kirim.
window.__xe = async (maxScrolls) => {
  const num = (s) => { if (s == null) return null; const m = String(s).replace(/\s/g, "").match(/^([\d.,]+)\s*([KMBkmb]|rb|jt)?$/i); if (!m) return null; let v = parseFloat(m[1].replace(/\.(?=\d{3}(\D|$))/g, "").replace(",", ".")); const u = (m[2] || "").toLowerCase(); if (u === "k" || u === "rb") v *= 1e3; else if (u === "m" || u === "jt") v *= 1e6; else if (u === "b") v *= 1e9; return Math.round(v); };
  const count = (label, words) => { const re = new RegExp("([\\d.,]+\\s*(?:[KMBkmb]|rb|jt)?)\\s+(?:" + words + ")", "i"); const m = label.match(re); return m ? num(m[1]) : 0; };
  const iso = (id) => new Date(Number((BigInt(id) >> 22n) + 1288834974657n)).toISOString();
  const seen = new Map();
  const grab = () => { document.querySelectorAll("article").forEach((a) => {
    const link = [...a.querySelectorAll('a[href*="/status/"]')].find((x) => /^\/[A-Za-z0-9_]+\/status\/\d+$/.test(x.getAttribute("href")));
    if (!link) return;
    const m = link.getAttribute("href").match(/^\/([A-Za-z0-9_]+)\/status\/(\d+)$/); if (!m || seen.has(m[2])) return;
    const grp = a.querySelector('[role="group"][aria-label]'); const label = grp ? grp.getAttribute("aria-label") : "";
    const lines = a.innerText.split("\n").map((s) => s.trim()).filter(Boolean);
    const hi = lines.findIndex((s, i) => i < 8 && /^@[A-Za-z0-9_]+$/.test(s));
    const head = lines.slice(0, 8).join(" ");
    const promoted = /(^|\s)(Ad|Promoted|Iklan)(\s|$)/.test(head);
    let body = lines.slice(hi >= 0 ? hi + 2 : 2);
    while (body.length && /^[\d.,]+\s*([KMBkmb]|rb|jt)?$/.test(body[body.length - 1])) body.pop();
    seen.set(m[2], { id: m[2], handle: m[1], name: (lines[0] || "").replace(/\|/g, "/"), likes: count(label, "likes?|suka|menyukai"), reposts: count(label, "reposts?|retweets?|posting ulang|repost"), replies: count(label, "repl(?:y|ies)|balasan"), time: iso(m[2]), text: body.join(" ").replace(/\|/g, "/").replace(/\s+/g, " ").trim(), promoted }); }); };
  grab();
  for (let i = 0; i < (maxScrolls || 8); i++) { window.scrollBy(0, Math.round(window.innerHeight * 0.85)); await new Promise((r) => setTimeout(r, 1400)); grab(); }
  window.scrollTo(0, 0);
  const rows = [...seen.values()].filter((t) => !t.promoted);
  return ["HDR|id | akun | nama | suka | repost | balasan | waktu | teks", ...rows.map((t) => [t.id, "@" + t.handle, t.name, t.likes, t.reposts, t.replies, t.time, t.text].join(" | ")), "END"].join("\n");
};
window.__go = async (q, n) => { history.pushState({}, "", "/search?q=" + encodeURIComponent(q) + "&src=typed_query&f=top"); window.dispatchEvent(new PopStateEvent("popstate")); await new Promise((r) => setTimeout(r, 3500)); return await window.__xe(n); };
// Pembantu penyaringan dan tampilan: urut interaksi, buang di luar jendela waktu, bersihkan teks untuk dibaca.
// Keluaran javascript_tool dipotong di ±1000 karakter dan teks berisi tautan atau tanda = & ? % # bisa diblokir,
// jadi tampilkan beberapa baris per panggilan lewat window.__show.
window.__cl = (s) => s.replace(/https?:\/\/\S+/g, "").replace(/[=&?%#]/g, " ");
window.__run = async (q, n, fromIso) => { const o = await window.__go(q, n); const rows = o.split("\n").slice(1, -1).map((l) => l.split(" | ")).map((p) => ({ id: p[0], h: p[1], nm: p[2], l: +p[3], r: +p[4], re: +p[5], t: p[6], x: p.slice(7).join(" | ") })).filter((r) => r.t >= fromIso); rows.sort((a, b) => (b.l + b.r + b.re) - (a.l + a.r + a.re)); return rows; };
window.__show = (rows, a, b, w) => rows.slice(a, b).map((r, i) => [a + i, r.id, r.h.slice(1), r.l, r.r, r.re, window.__cl(r.x).slice(0, w)].join("~")).join("\n");
'ok'
