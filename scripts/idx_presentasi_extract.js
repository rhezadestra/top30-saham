// Dijalankan di tab idx.co.id (Claude in Chrome). Menarik pengumuman "public expose" IDX sejak dateFrom (YYYYMMDD)
// lalu mencetak baris ringkas untuk scripts/presentasi_merge.py.
// Pakai: const run = (0, eval)('(' + code + ')'); const out = await run('20261210');
async function (dateFrom) {
  const pad = (n) => String(n).padStart(2, "0"), d = new Date(Date.now() + 7 * 3600e3);
  const dateTo = "" + d.getUTCFullYear() + pad(d.getUTCMonth() + 1) + pad(d.getUTCDate());
  const B = "https://www.idx.co.id/StaticData/NewsAndAnnouncement/ANNOUNCEMENTSTOCK/From_EREP/";
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const seen = new Set(), lines = [];
  let idx = 0, total = null, tries = 0;
  while (total === null || idx < total) {
    const u = "https://www.idx.co.id/primary/ListedCompany/GetAnnouncement?kodeEmiten=&emitenType=s&indexFrom=" + (idx / 100) + "&pageSize=100&dateFrom=" + dateFrom + "&dateTo=" + dateTo + "&lang=id&keyword=" + encodeURIComponent("public expose");
    const r = await fetch(u);
    if (r.status !== 200) { if (++tries > 6) return "ERROR status " + r.status; await sleep(60000); continue; }
    tries = 0;
    const j = await r.json(); total = j.ResultCount || 0;
    for (const x of j.Replies || []) {
      const q = x.pengumuman, t = String(q.JudulPengumuman || "").replace(/\s+/g, " ").trim();
      const kind = /Materi Public Expose/i.test(t) ? "M" : /Laporan Hasil Public Expose/i.test(t) ? "L" : "";
      if (!kind || seen.has(q.Id2)) continue; seen.add(q.Id2);
      const pdf = (x.attachments || []).filter((a) => /\.pdf$/i.test(a.FullSavePath || ""));
      if (!pdf.length) continue;
      const lamp = (a) => /_lamp\d+\.pdf$/i.test(a.OriginalFilename || "");
      const main = pdf.filter((a) => !lamp(a)).map((a) => a.FullSavePath.replace(B, ""));
      const lm = pdf.filter(lamp).sort((a, b) => (a.OriginalFilename || "").localeCompare(b.OriginalFilename || "", undefined, { numeric: true })).map((a) => a.FullSavePath.replace(B, ""));
      lines.push([kind, q.Kode_Emiten.trim(), q.TglPengumuman.slice(0, 10), (/Insidentil/i.test(t) ? "I" : "T") + (/KOREKSI/i.test(t) ? 1 : 0), main.join(" "), lm.join(" ")].join("|"));
    }
    idx += 100;
    if (!(j.Replies || []).length) break;
    await sleep(4000);
  }
  return "HDR|" + lines.length + "|" + dateFrom + "|" + dateTo + "\n" + lines.join("\n") + "\nEND";
}
