from dataclasses import asdict
from datetime import date, timedelta
from math import sin
from pathlib import Path
from random import Random

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from data.demo import TOKENS
from valuation.engine import WEIGHTS, evaluate

api = FastAPI(title="Blockchain-R", docs_url="/api/docs")


@api.get("/api/health")
def health():
    return {"status": "ok"}


@api.get("/api/tokens")
def tokens():
    return [{"symbol": s, "name": t.name, "sector": t.sector} for s, t in TOKENS.items()]


def illustrative_history(symbol, price):
    rng = Random(symbol)
    end = date(2026, 12, 4)
    points = []
    for days_ago in range(89, -1, -1):
        variation = .06 * sin(days_ago / 3) + .035 * sin(days_ago / 1.3) + rng.uniform(-.018, .018)
        value = price * (1 - .002 * days_ago + variation) if days_ago else price
        points.append({"date": (end - timedelta(days=days_ago)).isoformat(), "price": round(value, 2)})
    return points


@api.get("/api/tokens/{symbol}")
def valuation(symbol: str):
    symbol = symbol.upper()
    if symbol not in TOKENS:
        raise HTTPException(404, "Không tìm thấy token")
    token = TOKENS[symbol]
    models, total, penalty, adjusted, fair, spread = evaluate(token)
    return {**asdict(token), "symbol": symbol, "models": models, "total": total,
            "penalty": penalty, "adjusted": adjusted, "fair": fair, "spread": spread,
            "weights": WEIGHTS, "history": illustrative_history(symbol, token.price), "demo": True}


static = Path(__file__).resolve().parent.parent / "static"
if static.is_dir():
    api.mount("/", StaticFiles(directory=static, html=True), name="frontend")
