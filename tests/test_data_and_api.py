import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

import api as app_api  # noqa: E402
from data.cache import LocalFileCache  # noqa: E402
from data.demo import TOKENS, Token  # noqa: E402
from data.provider import MarketDataProvider  # noqa: E402
from valuation.engine import evaluate  # noqa: E402


def _mock_live_transport(call_log: list[str], *, fail_all: bool = False) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        call_log.append(url)
        if fail_all:
            return httpx.Response(429, json={"error": "rate limit"})

        if "/coins/markets" in url:
            return httpx.Response(
                200,
                json=[
                    {
                        "id": "uniswap",
                        "current_price": 10.5,
                        "circulating_supply": 600_000_000,
                        "fully_diluted_valuation": 10_500_000_000,
                    },
                    {
                        "id": "chainlink",
                        "current_price": 18.2,
                        "circulating_supply": 650_000_000,
                        "fully_diluted_valuation": 18_200_000_000,
                    },
                ],
            )
        if "/market_chart" in url:
            base_ms = 1_760_000_000_000
            prices = [[base_ms + i * 86_400_000, 10.0 + i * 0.05] for i in range(90)]
            return httpx.Response(200, json={"prices": prices})
        if "/tvl/uniswap" in url:
            return httpx.Response(200, json=4_500_000_000)
        if "/summary/fees/uniswap" in url:
            return httpx.Response(200, json={"total30d": 50_000_000})
        if "/summary/fees/chainlink" in url:
            return httpx.Response(200, json={"total30d": 30_000_000})
        if "/summary/dexs/uniswap" in url:
            return httpx.Response(200, json={"total24h": 200_000_000})
        return httpx.Response(404, json={"detail": "not found"})

    return httpx.MockTransport(handler)


class LocalFileCacheTests(unittest.TestCase):
    def test_set_get_and_ttl_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = LocalFileCache(cache_dir=tmp, ttl_seconds=60)
            updated_at = cache.set("token_UNI", {"price": 12.34})
            self.assertTrue(updated_at.endswith("Z"))

            hit = cache.get("token_UNI")
            self.assertIsNotNone(hit)
            self.assertEqual(hit.data["price"], 12.34)
            self.assertFalse(hit.is_stale)

            # Giả lập cache hết hạn
            cache_file = Path(tmp) / "token_UNI.json"
            payload = json.loads(cache_file.read_text(encoding="utf-8"))
            payload["timestamp"] = time.time() - 3600
            cache_file.write_text(json.dumps(payload), encoding="utf-8")

            self.assertIsNone(cache.get("token_UNI"))
            stale = cache.get("token_UNI", allow_stale=True)
            self.assertIsNotNone(stale)
            self.assertTrue(stale.is_stale)

    def test_corrupted_cache_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = LocalFileCache(cache_dir=tmp, ttl_seconds=60)
            (Path(tmp) / "broken.json").write_text("{invalid json", encoding="utf-8")
            self.assertIsNone(cache.get("broken", allow_stale=True))


