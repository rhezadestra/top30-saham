# Indonesia Macro Fear & Greed: spesifikasi dan tugas Senin/Kamis

Metode ini menggantikan "IDX Fear & Greed" (11 indikator) sejak 28 Des 2026, atas keputusan pengguna: indeks dilihat dari kacamata **makro**, karena arus dana asing global dan Indonesia saling terikat. Edisi lama tersimpan di `data/fng/lama.json`.

Bobot global/dana asing/Indonesia diubah dari 35/30/35 menjadi 30/40/30 pada 30 Des 2026 atas keputusan pengguna (skor saat itu 35 menjadi 40). Hari yang sama diubah lagi menjadi 40/20/40 (skor 40 menjadi 35).

Skor 0–100: 0–19 Ketakutan Ekstrem, 20–39 Takut, 40–59 Netral, 60–79 Serakah, 80–100 Serakah Ekstrem.

## Aturan data (wajib)
- Hanya data nyata dari sumber gratis yang dibuka atau muncul di hasil pencarian. Dilarang data contoh, perkiraan, atau angka dari ingatan.
- Angka yang tidak ditemukan dibiarkan memakai titik lama; jangan menebak. Indikator yang datanya terlalu tua keluar sendiri dari rata-rata.
- Tidak ada rekomendasi beli atau jual.

## Rantai tiga tahap dan bobot
| Tahap | Kunci | Indikator | Bobot | Sumber | Pengisi |
|---|---|---|---|---|---|
| Global 40% | ust | Yield US Treasury 10 tahun | 9 | Yahoo ^TNX | robot |
| | dxy | Indeks dolar | 11 | Yahoo DX-Y.NYB | robot |
| | vix | VIX | 8 | Yahoo ^VIX | robot |
| | hy | Spread obligasi berisiko AS | 5 | FRED BAMLH0A0HYM2 | robot |
| | iif | Arus dana ke negara berkembang | 7 | IIF Capital Flows Tracker (bulanan) | Claude |
| Dana asing 20% | sbn | Kepemilikan asing di SBN, perubahan ±1 bulan | 8 | PDF harian DJPPR | robot |
| | srbi | SRBI nonresiden, perubahan ±1 bulan | 5 | bi.go.id Indikator | robot |
| | saham | Net asing saham, ±1 bulan | 7 | siaran pers mingguan BEI | Claude |
| Indonesia 40% | cds | CDS 5 tahun | 11 | Investing.com, riset sekuritas | Claude |
| | spread | Yield SBN 10 tahun dikurangi US Treasury 10 tahun | 8 | TradingView TVC:ID10Y | robot |
| | rupiah | Rupiah | 11 | JISDOR Bank Indonesia | robot |
| | volrp | Gejolak rupiah 20 hari | 5 | dihitung dari JISDOR | robot |
| | cadev | Cadangan devisa, perubahan 3 bulan | 5 | data/macro_live.json | tugas makro |

Yield SBN tidak dihitung sendiri karena sama dengan US Treasury ditambah spread; menghitungnya lagi membuat bobotnya dobel.
Tampil di "Konteks" tetapi tidak dihitung: The Fed, Brent, batu bara, CPO, nikel, emas, PMI China, kripto, BI-Rate, yield SBN, nilai transaksi IHSG, porsi domestik, bank di SBN, obligasi korporasi.

## Cara menghitung (`scripts/fng_compute.py`)
- **Cara riwayat** (ust, dxy, vix, hy, cds, spread, rupiah): setengah dari posisi terhadap 3 tahun terakhir, setengah dari arah perubahan 3 bulan (VIX 1 bulan). Rupiah memakai jarak ke rata-rata 200 hari. Tinggi dan naik berarti takut. `volrp` hanya memakai posisi.
- **Cara skala** (iif, cadev): garis lurus antar titik patokan di `SK`, nol = 50.
- **Arus asing** (sbn, srbi, saham): 50% total sebulan, 25% arah dua pekan terakhir yang dijadikan laju sebulan, 25% total setahun. Sebulan dan dua pekan memakai skala `SK`; setahun memakai skala yang sama dikali 5. Bagian yang datanya belum ada keluar dan bobotnya dibagi. Dua pekan supaya balik arah cepat terlihat, setahun supaya satu bulan ramai tidak menutupi arah besarnya.
- Total setahun = selisih angka kumulatif yang disambung antartahun. Karena itu **titik penutupan tahun wajib ada**: isi angka terakhir Desember (saham: hari bursa terakhir; SRBI: 31 Des) sebelum menambah titik tahun baru. Titik 2025–2026 sudah diisi 30 Des 2026; jangan dihapus karena dipakai menghitung total setahun sepanjang 2027.
- `arus_r` di hasil = angka untuk tombol 1 bulan / YTD / 1 tahun.
- SRBI hanya memakai angka Bank Indonesia (setelmen neto sejak awal tahun). Angka Kementerian Keuangan memakai cara catat yang berbeda; jangan dicampur.
- Skor dihitung sebagai fungsi tanggal dan hanya memakai data yang sudah terbit pada tanggal itu.
- Garis riwayat panjang memakai 7 indikator pasar (63% bobot) supaya susunannya sama sepanjang waktu.

## Berkas
- `data/fng/harian.json`: milik robot (`.github/workflows/fng.yml`, 17.10 dan 05.40 WIB). Jangan diubah tangan.
- `data/fng/riwayat.json`: riwayat JISDOR harian, CDS dan yield SBN mingguan. Tidak berubah.
- `data/fng/manual.json`: **satu-satunya berkas yang diisi tugas Claude.**
- `data/fng.json`: hasil hitungan. Selalu dari skrip, jangan disunting.

## Tugas Senin dan Kamis (hemat token)
Baca `data/fng/manual.json`, lalu tambahkan titik baru. Kirim pencarian sekaligus dalam satu giliran; paling banyak 10 panggilan web.
1. `saham.p`: `[tanggal akhir pekan bursa, angka kumulatif net asing sejak awal tahun (Rp T, negatif bila jual), url]`. Cari "BEI sepekan <tanggal> investor asing sepanjang <tahun> jual bersih". Pakai angka **kumulatif seluruh pasar dari siaran pers BEI** (bukan "pasar reguler" atau angka RTI/Stockbit). Perbarui juga `saham.url`.
2. `cds.p`: `[tanggal, bps, url]`. Cari "CDS Indonesia 5 tahun" terbaru. Pakai angka dengan tanggal yang jelas.
3. `iif.p`: `["YYYY-MM", US$ miliar, tanggal terbit]`. Hanya bila ada Capital Flows Tracker baru (sekitar minggu pertama tiap bulan). Revisi bulan sebelumnya ikut diperbarui.
4. `konteks`: `rnth` tiap ada siaran pers pekan baru (value, value_en, d, url, `a` = 1 naik / −1 turun / 0). `domestik` dan `obligasi` cukup diperiksa bila kebetulan muncul di hasil pencarian.
5. `peristiwa`: paling banyak 1 tambahan per tugas, hanya kejadian besar yang jelas menggerakkan arus asing (mis. keputusan MSCI, perubahan peringkat utang). Format `{"d","id","en","url"}`, judul maksimal 60 huruf. Keputusan BI-Rate dan The Fed sudah otomatis.
6. `updated`: jam sekarang ISO +07:00.
Lalu `python3 scripts/fng_compute.py`. Bila keluar "GAGAL", perbaiki dan ulangi. Commit `data/fng/manual.json` dan `data/fng.json` saja.
