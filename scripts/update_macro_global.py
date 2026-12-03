"""Isi data/macro_global.json (dashboard 24 chart Macroeconomy -> Global) dari API resmi Trading Economics.

Berjalan di sisi server (GitHub Actions). API key hanya dibaca dari env TE_API_KEY (secret), tidak pernah
masuk ke file data atau ke browser. Tidak ada scraping halaman web dan tidak ada data contoh.

- Indikator makro: GET /historical/country/{country}/indicator/{indicator}/{start}?c=KEY&f=json  (DateTime, Value)
- Pasar:           GET /markets/historical/{symbol}?c=KEY&d1={start}&f=json                      (Date, Close)
Riwayat 10 tahun diambil sekali; rentang 1Y/3Y/5Y/10Y difilter di klien.
Cache: tiap chart menyimpan fetchedAt; chart diambil ulang hanya bila umurnya melewati TTL frekuensinya
(harian 30 menit, mingguan 6 jam, bulanan/kuartalan/tahunan/per keputusan 12 jam), untuk menghemat kuota TE.
Error per chart (429, key salah, data kosong) dicatat di status chart itu; chart lain tetap jalan dan data
lama yang valid dipertahankan.

Validasi nama: python3 scripts/update_macro_global.py --validate  (cek ke /indicators dan /markets/search).
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.tradingeconomics.com"
OUT = "data/macro_global.json"
COUNTRY = "united states"
YEARS = 10
TTL = {"daily": 30 * 60, "weekly": 6 * 3600, "monthly": 12 * 3600, "quarterly": 12 * 3600, "yearly": 12 * 3600, "decision": 12 * 3600}

# id, kategori, judul, jenis, sumber ("ind:<indicator>" atau "mkt:<simbol>"), frekuensi, satuan
CHARTS = [
    ("gdp_qoq", "Growth", "GDP growth (QoQ)", "bar", ["ind:gdp growth rate"], "quarterly", "%"),
    ("pmi_mfg", "Growth", "Manufacturing PMI", "line", ["ind:manufacturing pmi"], "monthly", "index"),
    ("retail_yoy", "Growth", "Retail sales (YoY)", "line", ["ind:retail sales yoy"], "monthly", "%"),
    ("cons_conf", "Growth", "Consumer confidence", "line", ["ind:consumer confidence"], "monthly", "index"),
    ("cpi_yoy", "Inflation", "CPI inflation (YoY)", "line", ["ind:inflation rate"], "monthly", "%"),
    ("core_yoy", "Inflation", "Core inflation (YoY)", "line", ["ind:core inflation rate"], "monthly", "%"),
    ("unemp", "Labor", "Unemployment rate", "line", ["ind:unemployment rate"], "monthly", "%"),
    ("nfp", "Labor", "Non-Farm Payrolls", "bar", ["ind:non farm payrolls"], "monthly", "thousand"),
    ("claims", "Labor", "Initial jobless claims", "line", ["ind:initial jobless claims"], "weekly", "thousand"),
    ("wages_yoy", "Labor", "Wage growth (YoY)", "line", ["ind:average hourly earnings yoy"], "monthly", "%"),
    ("policy_rate", "Monetary", "Policy interest rate", "line", ["ind:interest rate"], "decision", "%"),
    ("yields", "Monetary", "Treasury yield 2Y vs 10Y", "line", ["mkt:USGG2YR:GOV", "mkt:USGG10YR:GOV"], "daily", "%"),
    ("m2", "Monetary", "Money supply M2", "line", ["ind:money supply m2"], "monthly", "USD billion"),
    ("cb_bs", "Monetary", "Central bank balance sheet", "line", ["ind:central bank balance sheet"], "monthly", "USD million"),
    ("trade", "Trade", "Balance of trade", "bar", ["ind:balance of trade"], "monthly", "USD million"),
    ("fx_res", "Trade", "Foreign exchange reserves", "line", ["ind:foreign exchange reserves"], "monthly", "USD million"),
    ("fdi", "Trade", "Foreign direct investment (FDI)", "line", ["ind:foreign direct investment"], "quarterly", "USD million"),
    ("spx", "Markets", "S&P 500", "line", ["mkt:SPX:IND"], "daily", "points"),
    ("dxy", "Markets", "US Dollar Index (DXY)", "line", ["mkt:DXY:CUR"], "daily", "index"),
    ("usdidr", "Markets", "USD/IDR", "line", ["mkt:USDIDR:CUR"], "daily", "IDR"),
    ("usdjpy", "Markets", "USD/JPY", "line", ["mkt:USDJPY:CUR"], "daily", "JPY"),
    ("btc", "Markets", "Bitcoin (USD)", "line", ["mkt:BTCUSD:CUR"], "daily", "USD"),
    ("debt_gdp", "Fiscal", "Government debt (% of GDP)", "line", ["ind:government debt to gdp"], "yearly", "% of GDP"),
    ("budget", "Fiscal", "Budget balance (% of GDP)", "bar", ["ind:government budget"], "yearly", "% of GDP"),
]
SERIES_NAME = {"mkt:USGG2YR:GOV": "2Y yield", "mkt:USGG10YR:GOV": "10Y yield"}


class TEError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def to_ms(s):
    """'2026-11-28T00:00:00' / '2026-11-28' / '11/28/2026' -> epoch ms (UTC)."""
    s = str(s).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            d = dt.datetime.strptime(s.rstrip("Z")[:26], fmt)
            return int(d.replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
        except ValueError:
            continue
    raise ValueError("bad date: " + s)


def normalize(rows, kind):
    """Baris mentah TE -> [{t, v}] urut naik, tanpa nilai kosong dan tanpa tanggal ganda (ambil yang terakhir)."""
    tk, vk = ("DateTime", "Value") if kind == "ind" else ("Date", "Close")
    pts = {}
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        v = r.get(vk)
        if v is None or r.get(tk) is None:
            continue
        try:
            pts[to_ms(r[tk])] = float(v)
        except (TypeError, ValueError):
            continue
    return [{"t": t, "v": pts[t]} for t in sorted(pts)]


def spread_bps(s2, s10):
    """Spread 10Y-2Y dalam bps pada tanggal yang ada di kedua seri."""
    a = {p["t"]: p["v"] for p in s2}
    return [{"t": p["t"], "v": round((p["v"] - a[p["t"]]) * 100, 1)} for p in s10 if p["t"] in a]


def http_get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "destranomic/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        code = {401: "auth", 403: "auth", 429: "rate_limit"}.get(e.code, "http")
        raise TEError(code, "HTTP %d" % e.code)
    except urllib.error.URLError as e:
        raise TEError("network", str(e.reason))
    try:
        return json.loads(body)
    except ValueError:
        raise TEError("bad_response", body[:120])


def fetch_source(src, key, start, get=http_get):
    kind, name = src.split(":", 1)
    q = urllib.parse.quote
    if kind == "ind":
        url = "%s/historical/country/%s/indicator/%s/%s?c=%s&f=json" % (BASE, q(COUNTRY), q(name), start, q(key))
    else:
        url = "%s/markets/historical/%s?c=%s&d1=%s&f=json" % (BASE, q(name), q(key), start)
    data = get(url)
    if isinstance(data, dict) and data.get("Message"):
        raise TEError("api", str(data["Message"])[:160])
    pts = normalize(data if isinstance(data, list) else [], kind)
    if not pts:
        raise TEError("empty", "no data returned for " + name)
    return pts


def build_chart(c, key, start, now_ms, get=http_get):
    cid, group, label, typ, srcs, freq, unit = c
    out = {"id": cid, "label": label, "group": group, "unit": unit, "frequency": freq, "type": typ,
           "sources": srcs, "fetchedAt": now_ms, "status": "ok", "series": []}
    try:
        for s in srcs:
            out["series"].append({"name": SERIES_NAME.get(s, label), "points": fetch_source(s, key, start, get)})
        if cid == "yields" and len(out["series"]) == 2:
            out["spread"] = {"name": "Spread 10Y-2Y", "unit": "bps", "points": spread_bps(out["series"][0]["points"], out["series"][1]["points"])}
    except TEError as e:
        out.update(status="error", error={"code": e.code, "message": str(e)}, series=[])
    return out


def run(key, prev=None, now=None, get=http_get, sleep=time.sleep):
    now = now or dt.datetime.now(dt.timezone.utc)
    now_ms = int(now.timestamp() * 1000)
    start = (now - dt.timedelta(days=365 * YEARS + 3)).strftime("%Y-%m-%d")
    old = {c["id"]: c for c in (prev or {}).get("charts", [])}
    charts, fetched = [], 0
    for c in CHARTS:
        o = old.get(c[0])
        fresh = o and o.get("status") == "ok" and now_ms - o.get("fetchedAt", 0) < TTL[c[5]] * 1000
        if fresh:
            charts.append(o)
            continue
        n = build_chart(c, key, start, now_ms, get)
        fetched += 1
        if n["status"] != "ok" and o and o.get("series"):
            # pertahankan data valid terakhir, tandai gagal diperbarui
            n = dict(o, status="stale", error=n["error"])
        charts.append(n)
        if n.get("error", {}).get("code") == "auth":
            # key salah: berhenti memanggil TE untuk chart lain di run ini
            for rest in CHARTS[len(charts):]:
                ro = old.get(rest[0])
                charts.append(dict(ro, status="stale", error=n["error"]) if ro and ro.get("series") else
                              {"id": rest[0], "label": rest[2], "group": rest[1], "unit": rest[6], "frequency": rest[5], "type": rest[3],
                               "sources": rest[4], "status": "error", "error": n["error"], "series": []})
            break
        sleep(1.1)  # batas laju API TE
    return {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "Trading Economics", "sourceUrl": "https://tradingeconomics.com",
            "country": COUNTRY, "years": YEARS, "charts": charts}, fetched


def validate(key):
    """Cocokkan nama indikator dan simbol dengan /indicators dan /markets/search."""
    names = {str(r.get("Category", "")).lower() for r in http_get("%s/indicators?c=%s&f=json" % (BASE, urllib.parse.quote(key)))}
    bad = []
    for c in CHARTS:
        for s in c[4]:
            kind, n = s.split(":", 1)
            if kind == "ind" and n.lower() not in names:
                bad.append(s)
            if kind == "mkt":
                r = http_get("%s/markets/search/%s?c=%s&f=json" % (BASE, urllib.parse.quote(n.split(":")[0]), urllib.parse.quote(key)))
                if not any(str(x.get("Symbol", "")).upper() == n.upper() for x in (r if isinstance(r, list) else [])):
                    bad.append(s)
    print("Not found on TE:", ", ".join(bad) if bad else "none")
    return bad


def main():
    key = os.environ.get("TE_API_KEY", "").strip()
    if not key:
        print("TE_API_KEY belum diset; lewati.")
        return 0
    if "--validate" in sys.argv:
        return 1 if validate(key) else 0
    try:
        prev = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        prev = None
    out, fetched = run(key, prev)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    st = {}
    for c in out["charts"]:
        st[c["status"]] = st.get(c["status"], 0) + 1
    print("fetched", fetched, st)
    return 0


if __name__ == "__main__":
    sys.exit(main())
