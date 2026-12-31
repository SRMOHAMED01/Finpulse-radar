"""Named entity extraction for financial tickers and listed companies."""

from __future__ import annotations

import re

from ingestion.common.tickers import COMPANIES, resolve

# Extended ticker patterns for financial text
TICKER_PATTERNS = [
    r"\$([A-Z]{1,5})\b",           # $AAPL, $MSFT
    r"\b([A-Z]{1,5})\s+(?:stock|shares?|equity)\b",  # AAPL stock
    r"\b(?:NYSE|NASDAQ|LSE|TSX)\s*:\s*([A-Z]{1,5})\b",  # NYSE: AAPL
    r"\b([A-Z]{1,5})\.(?:US|TO|L|PA)\b",  # AAPL.US, MSFT.TO
]


def _extract_ticker_patterns(text: str, seen: set[str], found: list[dict[str, str]]) -> None:
    """Extract tickers using regex patterns common in financial text."""
    for pattern in TICKER_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            ticker = match.group(1).upper()
            if resolve(ticker) and ticker not in seen:
                seen.add(ticker)
                found.append({
                    "ticker": ticker,
                    "mention": match.group(0),
                    "sentence": text,
                })


def _extract_currencies_and_pct(text: str) -> list[dict[str, str]]:
    """Extract currency amounts and percentages for context."""
    entities = []
    # Currency amounts: $1.2B, $500M, $100K, $42.50, €100M, £50K
    for match in re.finditer(r"([$€£¥])\s*(\d+(?:[.,]\d+)?)\s*([BMK]?)", text):
        entities.append({
            "type": "currency",
            "value": match.group(2),
            "unit": match.group(3) or "",
            "symbol": match.group(1),
            "mention": match.group(0),
            "sentence": text,
        })
    # Percentages: 5%, 12.5%, -3.2%
    for match in re.finditer(r"([+-]?\d+(?:[.,]\d+)?)\s*%", text):
        entities.append({
            "type": "percentage",
            "value": match.group(1),
            "mention": match.group(0),
            "sentence": text,
        })
    return entities


def extract(text: str) -> list[dict[str, str]]:
    """Extract and deduplicate known stock market tickers from financial text.

    Supports direct ticker symbols (e.g. AAPL, MSFT), company name / alias matching,
    and common financial text patterns ($AAPL, NYSE: AAPL, etc.).
    """
    if not text:
        return []

    found = []
    seen = set()

    # 1. Multi-word and exact company name/alias scanning
    text_lower = text.lower()
    for ticker, info in COMPANIES.items():
        aliases = [ticker.lower(), info["name"].lower()] + [a.lower() for a in info.get("aliases", [])]
        for alias in aliases:
            pattern = rf"\b{re.escape(alias)}\b"
            match = re.search(pattern, text_lower)
            if match and ticker not in seen:
                seen.add(ticker)
                found.append({
                    "ticker": ticker,
                    "mention": text[match.start():match.end()],
                    "sentence": text,
                })
                break

    # 2. Financial text patterns ($AAPL, NYSE: AAPL, etc.)
    _extract_ticker_patterns(text, seen, found)

    # 3. Token-level fallback for any tickers resolving through dictionary
    tokens = re.findall(r"\b[A-Za-z0-9\.\-]+\b", text)
    for token in tokens:
        resolved = resolve(token)
        if resolved and resolved not in seen:
            seen.add(resolved)
            found.append({
                "ticker": resolved,
                "mention": token,
                "sentence": text,
            })

    # 4. Add currency and percentage entities for richer context
    found.extend(_extract_currencies_and_pct(text))

    return found
