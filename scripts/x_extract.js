// Dijalankan di tab Claude in Chrome yang sedang membuka hasil pencarian X (tab "Top"):
//   const code = await (await fetch('https://raw.githubusercontent.com/rhezadestra/top30-saham/main/scripts/x_extract.js', { cache: 'no-store' })).text();
//   const run = (0, eval)('(' + code + ')'); const out = await run(8);
// Menggulir halaman beberapa kali, mengumpulkan cuitan yang terlihat (X hanya menaruh sebagian di DOM),
// lalu mengembalikan teks: satu baris per cuitan, kolom dipisah " | ":
//   id | @akun | nama tampilan | suka | repost | balasan | waktu ISO | teks (satu baris)
// Baris pertama "HDR|...", terakhir "END". Tidak mengubah apa pun di X (tanpa klik, suka, atau kirim).
async (maxScrolls) => {
  const num = (s) => {
    if (s == null) return null;
    const m = String(s).replace(/\s/g, "").match(/^([\d.,]+)\s*([KMBkmb]|rb|jt)?$/i);
    if (!m) return null;
    let v = parseFloat(m[1].replace(/\.(?=\d{3}(\D|$))/g, "").replace(",", "."));
    const u = (m[2] || "").toLowerCase();
    if (u === "k" || u === "rb") v *= 1e3; else if (u === "m" || u === "jt") v *= 1e6; else if (u === "b") v *= 1e9;
    return Math.round(v);
  };
  const count = (label, words) => {
    const re = new RegExp("([\\d.,]+\\s*(?:[KMBkmb]|rb|jt)?)\\s+(?:" + words + ")", "i");
    const m = label.match(re);
    return m ? num(m[1]) : 0;
  };
  const seen = new Map();
  const grab = () => {
    document.querySelectorAll('article[data-testid="tweet"]').forEach((a) => {
      const link = [...a.querySelectorAll('a[href*="/status/"]')].find((x) => x.querySelector("time"));
      if (!link) return;
      const m = link.getAttribute("href").match(/^\/([A-Za-z0-9_]+)\/status\/(\d+)/);
      if (!m || seen.has(m[2])) return;
      const grp = a.querySelector('div[role="group"][aria-label]');
      const label = grp ? grp.getAttribute("aria-label") : "";
      const nameBox = a.querySelector('[data-testid="User-Name"]');
      const text = (a.querySelector('[data-testid="tweetText"]') || {}).innerText || "";
      const social = a.querySelector('[data-testid="socialContext"]');
      seen.set(m[2], {
        id: m[2], handle: m[1],
        name: nameBox ? nameBox.innerText.split("\n")[0] : "",
        likes: count(label, "likes?|suka|menyukai"), reposts: count(label, "reposts?|retweets?|posting ulang|repost"), replies: count(label, "repl(?:y|ies)|balasan"),
        time: link.querySelector("time").getAttribute("datetime"),
        text: text.replace(/\s+/g, " ").trim(),
        promoted: !!a.querySelector('[data-testid="placementTracking"]') || (social && /promot|iklan/i.test(social.innerText)),
      });
    });
  };
  grab();
  for (let i = 0; i < (maxScrolls || 8); i++) {
    window.scrollBy(0, Math.round(window.innerHeight * 0.85));
    await new Promise((r) => setTimeout(r, 1400));
    grab();
  }
  window.scrollTo(0, 0);
  const rows = [...seen.values()].filter((t) => !t.promoted);
  return ["HDR|id | akun | nama | suka | repost | balasan | waktu | teks", ...rows.map((t) => [t.id, "@" + t.handle, t.name, t.likes, t.reposts, t.replies, t.time, t.text].join(" | ")), "END"].join("\n");
}
