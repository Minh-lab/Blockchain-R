"""Kiểm thử mô hình So sánh ngành, DCF, gộp trọng số và giá hợp lý.

Chỉ dùng thư viện chuẩn, không cần cài thêm gói:
    python3 -m unittest discover -s tests -p "test_valuation_models.py" -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

from data.demo import Token  # noqa: E402
from valuation.engine import WEIGHTS, evaluate  # noqa: E402

# Đầu vào được chép cố định để kết quả không đổi khi dữ liệu mẫu trong demo.py thay đổi.
# Thứ tự: name, sector, price, supply, fdv, volume, revenue, ps, tvl
SAMPLES = {
    "UNI": Token("Uniswap", "DEX", 14.25, 620, 14.25, 157, 560, 19, 4.7),
    "AAVE": Token("Aave", "Lending", 185.4, 15, 2.9664, 65, 210, 18, 12.8),
    "ETH": Token("Ethereum", "Layer 1", 3280, 120, 393.6, 6700, 6200, 23, 52.6),
    "LINK": Token("Chainlink", "Oracle / Infra", 16.9, 650, 16.9, None, 390, 21, None),
}


class ModelTests(unittest.TestCase):
    def assert_model(self, name, expected):
        for symbol, value in expected.items():
            with self.subTest(symbol=symbol):
                models = evaluate(SAMPLES[symbol])[0]
                self.assertAlmostEqual(models[name], value, places=2)

    def test_relative_valuation_in_billion_usd(self):
        self.assert_model("So sánh ngành", {"UNI": 10.64, "AAVE": 3.78, "ETH": 142.60, "LINK": 8.19})

    def test_dcf_in_billion_usd(self):
        self.assert_model("DCF", {"UNI": 3.39, "AAVE": 1.27, "ETH": 37.56, "LINK": 2.36})


class CombinedValuationTests(unittest.TestCase):
    def test_sector_weights(self):
        # Thứ tự trong mỗi bộ: So sánh ngành, NVT, DCF
        self.assertEqual(
            WEIGHTS,
            {
                "DEX": (0.35, 0.25, 0.40),
                "Lending": (0.35, 0.20, 0.45),
                "Layer 1": (0.20, 0.60, 0.20),
                "Oracle / Infra": (0.40, 0.40, 0.20),
            },
        )
        for sector, weights in WEIGHTS.items():
            with self.subTest(sector=sector):
                self.assertAlmostEqual(sum(weights), 1.0)

    def test_model_order_matches_weight_order(self):
        models = evaluate(SAMPLES["UNI"])[0]
        self.assertEqual(list(models), ["So sánh ngành", "NVT", "DCF"])

    def test_combined_cap_and_fair_price(self):
        # (vốn hóa gộp, vốn hóa sau pha loãng, giá hợp lý)
        expected = {
            "UNI": (7.44, 7.27, 11.72),
            "AAVE": (2.68, 2.68, 178.37),
            "ETH": (277.23, 277.23, 2310.27),
        }
        for symbol, (total, adjusted, fair) in expected.items():
            with self.subTest(symbol=symbol):
                result = evaluate(SAMPLES[symbol])
                self.assertAlmostEqual(result[1], total, places=2)
                self.assertAlmostEqual(result[3], adjusted, places=2)
                self.assertAlmostEqual(result[4], fair, places=2)

    def test_spread_against_fair_price(self):
        spread = evaluate(SAMPLES["UNI"])[5]
        self.assertAlmostEqual(spread, 21.56, places=2)

    def test_missing_nvt_does_not_combine(self):
        models, total, _, adjusted, fair, spread = evaluate(SAMPLES["LINK"])
        self.assertIsNone(models["NVT"])
        self.assertIsNone(total)
        self.assertIsNone(adjusted)
        self.assertIsNone(fair)
        self.assertIsNone(spread)


if __name__ == "__main__":
    unittest.main()
