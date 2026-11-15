COMPANIES = {
    "AAPL": {"name": "Apple Inc.", "aliases": ["apple", "apple inc", "aapl"]},
    "MSFT": {"name": "Microsoft Corporation", "aliases": ["microsoft", "msft"]},
    "GOOGL": {"name": "Alphabet Inc.", "aliases": ["google", "alphabet", "googl", "goog"]},
    "AMZN": {"name": "Amazon.com Inc.", "aliases": ["amazon", "amzn"]},
    "TSLA": {"name": "Tesla Inc.", "aliases": ["tesla", "tsla"]},
    "META": {"name": "Meta Platforms Inc.", "aliases": ["meta", "facebook", "fb"]},
    "NVDA": {"name": "NVIDIA Corporation", "aliases": ["nvidia", "nvda"]},
    "NFLX": {"name": "Netflix Inc.", "aliases": ["netflix", "nflx"]},
    "JPM": {"name": "JPMorgan Chase & Co.", "aliases": ["jpmorgan", "jp morgan", "jpm"]},
    "BAC": {"name": "Bank of America Corp.", "aliases": ["bank of america", "bofa", "bac"]},
    "GS": {"name": "Goldman Sachs Group Inc.", "aliases": ["goldman sachs", "goldman", "gs"]},
    "XOM": {"name": "Exxon Mobil Corporation", "aliases": ["exxon", "exxon mobil", "xom"]},
    "INTC": {"name": "Intel Corporation", "aliases": ["intel", "intc"]},
    "AMD": {"name": "Advanced Micro Devices Inc.", "aliases": ["amd", "advanced micro devices"]},
    "ORCL": {"name": "Oracle Corporation", "aliases": ["oracle", "orcl"]},
}


def resolve(name: str):
    if not name:
        return None
    n = name.strip().lower()
    for ticker, info in COMPANIES.items():
        if n == ticker.lower():
            return ticker
        if n == info["name"].lower():
            return ticker
        if n in [a.lower() for a in info.get("aliases", [])]:
            return ticker
    return None