class MarketDataProviderTests(unittest.TestCase):
    def test_live_fetch_cache_hit_and_stale_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls: list[str] = []
            cache = LocalFileCache(cache_dir=tmp, ttl_seconds=1800)

            with httpx.Client(transport=_mock_live_transport(calls)) as client:
                provider = MarketDataProvider(cache=cache, client=client)
                with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "live"}):
                    live_bundle = provider.get_token_bundle("UNI")
                    self.assertFalse(live_bundle.demo)
                    self.assertEqual(live_bundle.data_status, "live")
                    self.assertAlmostEqual(live_bundle.token.price, 10.5)
                    self.assertAlmostEqual(live_bundle.token.supply, 600.0)
                    self.assertAlmostEqual(live_bundle.token.fdv, 10.5)
                    self.assertAlmostEqual(live_bundle.token.tvl, 4.5)
                    self.assertAlmostEqual(live_bundle.token.revenue, 600.0)
                    self.assertAlmostEqual(live_bundle.token.volume, 157.0)
                    self.assertEqual(len(live_bundle.history), 90)
                    self.assertEqual(live_bundle.sources["price"], "CoinGecko")
                    self.assertEqual(live_bundle.sources["tvl"], "DeFiLlama")
                    self.assertEqual(live_bundle.sources["volume"], "Giả định của đề tài")

                    calls_after_live = len(calls)
                    cached_bundle = provider.get_token_bundle("UNI")
                    self.assertEqual(cached_bundle.data_status, "cache")
                    self.assertEqual(len(calls), calls_after_live)

            # Hết hạn cache + API ngoài trả 429 -> fallback về stale_cache
            cache_file = Path(tmp) / "token_UNI.json"
            payload = json.loads(cache_file.read_text(encoding="utf-8"))
            payload["timestamp"] = time.time() - 5000
            cache_file.write_text(json.dumps(payload), encoding="utf-8")
            (Path(tmp) / "coingecko_markets.json").unlink(missing_ok=True)

            with httpx.Client(transport=_mock_live_transport([], fail_all=True)) as fail_client:
                provider_fail = MarketDataProvider(cache=cache, client=fail_client)
                with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "live"}):
                    stale_bundle = provider_fail.get_token_bundle("UNI")
                    self.assertEqual(stale_bundle.data_status, "stale_cache")
                    self.assertFalse(stale_bundle.demo)
                    self.assertAlmostEqual(stale_bundle.token.price, 10.5)

    def test_empty_cache_and_outage_falls_back_to_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = LocalFileCache(cache_dir=tmp, ttl_seconds=1800)
            with httpx.Client(transport=_mock_live_transport([], fail_all=True)) as fail_client:
                provider = MarketDataProvider(cache=cache, client=fail_client)
                with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "live"}):
                    bundle = provider.get_token_bundle("UNI")
                    self.assertTrue(bundle.demo)
                    self.assertEqual(bundle.data_status, "demo")
                    self.assertEqual(len(bundle.history), 90)

    def test_link_preserves_null_volume_and_tvl_on_live_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = LocalFileCache(cache_dir=tmp, ttl_seconds=1800)
            with httpx.Client(transport=_mock_live_transport([])) as client:
                provider = MarketDataProvider(cache=cache, client=client)
                with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "live"}):
                    bundle = provider.get_token_bundle("LINK")
                    self.assertFalse(bundle.demo)
                    self.assertAlmostEqual(bundle.token.price, 18.2)
                    self.assertAlmostEqual(bundle.token.revenue, 360.0)
                    self.assertIsNone(bundle.token.volume)
                    self.assertIsNone(bundle.token.tvl)
                    self.assertEqual(bundle.sources["volume"], "Thiếu dữ liệu")
                    self.assertEqual(bundle.sources["tvl"], "Thiếu dữ liệu")


class PartialSourceTests(unittest.TestCase):
    def _provider(self, tmp, broken=None):
        def handler(request: httpx.Request) -> httpx.Response:
            if broken and broken in str(request.url):
                return httpx.Response(429)
            return _mock_live_transport([]).handle_request(request)

        client = httpx.Client(transport=httpx.MockTransport(handler))
        self.addCleanup(client.close)
        return MarketDataProvider(cache=LocalFileCache(cache_dir=tmp, ttl_seconds=1800), client=client)

    def test_one_source_down_is_not_labelled_live(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "live"}):
            for broken in ("/coins/markets", "/summary/fees/"):
                provider = self._provider(str(Path(tmp) / broken.strip("/").replace("/", "_")), broken)
                self.assertEqual(provider.get_token_bundle("UNI").data_status, "partial")
                self.assertEqual(provider.get_token_bundle("UNI").data_status, "partial")

    def test_failed_refresh_keeps_last_real_values(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "live"}):
            self._provider(tmp).get_token_bundle("UNI")
            bundle = self._provider(tmp, "/summary/fees/").get_token_bundle("UNI", force_refresh=True)
            self.assertEqual(bundle.data_status, "stale_cache")
            self.assertAlmostEqual(bundle.token.revenue, 600.0)


