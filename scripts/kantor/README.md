# Sumber model Market Office

Skrip pembuat berkas di `data/kantor/` (gedung.json, orang.json, tekstur webp). Mesin 3D-nya ada di `claude/proto.html` di antara `MO3D-START` dan `MO3D-END`.

Urutan (Python 3.13 dengan `bpy`, `numpy`, `scipy`, `Pillow`, `pyoidn`; jalur kerja di skrip: `/home/claude/mk`):

1. `tex.py`: tekstur kayu, beton, marmer, kain, karpet.
2. `build.py 96 2048`: menyusun kantor (`office.py`) dan memanggang cahaya malam, langit siang, dan pantulan matahari (±18 menit). Lalu `lmproc.py` untuk menghaluskan peta cahaya.
   Sesudahnya `surya.py`: memanggang ulang pantulan matahari saja, dengan dua arah (pagi dari kanan, sore dari kiri), lalu `lmproc.py` lagi.
3. `chars.py`: orang dan klip gerak dari Microsoft Rocketbox (perlu klon sebagian repo itu). `people.py` berisi fungsi impornya.
   `mommy.py` (dipanggil `chars.py`): Mommy berhijab dari Rocketbox Female_Adult_06; wajah, warna kulit, hijab, dan baju diolah di sini. `mommy_pack.py` mengemas ulang orang dan tekstur Mommy saja.
4. `baby/baby.py`: Queen, bayi 1 tahun, dari bentuk dasar MakeHuman (CC0).
5. `robot.py` dan `land.mjs`: robot dan garis pantai bola dunia.
6. `pack.py office people tex`: mengemas semuanya ke `data/kantor/`.

Lisensi model: `data/kantor/LISENSI.json`.
