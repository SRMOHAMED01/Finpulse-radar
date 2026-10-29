COMPANIES = {
    "AAPL": {"name": "Apple Inc.", "aliases": ["apple", "apple inc", "aapl"]},
    "MSFT": {"name": "Microsoft Corporation", "aliases": ["microsoft", "msft"]},
    "GOOGL": {"name": "Alphabet Inc.", "aliases": ["google", "alphabet", "googl", "goog"]},
    "AMZN": {"name": "Amazon.com Inc.", "aliases": ["amazon", "amzn"]},
    "TSLA": {"name": "Tesla Inc.", "aliases": ["tesla", "tsla"]},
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