class NvtValuationTests(unittest.TestCase):
    def test_nvt_formula_on_demo_tokens(self):
        expected = {
            "UNI": 9.42,
            "AAVE": 3.9,
            "ETH": 402.0,
        }
        for symbol, expected_nvt in expected.items():
            models, combined, _, adjusted, fair, spread = evaluate(TOKENS[symbol])
            self.assertAlmostEqual(models["NVT"], expected_nvt, places=4)
            self.assertIsNotNone(combined)
            self.assertIsNotNone(adjusted)
            self.assertIsNotNone(fair)
            self.assertIsNotNone(spread)

    def test_nvt_missing_or_non_positive_volume_blocks_combination(self):
        models, combined, _, adjusted, fair, spread = evaluate(TOKENS["LINK"])
        self.assertIsNone(models["NVT"])
        self.assertIsNone(combined)
        self.assertIsNone(adjusted)
        self.assertIsNone(fair)
        self.assertIsNone(spread)
        self.assertGreater(models["So sánh ngành"], 0)
        self.assertGreater(models["DCF"], 0)

        zero_volume_token = Token("Test", "DEX", 10.0, 100.0, 1.0, 0.0, 50.0, 15.0, 1.0)
        zero_models, zero_combined, _, _, zero_fair, zero_spread = evaluate(zero_volume_token)
        self.assertIsNone(zero_models["NVT"])
        self.assertIsNone(zero_combined)
        self.assertIsNone(zero_fair)
        self.assertIsNone(zero_spread)


class ApiContractTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app_api.api)

    def test_health_and_token_list(self):
        res_health = self.client.get("/api/health")
        self.assertEqual(res_health.status_code, 200)
        self.assertEqual(res_health.json(), {"status": "ok"})

        res_tokens = self.client.get("/api/tokens")
        self.assertEqual(res_tokens.status_code, 200)
        symbols = [item["symbol"] for item in res_tokens.json()]
        self.assertEqual(symbols, ["UNI", "AAVE", "ETH", "LINK"])

    def test_case_insensitive_symbol_and_404(self):
        with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "demo"}):
            res = self.client.get("/api/tokens/uni")
            self.assertEqual(res.status_code, 200)
            body = res.json()
            self.assertEqual(body["symbol"], "UNI")
            for required_key in (
                "name",
                "sector",
                "price",
                "supply",
                "fdv",
                "volume",
                "revenue",
                "ps",
                "tvl",
                "models",
                "total",
                "penalty",
                "adjusted",
                "fair",
                "spread",
                "weights",
                "history",
                "demo",
                "data_status",
                "updated_at",
                "sources",
            ):
                self.assertIn(required_key, body)

            res_404 = self.client.get("/api/tokens/XYZ")
            self.assertEqual(res_404.status_code, 404)
            self.assertEqual(res_404.json(), {"detail": "Không tìm thấy token"})

    def test_api_nvt_values_match_demo_formula(self):
        with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "demo"}):
            for symbol, expected_nvt in (("UNI", 9.42), ("AAVE", 3.9), ("ETH", 402.0)):
                res = self.client.get(f"/api/tokens/{symbol}")
                self.assertEqual(res.status_code, 200)
                self.assertAlmostEqual(res.json()["models"]["NVT"], expected_nvt, places=4)

    def test_link_missing_nvt_contract(self):
        with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "demo"}):
            res = self.client.get("/api/tokens/LINK")
            self.assertEqual(res.status_code, 200)
            body = res.json()
            self.assertIsNone(body["volume"])
            self.assertIsNone(body["tvl"])
            self.assertIsNone(body["models"]["NVT"])
            self.assertIsNone(body["total"])
            self.assertIsNone(body["adjusted"])
            self.assertIsNone(body["fair"])
            self.assertIsNone(body["spread"])
            self.assertGreater(body["models"]["So sánh ngành"], 0)
            self.assertGreater(body["models"]["DCF"], 0)


if __name__ == "__main__":
    unittest.main()
