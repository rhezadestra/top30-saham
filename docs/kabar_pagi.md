# Kabar pagi ke HP

Tugas terjadwal hari bursa pukul 08.09 WIB. Isinya dirangkai `scripts/kabar_pagi.py` dari data di repo, tanpa pencarian web.

1. `git clone --depth 1` repo ini.
2. Watchlist: `mcp__claude-artifacts__db_get`, slug `32928b43-fa38-42d1-a19b-a870fae5fc84`, path `sync/watchlist`. Kodenya = semua nilai `slots` ditambah isi `bench`. **Watchlist bersifat pribadi: jangan ditulis ke repo (repo ini publik), jangan masuk pesan commit.**
3. `python3 scripts/kabar_pagi.py --wl KODE,KODE,...`. Bila dokumennya belum ada atau kosong: `python3 scripts/kabar_pagi.py --riset`.
4. Jawaban akhir = keluaran skrip apa adanya, tanpa tambahan. Bila keluarannya `KOSONG`, jawab "Tidak ada yang baru untuk watchlist-mu pagi ini."

Watchlist disamakan antar perangkat oleh `WLS` di `claude/proto.html` (dokumen db `sync/watchlist`: `form`, `slots`, `bench`, `at`, `pc`).
