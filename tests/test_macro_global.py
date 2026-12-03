import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import update_macro_global as m  # noqa: E402

NOW = dt.datetime(2026, 12, 3, 4, 0, tzinfo=dt.timezone.utc)


def fake_get(table):
    def get(url):
        for k, v in table.items():
            if k in url:
                if isinstance(v, Exception):
                    raise v
                return v
        return []
    return get


class Normalize(unittest.TestCase):
    def test_indicator_rows(self):
        rows = [{"DateTime": "2026-10-31T00:00:00", "Value": 3.0}, {"DateTime": "2026-09-30T00:00:00", "Value": 2.9},
                {"DateTime": "2026-08-31T00:00:00", "Value": None}, {"DateTime": None, "Value": 1}]
        pts = m.normalize(rows, "ind")
        self.assertEqual([p["v"] for p in pts], [2.9, 3.0])
        self.assertEqual(pts[0]["t"], 1790726400000)

    def test_market_rows_and_duplicates(self):
        rows = [{"Date": "11/27/2026", "Close": 4.1}, {"Date": "11/28/2026", "Close": 4.2}, {"Date": "11/28/2026", "Close": 4.25}]
        pts = m.normalize(rows, "mkt")
        self.assertEqual(len(pts), 2)
        self.assertEqual(pts[-1]["v"], 4.25)

    def test_empty_and_garbage(self):
        self.assertEqual(m.normalize([], "ind"), [])
        self.assertEqual(m.normalize(None, "mkt"), [])
        self.assertEqual(m.normalize([{"Date": "x", "Close": "y"}, "z"], "mkt"), [])


class Spread(unittest.TestCase):
    def test_spread_bps_on_common_dates(self):
        s2 = [{"t": 1, "v": 4.0}, {"t": 2, "v": 4.1}]
        s10 = [{"t": 2, "v": 4.6}, {"t": 3, "v": 4.7}]
        self.assertEqual(m.spread_bps(s2, s10), [{"t": 2, "v": 50.0}])

    def test_negative_spread(self):
        self.assertEqual(m.spread_bps([{"t": 1, "v": 5.0}], [{"t": 1, "v": 4.55}]), [{"t": 1, "v": -45.0}])


class Fetching(unittest.TestCase):
    def test_yields_chart_has_two_series_and_spread(self):
        get = fake_get({"USGG2YR": [{"Date": "2026-12-01", "Close": 4.0}], "USGG10YR": [{"Date": "2026-12-01", "Close": 4.5}]})
        c = next(x for x in m.CHARTS if x[0] == "yields")
        out = m.build_chart(c, "k", "2016-12-01", 0, get)
        self.assertEqual(out["status"], "ok")
        self.assertEqual([s["name"] for s in out["series"]], ["2Y yield", "10Y yield"])
        self.assertEqual(out["spread"]["points"][0]["v"], 50.0)

    def test_rate_limit_is_per_chart(self):
        get = fake_get({"SPX": m.TEError("rate_limit", "HTTP 429"), "inflation%20rate": [{"DateTime": "2026-10-31T00:00:00", "Value": 3}]})
        out, _ = m.run("k", None, NOW, get, sleep=lambda s: None)
        by = {c["id"]: c for c in out["charts"]}
        self.assertEqual(by["spx"]["status"], "error")
        self.assertEqual(by["spx"]["error"]["code"], "rate_limit")
        self.assertEqual(by["cpi_yoy"]["status"], "ok")
        self.assertEqual(len(out["charts"]), 24)

    def test_empty_data_is_error_not_fake(self):
        out = m.build_chart(m.CHARTS[0], "k", "2016-12-01", 0, fake_get({}))
        self.assertEqual(out["status"], "error")
        self.assertEqual(out["error"]["code"], "empty")
        self.assertEqual(out["series"], [])

    def test_api_message_is_error(self):
        out = m.build_chart(m.CHARTS[0], "k", "2016-12-01", 0, fake_get({"gdp": {"Message": "No Access to this country"}}))
        self.assertEqual(out["error"]["code"], "api")

    def test_bad_key_stops_and_keeps_old_data(self):
        prev = {"charts": [{"id": "pmi_mfg", "status": "ok", "fetchedAt": 0, "series": [{"name": "x", "points": [{"t": 1, "v": 50}]}]}]}
        out, fetched = m.run("bad", prev, NOW, fake_get({"api.tradingeconomics.com": m.TEError("auth", "HTTP 401")}), sleep=lambda s: None)
        self.assertEqual(fetched, 1)
        self.assertEqual(len(out["charts"]), 24)
        by = {c["id"]: c for c in out["charts"]}
        self.assertEqual(by["pmi_mfg"]["status"], "stale")
        self.assertEqual(by["pmi_mfg"]["series"][0]["points"][0]["v"], 50)

    def test_cache_ttl_skips_fresh_charts(self):
        now_ms = int(NOW.timestamp() * 1000)
        prev = {"charts": [{"id": "spx", "status": "ok", "fetchedAt": now_ms - 60_000, "series": [{"name": "S&P 500", "points": [{"t": 1, "v": 1}]}]}]}
        calls = []
        def get(url):
            calls.append(url)
            return []
        m.run("k", prev, NOW, get, sleep=lambda s: None)
        self.assertFalse(any("SPX" in u for u in calls))

    def test_key_not_in_output(self):
        out, _ = m.run("SECRETKEY", None, NOW, fake_get({}), sleep=lambda s: None)
        import json
        self.assertNotIn("SECRETKEY", json.dumps(out))


if __name__ == "__main__":
    unittest.main()
