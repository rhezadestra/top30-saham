# Beranda: aturan isi (tanpa AI saat dibuka)

Semua isi dipilih kode di `claude/proto.html` (modul HOME, bagian "Beranda") dari data yang sudah ada. Data yang tidak ada tidak ditampilkan.

| Bagian | Sumber | Aturan |
|---|---|---|
| Yang penting hari ini | live.json, harga, agenda, fng.json, beranda.json | Paling banyak 5 poin, diurutkan nilai: IHSG ≥2% (110), berita teratas (100), gerak harga watchlist (92), cum date hari ini/besok (90), rupiah rekor (86), agenda watchlist (87), Fear & Greed pindah zona (80), rilis data besar (78), komoditas ≥3% atau yield ≥10 bps (72), pemegang saham harian (68), dokumen IDX ≤3 hari (62), berita lain yang sudah punya ringkasan (60–50) |
| Gerak harga yang perlu dilihat | harga_harian.json, harga.json | ≥5% dan ≥1,2× gerak hariannya, atau ≥3% dan ≥2× gerak hariannya |
| Watchlist | semua di atas | Nilai: gerak harga 40–70, jadwal ≤7 hari 18–32, pemegang berubah 10–22, dokumen IDX ≤7 hari 18, berita baru 16–28. Berita gerak harga, rekap indeks, dan artikel lama yang tertanggal baru dibuang (`RK`, `basi`) |
| Strip pasar | fng.json `pasar` (JISDOR, SBN), macro_live.json (komoditas) | Titik terakhir dibanding titik sebelumnya, tanggal ditulis |
| Sejak kunjungan terakhir | waktu pembaruan tiap data | Jeda >30 menit = kunjungan baru; disimpan di browser (`destranomic.hmSeen`) |
| Jadwal 7 hari | live.json `agenda`, kalender makro, agenda Fear & Greed, riset | Digabung per hari; MSCI terdekat ditulis walau lebih dari 7 hari |

`data/beranda.json` dibuat `scripts/beranda_data.js` (ringkas dari `data/ksei/` dan `data/dokumen/`). Dijalankan tugas kepemilikan dan dokumen, dan oleh `.github/workflows/beranda.yml` sebagai cadangan.
