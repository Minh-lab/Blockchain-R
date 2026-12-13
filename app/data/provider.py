from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from math import sin
from random import Random
from typing import Any

import httpx

from data.cache import LocalFileCache
from data.demo import TOKENS, Token

COINGECKO_BASE = "https://api.coingecko.com/api/v3"
DEFILLAMA_BASE = "https://api.llama.fi"
HTTP_TIMEOUT = 8.0
HTTP_HEADERS = {
    "User-Agent": "Blockchain-R/1.0",
    "Accept": "application/json",
}

EXTERNAL_SOURCES: dict[str, dict[str, str | None]] = {
    "UNI": {
        "coingecko_id": "uniswap",
        "defillama_protocol": "uniswap",
        "defillama_chain": None,
        "defillama_dex": "uniswap",
    },
    "AAVE": {
        "coingecko_id": "aave",
        "defillama_protocol": "aave",
        "defillama_chain": None,
        "defillama_dex": None,
    },
    "ETH": {
        "coingecko_id": "ethereum",
        "defillama_protocol": "ethereum",
        "defillama_chain": "Ethereum",
        "defillama_dex": None,
    },
    "LINK": {
        "coingecko_id": "chainlink",
        "defillama_protocol": "chainlink",
        "defillama_chain": None,
        "defillama_dex": None,
    },
}


@dataclass(frozen=True)
class TokenBundle:
    token: Token
    history: list[dict[str, Any]]
    demo: bool
    data_status: str
    updated_at: str | None
    sources: dict[str, str]


def illustrative_history(symbol: str, price: float) -> list[dict[str, Any]]:
    rng = Random(symbol)
    end = date(2026, 12, 4)
    points = []
    for days_ago in range(89, -1, -1):
        variation = 0.06 * sin(days_ago / 3) + 0.035 * sin(days_ago / 1.3) + rng.uniform(-0.018, 0.018)
        value = price * (1 - 0.002 * days_ago + variation) if days_ago else price
        points.append({"date": (end - timedelta(days=days_ago)).isoformat(), "price": round(value, 2)})
    return points


def _demo_bundle(symbol: str) -> TokenBundle:
    base = TOKENS[symbol]
    sources = {
        "price": "Dữ liệu minh họa",
        "supply": "Dữ liệu minh họa",
        "fdv": "Dữ liệu minh họa",
        "revenue": "Dữ liệu minh họa",
        "tvl": "Thiếu dữ liệu" if base.tvl is None else "Dữ liệu minh họa",
        "volume": "Thiếu dữ liệu" if base.volume is None else "Dữ liệu minh họa",
        "history": "Mô phỏng 90 ngày",
    }
    return TokenBundle(
        token=base,
        history=illustrative_history(symbol, base.price),
        demo=True,
        data_status="demo",
        updated_at=None,
        sources=sources,
    )


def _positive_float(value: Any) -> float | None:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    return num if num > 0 else None


def _get_json(client: httpx.Client, url: str, params: dict[str, Any] | None = None) -> Any:
    response = client.get(url, params=params, headers=HTTP_HEADERS, timeout=HTTP_TIMEOUT)
    response.raise_for_status()
    return response.json()


def _normalize_market_chart(raw_prices: list[list[Any]]) -> list[dict[str, Any]]:
    by_day: dict[str, float] = {}
    for item in raw_prices:
        if not isinstance(item, list) or len(item) < 2:
            continue
        ts_ms = _positive_float(item[0])
        price = _positive_float(item[1])
        if ts_ms is None or price is None:
            continue
        day = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).date().isoformat()
        by_day[day] = round(price, 2)
    ordered = [{"date": day, "price": by_day[day]} for day in sorted(by_day)]
    return ordered[-90:]


