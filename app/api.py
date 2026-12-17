from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from data.demo import TOKENS
from data.provider import default_provider, illustrative_history
from valuation.engine import WEIGHTS, evaluate

api = FastAPI(title="Blockchain-R", docs_url="/api/docs")


@api.get("/api/health")
def health():
    return {"status": "ok"}


@api.get("/api/tokens")
def tokens():
    return [{"symbol": s, "name": t.name, "sector": t.sector} for s, t in TOKENS.items()]


@api.get("/api/summary")
def summary(refresh: bool = False):
    items = []
    for symbol in TOKENS:
        bundle = default_provider.get_token_bundle(symbol, force_refresh=refresh)
        token = bundle.token
        models, total, penalty, adjusted, fair, spread = evaluate(token)
        items.append({
            "symbol": symbol,
            "name": token.name,
            "sector": token.sector,
            "price": token.price,
            "supply": token.supply,
            "fdv": token.fdv,
            "models": models,
            "total": total,
            "penalty": penalty,
            "adjusted": adjusted,
            "fair": fair,
            "spread": spread,
            "demo": bundle.demo,
            "data_status": bundle.data_status,
            "updated_at": bundle.updated_at,
        })
    return items


@api.get("/api/tokens/{symbol}")
def valuation(symbol: str, refresh: bool = False):
    symbol = symbol.upper()
    if symbol not in TOKENS:
        raise HTTPException(404, "Không tìm thấy token")
    bundle = default_provider.get_token_bundle(symbol, force_refresh=refresh)
    token = bundle.token
    models, total, penalty, adjusted, fair, spread = evaluate(token)
    return {
        **asdict(token),
        "symbol": symbol,
        "models": models,
        "total": total,
        "penalty": penalty,
        "adjusted": adjusted,
        "fair": fair,
        "spread": spread,
        "weights": WEIGHTS,
        "history": bundle.history,
        "demo": bundle.demo,
        "data_status": bundle.data_status,
        "updated_at": bundle.updated_at,
        "sources": bundle.sources,
    }


static = Path(__file__).resolve().parent.parent / "static"
if static.is_dir():
    api.mount("/", StaticFiles(directory=static, html=True), name="frontend")
