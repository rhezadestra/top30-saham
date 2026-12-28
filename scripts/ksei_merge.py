#!/usr/bin/env python3
"""Gabungkan hasil scripts/idx_ksei_extract.js (halaman-halaman get_page_text yang tersimpan sebagai berkas) ke data/ksei/.

  python3 -I scripts/ksei_merge.py --in <hal 1> [<hal 2> …] [--t0 <angka>]
  python3 -I scripts/ksei_merge.py --punya        → daftar nama berkas yang sudah ada + periode bulanan terakhir (untuk OPS)

data/ksei/satu.json = pemegang ≥1% (bulanan), data/ksei/lima.json = pemegang ≥5% (harian). Satu berkas memuat semua periode:
  P periode, F [berkas, jalur IDX, jumlah baris], K indeks periode yang memuat kolom pengendali, C klasifikasi, D domisili, N nama investor, E nama emiten,
  R {KODE: [[nama, klasifikasi, 0 lokal/1 asing/2 kosong, domisili, p, lembar, persen×100, 0/1 pengendali/2 afiliasi, p, …], …]} (hanya periode saat nilainya berubah; lembar −1 = tidak tercatat).
Tidak ada angka yang ditebak: jumlah baris dan jumlah lembar tiap berkas dicocokkan dengan hitungan di halaman IDX sebelum ditulis.
"""
import argparse, base64, gzip, json, re, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

A = Path(__file__).resolve().parent.parent
D = A / "data" / "ksei"
NAMA = {1: "satu", 5: "lima"}
SIMPAN5 = 12  # periode harian ≥5% yang disimpan (yang terlama dibuang, selain pembanding akhir bulan)


def gagal(p):
    print("GAGAL " + p); sys.exit(1)


def baca(a):
    f = D / (NAMA[a] + ".json")
    if not f.exists():
        return []
    d = json.loads(f.read_text(encoding="utf-8")); out = []
    for i, per in enumerate(d["P"]):
        rows = []
        for tk, L in d["R"].items():
            for r in L:
                v = None
                for j in range(4, len(r), 4):
                    if r[j] <= i: v = r[j + 1:j + 4]
                if v and v[0] >= 0:
                    rows.append([tk, d["E"].get(tk, tk), d["N"][r[0]], d["C"][r[1]], {0: "", 1: "CONTROLLER", 2: "AFFILIATE OF THE CONTROLLER"}[v[2]], "LF"[r[2]] if r[2] < 2 else "", d["D"][r[3]], v[0], v[1] / 100])
        out.append({"per": per, "f": d["F"][i][0], "p": d["F"][i][1], "rows": rows, "ctl": i in d["K"]})
    return out


def halaman(files):
    P, N = {}, 0
    for f in files:
        s = Path(f).read_text(encoding="utf-8")
        try:
            s = "\n".join(x.get("text", "") for x in json.loads(s))
        except Exception:
            pass
        m = re.search(r"<<<(\d+)/(\d+):([A-Za-z0-9+/=\s]+)>>>", s)
        if not m:
            gagal(f"halaman tidak lengkap: {f}")
        P[int(m[1])] = re.sub(r"\s+", "", m[3]); N = int(m[2])
    if sorted(P) != list(range(1, N + 1)):
        gagal(f"halaman yang ada {sorted(P)}, seharusnya 1..{N}")
    d = json.loads(gzip.decompress(base64.b64decode("".join(P[i] for i in range(1, N + 1)))))
    S, K, prev, out = d["S"], d["K"], {1: {}, 5: {}}, []
    for x in d["F"]:
        cur = dict(prev[x["a"]])
        for i in x["hilang"]: cur.pop(i, None)
        for u in x["ubah"]: cur[u[0]] = [(u[j], u[j + 1]) for j in range(1, len(u), 2)]
        rows = [[S[z] for z in K[i]] + [lb, pc] for i, v in cur.items() for lb, pc in v]
        if len(rows) != x["n"] or str(sum(r[7] for r in rows)) != x["cek"]:
            gagal(f"hitungan {x['f']} tidak cocok ({len(rows)} vs {x['n']})")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", x["per"]):
            gagal(f"tanggal {x['f']} tidak terbaca")
        prev[x["a"]] = cur
        out.append({"a": x["a"], "per": x["per"], "f": x["f"], "p": x["p"], "rows": rows, "ctl": any("CONTROLLER" in r[4].upper() for r in rows)})
    return out


