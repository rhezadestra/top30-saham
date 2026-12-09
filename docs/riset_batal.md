# Pembatalan riset

Tombol **Cancel research** di Research History mengirim sinyal ke tugas "Destranomic – buat riset saham".
Sesi yang sedang berjalan tidak bisa dimatikan dari luar, jadi pembatalan bersifat kooperatif.

- Tombol "Buat riset" mengirim pesan `KODE: XXXX #<token>`; token = waktu klik (ms), unik per run.
- Tombol Cancel mengirim `BATAL: XXXX #<token>` (sesi baru yang singkat). Sesi itu hanya menulis penanda
  `data/riset/batal/XXXX-<token>.json` (`{"kode","token","at"}`), commit, push. Tidak memasang artifact.
- Sesi riset yang berjalan memeriksa penanda itu (`git fetch --depth=1 origin main`, lalu
  `git cat-file -e FETCH_HEAD:data/riset/batal/XXXX-<token>.json`) sebelum Langkah 3, sebelum Langkah 4,
  dan tepat sebelum commit di Langkah 5.1. Bila ada: berhenti, jangan menulis/commit/memasang laporan.
- Run lama tanpa token tidak punya pemeriksaan batal.
- Batas: bila laporan sudah ter-commit/terpasang sebelum penanda terbaca, laporan tetap muncul (bisa di-Delete).
