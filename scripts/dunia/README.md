# Pembuat aset Dunia Riset

Isi `data/dunia/` dibuat oleh skrip di folder ini. Kode penggambarnya ada di `claude/proto.html`, di antara `RW3-START` dan `RW3-END`.

Sumber foto (CC0) ditarik dari salinan Poly Haven dan ambientCG di GitHub memakai `cl.sh` dan `ambil.sh`; daftarnya di `data/dunia/LISENSI.json`.

| Hasil | Skrip |
| --- | --- |
| `pohon_*.webp` | `pohon.py`, `tropis.py`, `pbake.py` (Blender), lalu `atlas.py` |
| `langit.webp`, `awan.webp` | `langit.py`, `awan.py` |
| `bahan*.webp`, `fasad*.webp` | `bahan.py`, `fasad.py` |
| `medan*.json`, `tanah*.webp`, `rinci*.webp` | `medan/`: `dasar.mjs`, `bentuk.py`, `jadi.py`, `pulau.py`, `hutan.py`, `ao.c`, `warna.py`, `simpanw.py`, `kemas_medan.py`, `rinci.py` |
| `kit.json` | `situs/kitlib.py` (kendaraan, kapal, rumah) |
| `gedung.json` | `situs/gedung.py` (gedung kota) |
| `k_<KODE>.json`, `k_<KODE>.webp` | `situs/s_<kode>.py`, satu berkas per emiten |
| `k_U_*.json`, `k_U_*.webp` | `situs/umum.py`, dipakai emiten yang belum punya model khusus |
| semua `*_k.webp` milik situs | `kecil.py` |

Matahari dipanggang ke pohon dari arah (-0,70; 0,62; 0,24). Arah itu harus sama dengan `sd0` di kode penggambar.

Menambah emiten: buat `situs/s_<kode>.py`, jalankan, lalu tambahkan kodenya ke `MODEL` di RW3.
