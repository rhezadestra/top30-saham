# Bangunan 3D emiten di Dunia Riset

Setiap laporan BARU atau PERBARUI juga membuat satu bangunan 3D untuk emitennya. Tidak perlu membuat skrip:
cukup tulis resep kecil, perakitnya yang membangun. Tidak perlu panggilan web tambahan.

## Langkah (setelah isi laporan lulus riset_mutu.py)
1. Lewati langkah ini bila sudah ada `scripts/dunia/situs/s_<kode>.py` (model buatan tangan).
2. Tulis `data/dunia/resep/KODE.json` berdasarkan bisnis yang DITEMUKAN di laporan (segmen dan asetnya), bukan dugaan.
3. `pip install --break-system-packages numpy opencv-python-headless` bila belum ada, lalu
   `python3 scripts/dunia/situs/rakit.py KODE` (±30 detik; butuh gcc).
4. Bila gagal, perbaiki RESEP saja. Bila tetap gagal, kirim laporan tanpa bangunan (hapus resep itu) dan sebutkan di penutup.

## Resep
```json
{"kode":"XXXX",
 "unsur":[{"jenis":"toko","warna":"#d0202a","alasan":"segmen ritel, porsi terbesar pendapatan"},
          {"jenis":"gudang_logistik","alasan":"pusat distribusi"},
          {"jenis":"kantor_pusat","alasan":"kantor"}],
 "tambang":null,
 "pelabuhan":null}
```
- `unsur`: 1–6 blok, urut dari yang paling penting bagi pendapatan (3–5 biasanya pas; blok yang sama boleh dipakai dua kali).
  `warna` opsional (`#rrggbb`, warna pengenal perusahaan bila diketahui).
- `tambang`: isi bila perusahaan menambang sendiri (menambah lubang tambang berjenjang dengan alat bergerak):
  `batubara`, `nikel`, `emas`, `tembaga`, `batu`. Selain itu `null`.
- `pelabuhan`: isi bila punya dermaga atau armada laut (menambah teluk, dermaga, kapal):
  `tanker`, `tongkang`, `petikemas`, `curah`, `psv` (kapal lepas pantai). Selain itu `null`.

## Pilihan `jenis`
| jenis | Isi | Dipakai untuk |
| --- | --- | --- |
| kantor_pusat | dua menara kantor, lobi, parkir | induk, jasa, teknologi |
| gedung_tinggi | tiga menara dan podium | apartemen, perkantoran sewa, superblok |
| bank | gedung bank berpilar | bank, multifinance, asuransi, sekuritas |
| pabrik | pabrik, silo, palet, truk | manufaktur, makanan, minuman, farmasi, otomotif |
| gudang_logistik | dua gudang, dok muat, peti kemas | distribusi, pergudangan |
| armada | pool bus dan truk | transportasi, logistik darat, rental |
| toko | pertokoan dan parkir | ritel |
| rumah_sakit | rumah sakit dengan helipad | kesehatan |
| perumahan | klaster rumah | properti tapak |
| lahan | kavling kosong berpatok | cadangan lahan, kawasan industri |
| konstruksi | gedung setengah jadi, derek | konstruksi, proyek berjalan |
| jalan_tol | jalan layang dan simpang | jalan tol, infrastruktur |
| menara | menara BTS dan pusat data | telekomunikasi, menara, internet |
| tangki | tangki timbun dan pipa | minyak, gas, kimia, curah cair |
| spbu | pom bensin | ritel BBM |
| smelter | tanur putar, cerobong, tumpukan bijih | pengolahan logam |
| semen | silo, menara pemanas awal, tanur | semen, bahan bangunan |
| pltu | pembangkit, cerobong, gardu | listrik |
| surya | panel surya | energi terbarukan |
| kebun | sawit dan pabrik CPO | perkebunan |
| peternakan | kandang dan silo pakan | unggas, ternak, akuakultur |
| alat_berat | yard alat berat dan bengkel | kontraktor tambang, penjualan alat berat |
