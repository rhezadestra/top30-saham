"""Isi data/komoditas.json untuk halaman Pasar komoditas (dijalankan di sisi server, mis. GitHub Actions).

API key TIDAK pernah ada di kode klien: simpan sebagai secret lalu teruskan lewat env:
  KOMODITAS_API_KEY   kunci API penyedia data
  KOMODITAS_API_URL   endpoint dasar penyedia data

Belum diaktifkan: penyedia data belum dipilih. Setelah dipilih, sesuaikan fetch_quote()/fetch_history()
dengan format API-nya, lalu ubah SOURCE di KomData (claude/proto.html) dari "dummy" ke "file".

Format keluaran (dibaca KomData.getQuotes/getHistory):
{
  "asOf": "2026-12-02T12:40:00Z", "delayedMinutes": 15, "sample": false,
  "items":   {"WTI": {"price": 68.9, "prevClose": 68.1, "spark7": [..7 harga penutupan..]}, ...},
  "history": {"WTI": {"1H": [["2026-12-02T12:00:00Z", 68.8], ...], "1M": [["2026-11-03", 67.2], ...], "3M": [...], "1T": [...]}, ...}
}
"""
import datetime as dt
import json
import os
import sys
import urllib.request

SYMBOLS = ["WTI", "BRENT", "GAS", "COAL", "XAU", "XAG", "XPT", "CU", "AL", "NI", "SN", "FCPO", "CPO-RTM"]
RANGES = ["1H", "1M", "3M", "1T"]


def call(path, **params):
    base, key = os.environ["KOMODITAS_API_URL"].rstrip("/"), os.environ["KOMODITAS_API_KEY"]
    qs = "&".join(f"{k}={v}" for k, v in params.items())
    req = urllib.request.Request(f"{base}/{path}?{qs}", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def fetch_quote(sym):
    """Sesuaikan dengan API penyedia. Harus mengembalikan {price, prevClose, spark7}."""
    j = call("quote", symbol=sym)
    return {"price": j["price"], "prevClose": j["prev_close"], "spark7": j.get("spark7", [])}


def fetch_history(sym, rng):
    """Sesuaikan dengan API penyedia. Harus mengembalikan [[tanggal_iso, nilai], ...] urut naik."""
    j = call("history", symbol=sym, range=rng)
    return [[p["t"], p["v"]] for p in j["points"]]


def main():
    if not os.environ.get("KOMODITAS_API_KEY") or not os.environ.get("KOMODITAS_API_URL"):
        print("KOMODITAS_API_KEY/KOMODITAS_API_URL belum diset; lewati.")
        return 0
    out = {"asOf": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "delayedMinutes": 15, "sample": False, "items": {}, "history": {}}
    for s in SYMBOLS:
        try:
            out["items"][s] = fetch_quote(s)
            out["history"][s] = {r: fetch_history(s, r) for r in RANGES}
        except Exception as e:  # satu simbol gagal tidak menggagalkan semuanya
            print(f"{s}: {e}", file=sys.stderr)
    if not out["items"]:
        return 1
    json.dump(out, open("data/komoditas.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("OK", len(out["items"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