class MarketDataProvider:
    """Thu thập, chuẩn hóa và lưu đệm dữ liệu thị trường từ CoinGecko và DeFiLlama."""

    def __init__(self, cache: LocalFileCache | None = None, client: httpx.Client | None = None):
        self.cache = cache or LocalFileCache()
        self._client = client

    def _fetch_coingecko_markets(self, client: httpx.Client, *, force_refresh: bool = False) -> dict[str, dict[str, Any]]:
        cache_key = "coingecko_markets"
        if not force_refresh:
            cached = self.cache.get(cache_key)
            if cached and isinstance(cached.data, dict):
                return cached.data

        ids = ",".join(meta["coingecko_id"] for meta in EXTERNAL_SOURCES.values() if meta["coingecko_id"])
        try:
            rows = _get_json(
                client,
                f"{COINGECKO_BASE}/coins/markets",
                params={"vs_currency": "usd", "ids": ids},
            )
            if isinstance(rows, list) and rows:
                mapped = {str(row["id"]): row for row in rows if isinstance(row, dict) and "id" in row}
                if mapped:
                    self.cache.set(cache_key, mapped)
                    return mapped
        except (httpx.HTTPError, ValueError):
            pass

        stale = self.cache.get(cache_key, allow_stale=True)
        return stale.data if stale and isinstance(stale.data, dict) else {}

    def _fetch_coingecko_history(self, client: httpx.Client, coin_id: str) -> list[dict[str, Any]]:
        try:
            payload = _get_json(
                client,
                f"{COINGECKO_BASE}/coins/{coin_id}/market_chart",
                params={"vs_currency": "usd", "days": 90, "interval": "daily"},
            )
            if isinstance(payload, dict) and isinstance(payload.get("prices"), list):
                return _normalize_market_chart(payload["prices"])
        except (httpx.HTTPError, ValueError):
            pass
        return []

    def _fetch_defillama_tvl(self, client: httpx.Client, meta: dict[str, str | None]) -> float | None:
        chain_name = meta.get("defillama_chain")
        protocol_slug = meta.get("defillama_protocol")
        try:
            if chain_name:
                chains = _get_json(client, f"{DEFILLAMA_BASE}/v2/chains")
                if isinstance(chains, list):
                    match = next((c for c in chains if isinstance(c, dict) and c.get("name") == chain_name), None)
                    val = _positive_float(match.get("tvl")) if match else None
                    return round(val / 1e9, 4) if val is not None else None
            if protocol_slug and protocol_slug != "chainlink":
                raw = _get_json(client, f"{DEFILLAMA_BASE}/tvl/{protocol_slug}")
                val = _positive_float(raw)
                return round(val / 1e9, 4) if val is not None else None
        except (httpx.HTTPError, ValueError):
            return None
        return None

    def _fetch_defillama_revenue(self, client: httpx.Client, protocol_slug: str | None) -> float | None:
        if not protocol_slug:
            return None
        for data_type in ("dailyRevenue", "dailyFees"):
            try:
                payload = _get_json(
                    client,
                    f"{DEFILLAMA_BASE}/summary/fees/{protocol_slug}",
                    params={"dataType": data_type},
                )
                if isinstance(payload, dict):
                    total_30d = _positive_float(payload.get("total30d"))
                    if total_30d is not None:
                        return round(total_30d * 12 / 1e6, 2)
            except (httpx.HTTPError, ValueError):
                continue
        return None

    def _fetch_defillama_dex_volume(self, client: httpx.Client, dex_slug: str | None) -> float | None:
        if not dex_slug:
            return None
        try:
            payload = _get_json(client, f"{DEFILLAMA_BASE}/summary/dexs/{dex_slug}")
            if isinstance(payload, dict):
                vol_24h = _positive_float(payload.get("total24h"))
                if vol_24h is not None:
                    return round(vol_24h / 1e6, 2)
                vol_30d = _positive_float(payload.get("total30d"))
                if vol_30d is not None:
                    return round((vol_30d / 30) / 1e6, 2)
        except (httpx.HTTPError, ValueError):
            return None
        return None

    def _bundle_from_payload(self, payload: dict[str, Any], *, data_status: str, updated_at: str) -> TokenBundle:
        token = Token(**payload["token"])
        return TokenBundle(
            token=token,
            history=payload["history"],
            demo=False,
            data_status=data_status,
            updated_at=updated_at,
            sources=payload["sources"],
        )

    def get_token_bundle(self, symbol: str, *, force_refresh: bool = False) -> TokenBundle:
        symbol = symbol.upper()
        if symbol not in TOKENS:
            raise KeyError(symbol)

        mode = os.getenv("BLOCKCHAIN_R_DATA_MODE", "live").strip().lower()
        if mode == "demo":
            return _demo_bundle(symbol)

        cache_key = f"token_{symbol}"
        if not force_refresh:
            cached = self.cache.get(cache_key)
            if cached and isinstance(cached.data, dict):
                return self._bundle_from_payload(cached.data, data_status="cache", updated_at=cached.updated_at)

        meta = EXTERNAL_SOURCES[symbol]
        base = TOKENS[symbol]

        own_client = self._client is None
        client = self._client or httpx.Client()
        try:
            markets = self._fetch_coingecko_markets(client, force_refresh=force_refresh)
            coin_id = meta["coingecko_id"]
            market_row = markets.get(coin_id) if coin_id else None

            price = _positive_float(market_row.get("current_price")) if market_row else None
            supply_raw = _positive_float(market_row.get("circulating_supply")) if market_row else None
            fdv_raw = _positive_float(market_row.get("fully_diluted_valuation")) if market_row else None

            supply = round(supply_raw / 1e6, 4) if supply_raw is not None else None
            fdv = round(fdv_raw / 1e9, 4) if fdv_raw is not None else None

            tvl = self._fetch_defillama_tvl(client, meta)
            revenue = self._fetch_defillama_revenue(client, meta.get("defillama_protocol"))
            dex_volume = self._fetch_defillama_dex_volume(client, meta.get("defillama_dex"))
            history = self._fetch_coingecko_history(client, coin_id) if coin_id else []
        finally:
            if own_client:
                client.close()

        has_live_data = any(v is not None for v in (price, supply, fdv, tvl, revenue, dex_volume)) or bool(history)
        if not has_live_data:
            stale = self.cache.get(cache_key, allow_stale=True)
            if stale and isinstance(stale.data, dict):
                return self._bundle_from_payload(stale.data, data_status="stale_cache", updated_at=stale.updated_at)
            return _demo_bundle(symbol)

        resolved_price = round(price, 4) if price is not None else base.price
        resolved_supply = supply if supply is not None else base.supply
        resolved_fdv = fdv if fdv is not None else base.fdv
        resolved_revenue = revenue if revenue is not None else base.revenue

        # Giữ nguyên quy tắc thiếu dữ liệu (None) cho LINK, không thay bằng 0.
        if base.tvl is None:
            resolved_tvl = None
            tvl_source = "Thiếu dữ liệu"
        elif tvl is not None:
            resolved_tvl = tvl
            tvl_source = "DeFiLlama"
        else:
            resolved_tvl = base.tvl
            tvl_source = "Tham chiếu nội bộ"

        if base.volume is None:
            resolved_volume = None
            volume_source = "Thiếu dữ liệu"
        elif dex_volume is not None:
            resolved_volume = dex_volume
            volume_source = "DeFiLlama DEX"
        else:
            resolved_volume = base.volume
            volume_source = "Tham chiếu nội bộ"

        resolved_history = history if len(history) >= 7 else illustrative_history(symbol, resolved_price)
        history_source = "CoinGecko (90 ngày)" if len(history) >= 7 else "Mô phỏng 90 ngày"

        token = Token(
            name=base.name,
            sector=base.sector,
            price=resolved_price,
            supply=resolved_supply,
            fdv=resolved_fdv,
            volume=resolved_volume,
            revenue=resolved_revenue,
            ps=base.ps,
            tvl=resolved_tvl,
        )
        sources = {
            "price": "CoinGecko" if price is not None else "Tham chiếu nội bộ",
            "supply": "CoinGecko" if supply is not None else "Tham chiếu nội bộ",
            "fdv": "CoinGecko" if fdv is not None else "Tham chiếu nội bộ",
            "revenue": "DeFiLlama (30 ngày × 12)" if revenue is not None else "Tham chiếu nội bộ",
            "tvl": tvl_source,
            "volume": volume_source,
            "history": history_source,
        }

        payload = {
            "token": asdict(token),
            "history": resolved_history,
            "sources": sources,
        }
        updated_at = self.cache.set(cache_key, payload)
        return TokenBundle(
            token=token,
            history=resolved_history,
            demo=False,
            data_status="live",
            updated_at=updated_at,
            sources=sources,
        )


default_provider = MarketDataProvider()
