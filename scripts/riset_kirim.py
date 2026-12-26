#!/usr/bin/env python3
"""Kirim satu laporan ke repo dengan aman walau tugas lain mengirim bersamaan: python3 scripts/riset_kirim.py ID "pesan commit"

Entri index.json diterapkan ulang di atas versi terbaru di repo, jadi entri laporan lain tidak pernah tertimpa.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "data", "riset")


def g(*a, cek=True):
    q = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=180)
    if cek and q.returncode:
        raise RuntimeError(" ".join(a) + ": " + q.stderr[-400:])
    return q


def main():
    i, pesan = sys.argv[1], sys.argv[2]
    d = tempfile.mkdtemp()
    for x in ("json", "pdf"):
        shutil.copy(os.path.join(R, f"{i}.{x}"), d)
    r = json.load(open(os.path.join(d, i + ".json"), encoding="utf-8"))
    # bangunan 3D (docs/riset_bangunan.md): ikut dikirim bila sudah dirakit
    k = r["kode"]
    bangun = [f"data/dunia/resep/{k}.json", f"data/dunia/k_{k}.json", f"data/dunia/k_{k}.webp", f"data/dunia/k_{k}_k.webp"]
    bangun = bangun if all(os.path.exists(os.path.join(ROOT, f)) for f in bangun) else []
    for f in bangun:
        shutil.copy(os.path.join(ROOT, f), os.path.join(d, "resep.json" if "/resep/" in f else os.path.basename(f)))
    for n in range(8):
        g("fetch", "--depth=20", "origin", "main")
        g("reset", "--hard", "FETCH_HEAD")
        for x in ("json", "pdf"):
            shutil.copy(os.path.join(d, f"{i}.{x}"), R)
        for f in bangun:
            os.makedirs(os.path.dirname(os.path.join(ROOT, f)), exist_ok=True)
            shutil.copy(os.path.join(d, os.path.basename(f)) if "/resep/" not in f else os.path.join(d, "resep.json"), os.path.join(ROOT, f))
        p = os.path.join(R, "index.json")
        x = json.load(open(p, encoding="utf-8"))
        b = {"id": i, "kode": r["kode"], "nama": r["nama"], "at": r["at"], "ringkas": r["ringkas"], "file": f"data/riset/{i}.json"}
        if r.get("updated"):
            b["updated"] = r["updated"]
        if bangun or os.path.exists(os.path.join(ROOT, "data", "dunia", "resep", k + ".json")):
            b["dunia"] = 1
        x["items"] = [b] + [q for q in x["items"] if q["id"] != i]
        json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "riset_ix.py")], check=True)
        g("add", "data/riset/index.json", f"data/riset/{i}.json", f"data/riset/{i}.pdf", *bangun)
        g("commit", "-q", "-m", pesan)
        if g("-c", "push.negotiate=true", "push", "origin", "HEAD:main", cek=False).returncode == 0:
            print("terkirim:", i, "percobaan", n + 1)
            return
        time.sleep(3 + 4 * n)
    sys.exit("gagal mengirim setelah 8 percobaan")


if __name__ == "__main__":
    main()
