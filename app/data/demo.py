from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    name: str
    sector: str
    price: float
    supply: float       # Triệu token
    fdv: float          # Tỷ USD
    volume: float | None  # Triệu USD mỗi ngày
    revenue: float      # Triệu USD mỗi năm
    ps: float
    tvl: float | None   # Tỷ USD


TOKENS = {
    "UNI": Token("Uniswap", "DEX", 14.25, 620, 14.25, 157, 560, 19, 4.7),
    "AAVE": Token("Aave", "Lending", 185.4, 15, 2.9664, 65, 210, 18, 12.8),
    "ETH": Token("Ethereum", "Layer 1", 3280, 120, 393.6, 6700, 6200, 23, 52.6),
    "LINK": Token("Chainlink", "Oracle / Infra", 16.9, 650, 16.9, None, 390, 21, None),
}
