# Infografis laporan riset

Setiap laporan di `data/riset/<ID>.json` punya kunci `"infografis"`: daftar grafik yang tampil di antara tulisan, sama di
aplikasi, Word, dan PDF. Perendernya satu (blok `/*RINFO*/` di `claude/proto.html`); JSON hanya berisi data, tanpa SVG atau HTML.

## Otomatis (tidak perlu ditulis)
`python3 scripts/riset_export.py <ID>` menurunkan grafik ini dari tabel laporan, menyimpannya ke JSON (`"auto": true`), lalu
membuat PDF: skor dan angka kunci, kinerja vs pembanding, tanda bahaya, moat, valuasi vs pesaing, garis waktu katalis,
skor manajemen, checklist pemula, pemegang saham, porsi sebelum → sesudah, dan status matriks tesis. Supaya terbaca:
- Pakai judul kolom baku: `Metrik | Terbaru | Pembanding | Perubahan | Kenapa penting`; `Kekhawatiran | Keparahan`; `Skor`;
  `Katalis | Waktu | ... | Keyakinan`; `Pemegang | Jumlah saham | % | Tanggal data`; `Sebelum → sesudah` berisi `27,52% → 31,52%`.
- Satu sel satu angka utama di depan, satuan jelas (`US$203,86 jt (9M 2026) [2]`), format angka Indonesia. Waktu memuat bulan dan tahun.
- Data yang tidak ada tetap ditulis "data tidak ditemukan"; grafik menandainya "tidak tersedia" atau tidak menggambarnya.

## Ditulis penulis laporan (WAJIB minimal `alur`, tanpa kunci `auto`)
Tulis di `"infografis"` SEBELUM menjalankan `riset_export.py`. Semua angka harus sudah ada di isi laporan.
```json
[
 {"id": "alur", "sec": "laporan", "di": "Profil bisnis", "jenis": "alur", "judul": "Cara RAJA menghasilkan uang",
  "kolom": [{"judul": "Aset dan modal", "item": [{"n": "Pipa dan kompresor gas", "t": "keterangan pendek"}]},
            {"judul": "Kegiatan usaha", "item": [{"n": "..."}]}, {"judul": "Pembeli dan pendapatan", "item": [{"n": "...", "t": "..."}]}],
  "catatan": "Diagram disusun dari profil usaha di bagian ini.", "sumber": [2, 8]},
 {"id": "tren", "sec": "kinerja", "di": "", "jenis": "tren", "judul": "Pendapatan dan laba lima tahun",
  "label": ["2022", "2023", "2024", "2025", "9M 2026"], "seri": [{"n": "Pendapatan", "v": [1.5, 2.0], "t": ["Rp1,5 T", "Rp2,0 T"]}], "catatan": "", "sumber": [1]},
 {"id": "segmen", "sec": "laporan", "di": "", "jenis": "porsi", "judul": "Pendapatan per segmen (9M 2026)",
  "rows": [{"n": "Batu bara", "v": 70.33, "t": "70,33%"}], "catatan": "", "sumber": [2]}
]
```
- `alur`: 3 kolom, tiap kolom 1–4 item; `n` maks ±35 karakter, `t` maks ±60 karakter.
- `tren`: bila data 3–5 tahun atau beberapa kuartal ditemukan. Tulis dulu angkanya di isi laporan beserta sumbernya. Jumlah `label`, `v`, `t` sama; `v` = angka di `t`; satu satuan per seri.
- `porsi`: bila porsi segmen, pelanggan, atau wilayah tersedia. Jangan memakai data yang tidak ditemukan.
- `sec` = id bagian; `di` = subjudul `###` persis (kosong = awal bagian). Grafik muncul tepat sebelum tabel di bawah subjudul itu.
- Mode PERBARUI: tulis ulang `alur`, `tren`, dan `porsi` dari data terbaru; grafik otomatis disegarkan sendiri.

## Pemeriksaan
`python3 scripts/riset_infografis.py derive <ID>` harus mencetak OK. Setiap angka di grafik dicocokkan dengan isi laporan; yang
tidak ada di laporan ditolak dan grafiknya tidak dipasang. Hasil hitungan diberi `"asm": 1`. Sertakan `.json` dan `.pdf` saat commit.

## Grafik otomatis dari data keuangan (24 Des 2026)
`tahunan`, `kuartalan`, `margin` (bagian `angka`), `harga`, `pe`, `mutu` (bagian `harapan`) diambil dari data/riset_angka.json dan
data/riset_harga.json; `sens` dari tabel kepekaan 13.3. Jangan ditulis tangan. Isi `"pembanding"` supaya pesaing diberi nama di peta mutu.
