# Cover riset (halaman 1 laporan)

**Laporan `"format": 2` (mis. RAJA 23 Des 2026):** jangan ditulis ulang dengan template lama. Baca `docs/riset_format2.md`.

**WAJIB juga: infografis.** Setelah cover, baca `docs/riset_infografis.md` dan tulis kunci `"infografis"` di JSON yang sama
(minimal diagram `alur`; `tren` dan `porsi` bila datanya ada) sebelum menjalankan `riset_export.py`. Grafik lain dibuat otomatis
dari tabel laporan.

**Urutan:** tambahkan entri laporan ke `data/riset/index.json` SEBELUM menjalankan `riset_export.py`. Skrip itu mengisi kunci `ix`
(skor, status tesis, angka kunci, agenda) di entri tersebut untuk peta dan tabel halaman Research. Bila entri ditulis belakangan,
jalankan `python3 scripts/riset_ix.py` sesudahnya. Jangan mengisi `ix` dengan tangan.

Setiap laporan di data/riset/<ID>.json punya kunci `"cover"` berisi JSON di bawah. Aplikasi (claude/proto.html) dan
PDF (scripts/riset_export.py → scripts/riset_cover.py) merender cover dari JSON ini memakai template dan ilustrasi yang
sama (blok `/*RCOVER*/` di proto.html). Jangan menulis HTML di JSON.

## Skema
```json
{
  "tanggal": "huruf kapital, mis. 3 DESEMBER 2026",
  "ticker": "WIFI", "nama_emiten": "PT ... Tbk", "sektor": "Telekomunikasi",
  "judul_tesis": "maks 50 karakter",
  "harga": {"nilai": "Rp915", "tanggal": "2 Des 2026", "catatan": "−78% dari puncak Rp4.250"},
  "valuasi": {"pe": "±7,7x", "pbv": "±0,64x", "margin_ebitda": "58,6% (9M26)"},
  "skor": {"red_flag": "7", "manajemen": "2,6", "orang_dalam": "2"},
  "ringkasan": [{"label": "Kinerja", "isi": "maks 150 karakter"}, ...],
  "kpi": [{"label": "", "nilai": "", "catatan": ""}, ...],
  "ilustrasi": "opsional: internet | telko | batubara | tambang | nikel | offshore | kawasan | konstruksi | energi | bank | konsumer | properti | umum"
}
```
- `ringkasan`: tepat 6 butir dengan label berurutan: Kinerja, Pendorong, Risiko, Utang, Kepemilikan, Perlu dicek.
- `kpi`: tepat 4 butir, angka paling relevan untuk emiten itu (nilai pendek, mis. "Rp2,96 T").
- `skor` sama dengan `skor` laporan (redflag, manajemen, orangdalam), desimal pakai koma.
- Ilustrasi mengikuti bisnis perusahaan, bukan sektor luas. Dipilih otomatis dari kata kunci `sektor`; isi `ilustrasi` bila teks sektornya tidak menyebut bisnis intinya (mis. "Energi & Pertambangan" untuk produsen batu bara → `batubara`; "Telekomunikasi" untuk penyedia internet → `internet`).
- Gambar: internet = serat optik + router Wi-Fi; batubara = tambang terbuka + ban berjalan + tongkang; tambang = ekskavator + dump truck (kontraktor); nikel = pabrik + kotak Ni + baterai; offshore = kapal + anjungan; kawasan = pabrik + kontainer; konstruksi = derek menara + rangka gedung.

## Aturan isi
- Semua angka berasal dari isi laporan yang bersumber (bagian 1–11, takeaways). Jangan mengarang. Bila tidak ada, tulis "n/a".
- Valuasi/angka yang merupakan hitungan atau asumsi sendiri diberi "(asumsi)" atau "±"; P/E dan P/BV sudah berlabel "(asumsi)" di template. Estimasi broker tulis periodenya (mis. "5,4x FY26F").
- Jangan menulis sebab-akibat yang tidak didukung sumber. Tanpa rating beli/jual dan tanpa target harga.
- Teks yang melewati batas diringkas ulang (kalimat utuh), bukan dipotong.

## Validasi
`python3 scripts/riset_cover.py check <ID>` harus mencetak OK. `python3 scripts/riset_export.py <ID>` otomatis menaruh cover
sebagai halaman 1 PDF (butuh Playwright + Chromium; bila tidak ada: `pip install --break-system-packages playwright && python3 -m playwright install chromium`;
bila tetap gagal, PDF dibuat tanpa cover dan catat di laporan akhir).
