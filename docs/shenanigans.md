# Shenanigans: ambang dan pemeriksaan

Dua tab di Fundamental. Keduanya daftar hal untuk dicek, bukan vonis.

- **Cek cepat** (semua emiten, tanpa PDF): dari angka TradingView yang diambil robot. Bahan dan ambangnya `data/fundamental/shen.json`, dibuat `scripts/update_shen.py` tiap hari bursa.
- **Shenanigans** (butuh PDF laporan): 12 pemeriksaan dari baris PDF. Piutang, margin kotor, kas vs laba, dan persediaan memakai ambang sektor; sisanya ambang umum karena datanya tidak tersedia untuk semua emiten.

## Ambang sektor
Sektor = sektor resmi BEI (`data/indeks.json`). Kuning = lebih buruk dari 75% pengamatan di sektornya, merah = lebih buruk dari 90%. Butuh minimal 20 pengamatan, dibatasi 0,5 sampai 2 kali ambang umum, dan perubahan kecil tidak pernah ditandai. Kas yang sudah menyamai laba selalu wajar.

## Pemeriksaan cepat
| Kunci | Isi | Umum | Bank | Asuransi | Pembiayaan/sekuritas |
|---|---|---|---|---|---|
| ar, inv | hari penagihan dan hari persediaan vs tahun buku lalu | sektor | – | – | – |
| gpm | kenaikan margin kotor 12 bulan (poin) | sektor | – | – | – |
| oth | porsi laba di luar usaha | sektor | – | – | – |
| kw | porsi kuartal terbaik dari laba 12 bulan | sektor | 50/75% | 50/75% | 50/75% |
| cfo | kas operasi ÷ laba | sektor | – | <0 / <−1 | – |
| cad | porsi cadangan turun saat laba naik (poin) | – | 5/10 | – | – |
| lp | kelipatan laba ÷ kelipatan pendapatan | – | 1,5/2,5 | 1,5/2,5 | 1,5/2,5 |
| ast | pertumbuhan aset setahun | – | 25/50% | 25/50% | 25/50% |
| ekw | modal sendiri ÷ total aset | – | <10/<7% | <20/<10% | <15/<10% |
| gw, div | goodwill ÷ aset; dividen ÷ laba | 10/25%; 100/150% | div | div | div |

Ambang khusus bank, asuransi, dan pembiayaan adalah usulan aplikasi, bukan standar resmi. NPL, LAR, KPMM, dan RBC tidak tersedia di sumber ini, jadi pengguna diarahkan ke laporan resmi. Dividen 0 di sumber dianggap tidak ada data.
