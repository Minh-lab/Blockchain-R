"""Kiểm thử mảng Trọng số ngành, Spread, cảnh báo thiếu NVT và Danh sách theo dõi.

Chạy bằng thư viện chuẩn Python (không cần cài thêm pytest):
    python3 -m unittest discover -s tests -p "test_sectors_spread_and_watchlist.py" -v
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

import api as app_api  # noqa: E402
from data.demo import TOKENS, Token  # noqa: E402
from valuation.engine import WEIGHTS, evaluate  # noqa: E402

FRONTEND_MAIN = ROOT / "frontend" / "src" / "main.jsx"


def classify_spread(spread: float | None, fair: float | None = 1.0) -> str:
    """Quy tắc phân loại 4 ngưỡng Spread đồng bộ với frontend/src/main.jsx."""
    effective_spread = None if fair is None else spread
    if effective_spread is None:
        return "Chưa đủ dữ liệu"
    if effective_spread > 50:
        return "Cao hơn nhiều so với vùng ước tính"
    if effective_spread > 20:
        return "Cao hơn vùng giá ước tính"
    if effective_spread < -20:
        return "Thấp hơn vùng giá ước tính"
    return "Trong vùng giá ước tính"


class SectorWeightMatrixTests(unittest.TestCase):
    def test_four_sectors_present_with_expected_weights(self):
        self.assertEqual(
            WEIGHTS,
            {
                "DEX": (0.35, 0.25, 0.40),
                "Lending": (0.35, 0.20, 0.45),
                "Layer 1": (0.20, 0.60, 0.20),
                "Oracle / Infra": (0.40, 0.40, 0.20),
            },
        )

    def test_each_sector_weight_row_sums_to_100_percent(self):
        for sector, row in WEIGHTS.items():
            with self.subTest(sector=sector):
                self.assertEqual(len(row), 3)
                self.assertTrue(all(w > 0 for w in row))
                self.assertAlmostEqual(sum(row), 1.0, places=9)

    def test_all_demo_tokens_map_to_valid_sector_and_cover_all_sectors(self):
        covered = set()
        for symbol, token in TOKENS.items():
            with self.subTest(symbol=symbol):
                self.assertIn(token.sector, WEIGHTS)
                covered.add(token.sector)
        self.assertEqual(covered, set(WEIGHTS.keys()))

    def test_weight_order_aligns_with_engine_model_keys(self):
        models, *_ = evaluate(TOKENS["UNI"])
        self.assertEqual(list(models.keys()), ["So sánh ngành", "NVT", "DCF"])


class SpreadCalculationAndBoundaryTests(unittest.TestCase):
    def test_spread_formula_and_labels_on_demo_tokens(self):
        expected_labels = {
            "UNI": "Cao hơn vùng giá ước tính",
            "AAVE": "Trong vùng giá ước tính",
            "ETH": "Cao hơn vùng giá ước tính",
            "LINK": "Chưa đủ dữ liệu",
        }
        for symbol, expected_label in expected_labels.items():
            with self.subTest(symbol=symbol):
                token = TOKENS[symbol]
                _, _, _, _, fair, spread = evaluate(token)
                if symbol == "LINK":
                    self.assertIsNone(fair)
                    self.assertIsNone(spread)
                else:
                    self.assertIsNotNone(fair)
                    self.assertIsNotNone(spread)
                    expected_spread = (token.price - fair) / fair * 100
                    self.assertAlmostEqual(spread, expected_spread, places=9)
                self.assertEqual(classify_spread(spread, fair), expected_label)

    def test_spread_classification_four_regions_and_exact_endpoints(self):
        cases = [
            (-50.0, 10.0, "Thấp hơn vùng giá ước tính"),
            (-20.01, 10.0, "Thấp hơn vùng giá ước tính"),
            (-20.0, 10.0, "Trong vùng giá ước tính"),
            (0.0, 10.0, "Trong vùng giá ước tính"),
            (20.0, 10.0, "Trong vùng giá ước tính"),
            (20.01, 10.0, "Cao hơn vùng giá ước tính"),
            (50.0, 10.0, "Cao hơn vùng giá ước tính"),
            (50.01, 10.0, "Cao hơn nhiều so với vùng ước tính"),
            (None, 10.0, "Chưa đủ dữ liệu"),
            (15.0, None, "Chưa đủ dữ liệu"),
            (None, None, "Chưa đủ dữ liệu"),
        ]
        for spread, fair, expected in cases:
            with self.subTest(spread=spread, fair=fair):
                self.assertEqual(classify_spread(spread, fair), expected)

    def test_engine_produces_spread_across_all_four_regions(self):
        # Tạo token mẫu có tỷ lệ FDV / Market Cap <= 1.5 (penalty = 0) để điều khiển chính xác Spread.
        base_token = Token("Test", "DEX", 10.0, 1000.0, 10.0, 100.0, 500.0, 20.0, 5.0)
        _, _, _, _, fair_ref, _ = evaluate(base_token)
        self.assertIsNotNone(fair_ref)

        multipliers = [
            (0.75, "Thấp hơn vùng giá ước tính"),          # -25%
            (1.00, "Trong vùng giá ước tính"),             # 0%
            (1.30, "Cao hơn vùng giá ước tính"),           # +30%
            (1.60, "Cao hơn nhiều so với vùng ước tính"),  # +60%
        ]
        for mult, expected_label in multipliers:
            with self.subTest(multiplier=mult):
                price = fair_ref * mult
                # Giữ fdv = market_cap để penalty luôn bằng 0 và không làm thay đổi fair_ref
                mcap = price * base_token.supply / 1000
                sample = Token(
                    "Test", "DEX", price, base_token.supply, mcap,
                    base_token.volume, base_token.revenue, base_token.ps, base_token.tvl,
                )
                _, _, penalty, _, fair, spread = evaluate(sample)
                self.assertEqual(penalty, 0.0)
                self.assertAlmostEqual(fair, fair_ref, places=9)
                self.assertAlmostEqual(spread, (mult - 1.0) * 100, places=6)
                self.assertEqual(classify_spread(spread, fair), expected_label)


class MissingNvtAndApiContractTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app_api.api)

    def test_api_returns_complete_weights_and_spread_for_demo_tokens(self):
        with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "demo"}):
            for symbol in ("UNI", "AAVE", "ETH", "LINK"):
                with self.subTest(symbol=symbol):
                    resp = self.client.get(f"/api/tokens/{symbol}")
                    self.assertEqual(resp.status_code, 200)
                    body = resp.json()

                    self.assertEqual(set(body["weights"].keys()), set(WEIGHTS.keys()))
                    for sector, row in body["weights"].items():
                        self.assertAlmostEqual(sum(row), 1.0, places=9)

                    if symbol == "LINK":
                        self.assertIsNone(body["models"]["NVT"])
                        self.assertIsNone(body["total"])
                        self.assertIsNone(body["adjusted"])
                        self.assertIsNone(body["fair"])
                        self.assertIsNone(body["spread"])
                        self.assertGreater(body["models"]["So sánh ngành"], 0)
                        self.assertGreater(body["models"]["DCF"], 0)
                    else:
                        self.assertIsNotNone(body["models"]["NVT"])
                        self.assertIsNotNone(body["fair"])
                        self.assertIsNotNone(body["spread"])
                        expected_spread = (body["price"] - body["fair"]) / body["fair"] * 100
                        self.assertAlmostEqual(body["spread"], expected_spread, places=6)

    def test_summary_endpoint_returns_all_four_tokens(self):
        with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "demo"}):
            resp = self.client.get("/api/summary")
            self.assertEqual(resp.status_code, 200)
            items = resp.json()
            self.assertEqual(len(items), 4)
            by_sym = {item["symbol"]: item for item in items}
            self.assertEqual(set(by_sym.keys()), {"UNI", "AAVE", "ETH", "LINK"})
            self.assertIsNone(by_sym["LINK"]["fair"])
            self.assertIsNone(by_sym["LINK"]["spread"])
            self.assertIsNone(by_sym["LINK"]["models"]["NVT"])
            for sym in ("UNI", "AAVE", "ETH"):
                self.assertIsNotNone(by_sym[sym]["fair"])
                self.assertIsNotNone(by_sym[sym]["spread"])


class FrontendWatchlistAndSectorContractTests(unittest.TestCase):
    def setUp(self):
        self.source = FRONTEND_MAIN.read_text(encoding="utf-8")

    def test_frontend_defines_spread_guard_and_four_thresholds(self):
        self.assertIn("const spread = data?.fair == null ? null : data.spread;", self.source)
        for token_snippet in (
            "spread > 50",
            "Cao hơn nhiều so với vùng ước tính",
            "spread > 20",
            "Cao hơn vùng giá ước tính",
            "spread < -20",
            "Thấp hơn vùng giá ước tính",
            "Trong vùng giá ước tính",
            "Chưa đủ dữ liệu",
        ):
            with self.subTest(snippet=token_snippet):
                self.assertIn(token_snippet, self.source)

    def test_frontend_defines_sector_table_missing_nvt_notice_and_watchlist_storage(self):
        for snippet in (
            '["sectors", "So sánh ngành"',
            '["watch", "Danh sách theo dõi"',
            'headers={["Lĩnh vực", "So sánh ngành", "NVT", "DCF"]}',
            "data.models.NVT == null",
            "Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và",
            'localStorage.getItem("br-watch")',
            'localStorage.setItem("br-watch", JSON.stringify(next))',
            "Array.isArray(w)",
        ):
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, self.source)


if __name__ == "__main__":
    unittest.main()
