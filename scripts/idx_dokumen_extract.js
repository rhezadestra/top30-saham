// Dijalankan di tab idx.co.id (Claude in Chrome). Mengambil semua keterbukaan informasi 12 bulan, laporan keuangan, dan laporan tahunan
// untuk satu atau beberapa kode, lalu mencetak baris ringkas (dipisah tab) untuk scripts/dokumen_merge.py. Hanya judul, tanggal, dan tautan.
// Pakai: const run = (0, eval)('(' + code + ')'); const out = await run(['AKRA']);
async function (codes) {
  const pad = (n) => String(n).padStart(2, "0"), d = new Date(Date.now() + 7 * 3600e3), Y = d.getUTCFullYear(), md = pad(d.getUTCMonth() + 1) + pad(d.getUTCDate());
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), want = new Set(codes), one = codes.length === 1, lines = [], seen = new Set();
  const P = "/Portals/0/StaticData/ListedCompanies/Corporate_Actions/New_Info_JSX/Jenis_Informasi/", API = "https://www.idx.co.id/primary/ListedCompany/", B = "/ANNOUNCEMENTSTOCK/From_EREP/", clean = (s) => String(s || "").replace(/\s+/g, " ").trim();
  async function get(u) {
    for (let t = 0; t < 7; t++) {
      const r = await fetch(API + u);
      if (r.status === 200) { const j = await r.json(); await sleep(one ? 700 : 3000); return j; }
      await sleep(r.status === 429 ? 60000 : 10000);
    }
    throw new Error("IDX tidak menjawab: " + u.split("?")[0]);
  }
  try {
    for (const k of codes) {
      let i = 0, tot = null;
      while (tot === null || i < tot) {
        const j = await get("GetAnnouncement?kodeEmiten=" + k + "&emitenType=s&indexFrom=" + i / 100 + "&pageSize=100&dateFrom=" + (Y - 1) + md + "&dateTo=" + Y + md + "&lang=id&keyword=");
        tot = j.ResultCount || 0; i += 100;
        for (const x of j.Replies || []) {
          const q = x.pengumuman; if (clean(q.Kode_Emiten) !== k || seen.has(q.Id2)) continue; seen.add(q.Id2);
          const at = (x.attachments || []).filter((a) => /\.pdf$/i.test(a.FullSavePath || "") && a.FullSavePath.includes(B)), lamp = (a) => /_lamp\d+\.pdf$/i.test(a.OriginalFilename || "");
          const p = (a) => encodeURI(decodeURI(a.FullSavePath.split(B)[1]));
          const lm = at.filter(lamp).sort((a, b) => a.OriginalFilename.localeCompare(b.OriginalFilename, undefined, { numeric: true }));
          lines.push(["A", k, String(q.TglPengumuman).slice(0, 10), clean(q.JudulPengumuman), at.filter((a) => !lamp(a)).map(p).join(" "), lm.map(p).join(" ")].join("\t"));
        }
        if (!(j.Replies || []).length) break;
      }
    }
    const jobs = [];
    for (const y of [Y, Y - 1, Y - 2]) for (const p of ["tw1", "tw2", "tw3", "audit"]) jobs.push(["rdf", y, p]);
    jobs.push(["rdf", Y - 3, "audit"]); for (const y of [Y, Y - 1, Y - 2, Y - 3]) jobs.push(["rda", y, "audit"]);
    for (const [ty, y, p] of jobs) {
      const j = await get("GetFinancialReport?indexFrom=1&pageSize=" + (one ? 20 : 1500) + "&year=" + y + "&reportType=" + ty + "&EmitenType=s&periode=" + p + "&kodeEmiten=" + (one ? codes[0] : "") + "&SortColumn=KodeEmiten&SortOrder=asc");
      for (const x of j.Results || []) {
        const k = clean(x.KodeEmiten); if (!want.has(k)) continue;
        const g = {};
        for (const a of x.Attachments || []) {
          if (!/\.(pdf|xlsx)$/i.test(a.File_Name || "") || !String(a.File_Path || "").startsWith(P)) continue;
          const u = encodeURI(a.File_Path.slice(P.length)), i = u.lastIndexOf("/") + 1; (g[u.slice(0, i)] = g[u.slice(0, i)] || []).push(u.slice(i) + ":" + (a.File_Size || 0));
        }
        for (const dir in g) lines.push([ty === "rdf" ? "F" : "R", k, y, p, String(x.File_Modified || (x.Attachments[0] || {}).File_Modified || "").slice(0, 10), dir, g[dir].join(" ")].join("\t"));
      }
    }
  } catch (e) { return "ERROR " + e.message; }
  return ["HDR", lines.length, codes.join(" "), Y + "-" + md.slice(0, 2) + "-" + md.slice(2)].join("\t") + "\n" + lines.join("\n") + "\nEND";
}
