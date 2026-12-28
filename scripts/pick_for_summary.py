#!/usr/bin/env python3
"""Pilih topik yang perlu Ringkasan AI: yang paling berdampak lebih dulu, sama dengan urutan di halaman News.

Urutan = bobot dampak (kunci "w" di live.json) ditambah kesegaran. Topik yang sudah punya ringkasan LENGKAP (dengan "kenapa") dilewati;
topik lama yang ringkasannya belum memuat "kenapa" hanya ikut bila masuk 12 teratas. Keluaran: JSON array ke stdout.

Pakai: python3 scripts/pick_for_summary.py [--hours 24] [--limit 8]
"""
import argparse
import json
import os
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name, default):
    try:
        with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--limit", type=int, default=8)
    a = ap.parse_args()
    live = load("live.json", {"topics": []})
    ai = load("ringkasan.json", {"items": {}, "merge": {}})
    items, merge = ai.get("items", {}), ai.get("merge", {})
    by_url = {u: i for i, it in items.items() for u in it.get("urls", [])}
    now = datetime.fromisoformat(live["updated"])
    rows = []
    for t in live.get("topics", []):
        last = max(datetime.fromisoformat(s["time"]) for s in t["sources"])
        if t["id"] in merge or last < now - timedelta(hours=a.hours):
            continue
        segar = max(0.0, 1 - (now - last).total_seconds() / 3600 / 12)
        rows.append((t.get("w", 0) + segar, last, t))
    rows.sort(key=lambda r: (-r[0], -r[1].timestamp()))
    out = []
    for i, (_, last, t) in enumerate(rows):
        it = items.get(t["id"]) or next((items[by_url[s["url"]]] for s in t["sources"] if s["url"] in by_url), None)
        if it and (it.get("kenapa") or i >= 12):
            continue
        # Paling banyak lima sumber, satu per media lebih dulu, supaya hemat dibaca.
        s, seen = [], set()
        for x in sorted(t["sources"], key=lambda x: x["time"], reverse=True):
            if x["media"] not in seen:
                seen.add(x["media"])
                s.append(x)
        s += [x for x in t["sources"] if x not in s]
        out.append({"id": t["id"], "title": t["title"], "tickers": t.get("tickers", []), "kategori": t["category"], "latest": last.isoformat(),
                    "sources": [{"media": x["media"], "title": x.get("title", ""), "url": x["url"], "time": x["time"]} for x in s[:5]]})
        if len(out) >= a.limit:
            break
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
