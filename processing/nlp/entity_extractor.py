"""Named entity extraction for financial tickers and listed companies."""

from __future__ import annotations

import re

from ingestion.common.tickers import COMPANIES, resolve


def extract(text: str) -> list[dict[str, str]]:
    """Extract and deduplicate known stock market tickers from financial text.

    Supports direct ticker symbols (e.g. AAPL, MSFT) and company name / alias matching.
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
            # Match on word boundary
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

    # 2. Token-level fallback for any tickers resolving through dictionary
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

    return found
