# Riset format 2

**Tidak dipakai lagi.** Pemilik aplikasi memilih format awal (23 Des 2026). Kode tampilannya ada di commit 1cb508a3.

Baru dipakai untuk RAJA (`RAJA-20261223-0301`). Emiten lain tetap memakai format lama sampai pemilik aplikasi memutuskan.

## Isi wajib
1. Sumber utama: laporan keuangan resmi di BEI (xlsx/PDF), bukan agregator. Berita hanya untuk kejadian.
2. Riwayat 5 tahun dan 8 kuartal: pendapatan, margin, laba inti (tanpa kurs dan keuntungan akuisisi), arus kas, belanja modal, utang, ROE.
3. Kisaran nilai pesimis/dasar/optimis dengan semua masukan berlabel "Asumsi", ditambah pertumbuhan yang dituntut harga sekarang. Bukan target harga, bukan rating.
4. Pesaing dan kebiasaan PER/PBV sendiri memakai harga dari tanggal yang sama.
5. Penggerak laba dan kepekaan per saham.
6. Pilar tesis berstatus dan perkiraan terukur yang dikunci tanggalnya. Saat laporan keuangan baru keluar: isi kolom Hasil apa adanya, termasuk yang meleset; jangan mengubah rentang lama.
7. Kesimpulan satu halaman di depan, tanpa pengulangan. Kesalahan laporan sebelumnya ditulis di bagian Koreksi.

## Kunci JSON tambahan
- `"format": 2`, dan `"tj": true` di tiap section (memakai judul section itu sendiri).
- `"hitung"`: masukan panel harga dan kalkulator (harga, tgl, saham, kurs, laba, pe, sk, rentang, balik, lk, berikut).
- Grafik baru: `nilai` (kisaran vs harga), `sens` (kepekaan), `pita` (riwayat rasio), dan `kol` pada `tren`.
- `data/mcap.json` kunci `lk` (dari `scripts/update_mcap.py`) memberi tahu aplikasi bila ada laporan keuangan baru.

## Memperbarui RAJA
Ubah angka di `scripts/riset_model/raja/m.py`, lalu `python3 scripts/riset_model/raja/tulis.py <ID>` dan `python3 scripts/riset_export.py <ID>`.
