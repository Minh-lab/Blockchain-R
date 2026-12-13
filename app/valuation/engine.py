from data.demo import Token


WEIGHTS = {
    "DEX": (.35, .25, .40), "Lending": (.35, .20, .45),
    "Layer 1": (.20, .60, .20), "Oracle / Infra": (.40, .40, .20),
}


def evaluate(token: Token):
    estimates = {
        "So sánh ngành": token.revenue * token.ps / 1000,
        "NVT": None if token.volume is None or token.volume <= 0 else token.volume * 60 / 1000,
        "DCF": token.revenue * 1.03 / (.20 - .03) / 1000,
    }
    ratio = token.fdv / (token.price * token.supply / 1000)
    penalty = min(.40, max(0, (ratio - 1.5) / 5))
    weights = WEIGHTS[token.sector]
    combined = adjusted = fair = spread = None
    if all(value is not None for value in estimates.values()):
        combined = sum(w * v for w, v in zip(weights, estimates.values()))
        adjusted = combined * (1 - penalty)
        fair = adjusted * 1000 / token.supply
        spread = (token.price / fair - 1) * 100
    return estimates, combined, penalty, adjusted, fair, spread
