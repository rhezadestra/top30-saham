# Panel saham (muncul saat emiten dicari atau ditekan)

Kode: modul HOME di `claude/proto.html`. Tanpa AI saat dibuka; semua isi dari aturan tetap dan data yang ada.

| Bagian | Sumber | Aturan |
|---|---|---|
| Nilai pasar | harga terakhir × jumlah saham (`fin` di harga_harian.json) | Tidak memakai mcap.json karena harganya tertinggal sehari; mcap.json hanya cadangan |
| Kalimat ringkas | gerak harga 3 hari bursa terakhir, laba kuartal terakhir | Gerak menonjol: ≥5% dan ≥1,2× gerak harian, atau ≥3% dan ≥2× gerak harian |
| Bertepatan dengan berita | stocknews.json | Berita yang hari bursanya sama; media terbanyak dulu; rekap harga, rekomendasi, dan judul yang hanya menceritakan harga dibuang. Selalu ditulis "belum tentu penyebab" |
| Saham lain di kelompoknya | daftar `KL`, bila tidak ada: sektor resmi BEI | Nilai tengah saham ≥Rp1 T pada hari yang sama. "Ikut" bila searah, ≥1% dan ≥25% gerak saham itu, dan ≥60% anggota searah |
| Kepemilikan | beranda.json `own` | Cerita yang sudah diperiksa didahulukan dari selisih angka mentah |
| Bisnis | `fin` di harga_harian.json, dirangkum `scripts/update_harga_harian.py` dari data/fundamental/angka.json | Ikut diunggah rutin bersama harga harian |
| Penggerak bisnis | `KL` dan `ALS`; angka dari macro_live.json dan fng.json | Harian dibanding ±30 hari sebelumnya, bulanan dibanding rilis sebelumnya. Arah umum, bukan ramalan |
| Grafik 2 tahun | harga_mingguan.json (105 pekan, `ihsg`) | Dimuat hanya saat dipilih; 9 pekan terakhir dari harga harian |

Kelompok baru ditambah di `KL`: `[["nama Indonesia", "nama Inggris"], "KODE KODE", "penggerak+ penggerak-"]`.