def tulis(a, L):
    L.sort(key=lambda x: x["per"])
    C, Dm, N, E, R = [""], [""], [], {}, {}
    ix = {"c": {"": 0}, "d": {"": 0}, "n": {}}
    def i_(k, arr, v):
        if v not in ix[k]: ix[k][v] = len(arr); arr.append(v)
        return ix[k][v]
    H = {}
    for i, x in enumerate(L):
        cur = {}
        for tk, em, nm, kls, ks, la, dom, lb, pc in x["rows"]:
            tk = tk.strip().upper(); E[tk] = em or E.get(tk, tk); ks = ks.upper()
            k = 1 if ks == "CONTROLLER" else 2 if "AFFILIATE" in ks else 0
            c = cur.setdefault((tk, nm), [0, 0, 0]); c[0] += int(lb); c[1] += round(pc * 100); c[2] = c[2] or k
            h = H.setdefault((tk, nm), {"kls": "", "la": 2, "dom": "", "v": []})
            if kls: h["kls"] = kls
            if la: h["la"] = 1 if la.upper()[0] in "FA" else 0
            if dom: h["dom"] = dom
        for key, h in H.items():
            v = tuple(cur[key]) if key in cur else (-1, 0, 0)
            if not h["v"] and v[0] < 0: continue
            if not h["v"] or h["v"][-1][1:] != v: h["v"].append((i, *v))
    for (tk, nm), h in sorted(H.items(), key=lambda z: (z[0][0], -z[1]["v"][-1][2])):
        R.setdefault(tk, []).append([i_("n", N, nm), i_("c", C, h["kls"]), h["la"], i_("d", Dm, h["dom"]), *[z for v in h["v"] for z in v]])
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    head = {"v": 1, "a": a, "up": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "P": [x["per"] for x in L], "F": [[x["f"], x["p"], len(x["rows"])] for x in L], "K": [i for i, x in enumerate(L) if x["ctl"]], "C": C, "D": Dm, "N": N, "E": E}
    s = j(head)[:-1] + ',"R":{\n' + ",\n".join(j(tk) + ":" + j(v) for tk, v in R.items()) + "\n}}\n"
    json.loads(s); f = D / (NAMA[a] + ".json"); f.write_text(s, encoding="utf-8"); return len(s)


def main():
    p = argparse.ArgumentParser(); p.add_argument("--in", dest="i", nargs="+"); p.add_argument("--t0"); p.add_argument("--punya", action="store_true"); o = p.parse_args()
    ada = {1: baca(1), 5: baca(5)}
    if o.punya:
        print(json.dumps({"punya": [x["f"] for a in ada for x in ada[a]], "akhir": ada[1][-1]["per"] if ada[1] else ""})); return
    if not o.i: gagal("tidak ada halaman")
    baru = halaman(o.i); D.mkdir(parents=True, exist_ok=True)
    for a in (1, 5):
        n = [x for x in baru if x["a"] == a]
        if not n: continue
        m = {x["per"]: x for x in ada[a]}; m.update({x["per"]: x for x in n}); L = sorted(m.values(), key=lambda x: x["per"])
        if a == 5 and len(L) > SIMPAN5: L = L[-SIMPAN5:]
        print(f"≥{a}%: +{len(n)} periode, total {len(L)} ({L[0]['per']} … {L[-1]['per']}), {tulis(a, L)} karakter")
        cek = baca(a)
        for x, y in zip(sorted(L, key=lambda x: x["per"]), cek):
            u = lambda R: sum(r[7] for r in R)
            if u(x["rows"]) != u(y["rows"]): gagal(f"baca ulang {x['per']} tidak cocok")
    s = {"up": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "t0": int(o.t0) if o.t0 and o.t0.isdigit() else 0, "ok": True, "baru": [[x["a"], x["per"]] for x in baru]}
    (D / "status.json").write_text(json.dumps(s, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
