import math
import os
import re
import sys
from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

import api as app_api  # noqa: E402
from data.demo import TOKENS, Token  # noqa: E402
from data.provider import _normalize_market_chart, illustrative_history  # noqa: E402
from valuation.engine import evaluate  # noqa: E402

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _make_token(*, price: float, supply: float, fdv: float, volume: float | None = 100.0) -> Token:
    return Token(
        name="Sample",
        sector="DEX",
        price=price,
        supply=supply,
        fdv=fdv,
        volume=volume,
        revenue=500.0,
        ps=20.0,
        tvl=2.0,
    )


class TestPriceHistory90Days:
    @pytest.mark.parametrize("symbol", ["UNI", "AAVE", "ETH", "LINK"])
    def test_illustrative_history_length_dates_and_positive_prices(self, symbol: str):
        base_price = TOKENS[symbol].price
        history = illustrative_history(symbol, base_price)

        assert len(history) == 90

        parsed_dates: list[date] = []
        for point in history:
            assert set(point.keys()) == {"date", "price"}
            assert isinstance(point["date"], str)
            assert DATE_PATTERN.match(point["date"])
            parsed_dates.append(date.fromisoformat(point["date"]))

            price = point["price"]
            assert isinstance(price, (int, float))
            assert not isinstance(price, bool)
            assert math.isfinite(price)
            assert price > 0

        assert all(parsed_dates[i] < parsed_dates[i + 1] for i in range(len(parsed_dates) - 1))
        assert history[-1]["price"] == pytest.approx(round(base_price, 2))

    @pytest.mark.parametrize("days", [7, 30, 90])
    def test_history_slicing_for_chart_windows(self, days: int):
        history = illustrative_history("UNI", TOKENS["UNI"].price)
        window = history[-days:]

        assert len(window) == days
        assert window[-1] == history[-1]
        assert all(window[i]["date"] < window[i + 1]["date"] for i in range(len(window) - 1))

    def test_normalize_market_chart_filters_invalid_and_caps_90_days(self):
        base_ms = 1_760_000_000_000
        raw_prices = [[base_ms + i * 86_400_000, 10.0 + i * 0.1] for i in range(100)]
        raw_prices.append([base_ms + 101 * 86_400_000, -5.0])
        raw_prices.append([base_ms + 102 * 86_400_000, None])

        normalized = _normalize_market_chart(raw_prices)
        assert len(normalized) == 90
        assert all(p["price"] > 0 for p in normalized)
        assert all(normalized[i]["date"] < normalized[i + 1]["date"] for i in range(len(normalized) - 1))


class TestDilutionPenalty:
    @pytest.mark.parametrize(
        ("ratio", "expected_penalty"),
        [
            (0.5, 0.0),
            (1.0, 0.0),
            (1.5, 0.0),
            (2.0, 0.10),
            (2.5, 0.20),
            (3.0, 0.30),
            (3.5, 0.40),
            (5.0, 0.40),
            (10.0, 0.40),
        ],
    )
    def test_dilution_penalty_equivalence_and_boundaries(self, ratio: float, expected_penalty: float):
        # price = 10.0, supply = 100.0 (triệu) => Market Cap = 1.0 tỷ USD => FDV = ratio (tỷ USD)
        token = _make_token(price=10.0, supply=100.0, fdv=ratio)
        _, combined, penalty, adjusted, fair, _ = evaluate(token)

        assert penalty == pytest.approx(expected_penalty, abs=1e-9)
        assert 0.0 <= penalty <= 0.40
        assert adjusted == pytest.approx(combined * (1.0 - penalty), rel=1e-9)
        assert fair == pytest.approx(adjusted * 1000 / token.supply, rel=1e-9)

    def test_zero_fdv_produces_zero_penalty_without_error(self):
        token = _make_token(price=10.0, supply=100.0, fdv=0.0)
        _, _, penalty, adjusted, fair, _ = evaluate(token)

        assert penalty == 0.0
        assert adjusted is not None and adjusted > 0
        assert fair is not None and fair > 0

    @pytest.mark.parametrize(
        ("price", "supply"),
        [
            (0.0, 100.0),
            (10.0, 0.0),
        ],
    )
    def test_zero_price_or_supply_raises_zero_division_in_current_engine(self, price: float, supply: float):
        # Ghi nhận hành vi hiện tại của engine.py (chưa có guard khi price == 0 hoặc supply == 0)
        token = _make_token(price=price, supply=supply, fdv=1.0)
        with pytest.raises(ZeroDivisionError):
            evaluate(token)

    def test_demo_tokens_dilution_and_link_null_behavior(self):
        for symbol, token in TOKENS.items():
            _, combined, penalty, adjusted, fair, spread = evaluate(token)
            market_cap = token.price * token.supply / 1000
            expected = min(0.40, max(0.0, (token.fdv / market_cap - 1.5) / 5))
            assert penalty == pytest.approx(expected, abs=1e-9)
            assert 0.0 <= penalty <= 0.40

            if symbol == "LINK":
                assert combined is None
                assert adjusted is None
                assert fair is None
                assert spread is None
            else:
                assert fair is not None and fair > 0
                assert spread == pytest.approx((token.price / fair - 1) * 100, rel=1e-9)


class TestOverviewApiIntegration:
    @pytest.fixture
    def client(self):
        return TestClient(app_api.api)

    @pytest.mark.parametrize("symbol", ["UNI", "AAVE", "ETH", "LINK"])
    def test_token_endpoint_contract_for_overview_and_dilution(self, client: TestClient, symbol: str):
        required_keys = {
            "symbol",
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
        }
        with patch.dict(os.environ, {"BLOCKCHAIN_R_DATA_MODE": "demo"}):
            response = client.get(f"/api/tokens/{symbol}")

        assert response.status_code == 200
        body = response.json()
        assert required_keys.issubset(body.keys())
        assert body["symbol"] == symbol

        assert 0.0 <= body["penalty"] <= 0.40

        history = body["history"]
        assert len(history) == 90
        assert all(DATE_PATTERN.match(p["date"]) and p["price"] > 0 for p in history)
        assert all(history[i]["date"] < history[i + 1]["date"] for i in range(len(history) - 1))

        if symbol == "LINK":
            assert body["fair"] is None
            assert body["spread"] is None
        else:
            assert body["fair"] > 0
            assert body["spread"] == pytest.approx((body["price"] / body["fair"] - 1) * 100, rel=1e-9)
