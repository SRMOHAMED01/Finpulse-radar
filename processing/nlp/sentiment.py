"""Financial sentiment analysis module.

Provides fast rule-based polarity scoring tailored to financial terminology,
with support for both English and French financial market press releases.
"""

from __future__ import annotations

import re

# Domain-specific financial sentiment lexicons (Loughran-McDonald inspired)
POSITIVE_SIGNALS = {
    "gain": 0.2, "growth": 0.2, "profit": 0.2, "record": 0.25, "hausse": 0.2,
    "bullish": 0.3, "surge": 0.25, "rally": 0.25, "outperform": 0.3, "beat": 0.2,
    "dividend": 0.15, "upgrade": 0.25, "croissance": 0.2, "benefice": 0.2,
    "rebond": 0.2, "expansion": 0.15, "strong": 0.15,
}

NEGATIVE_SIGNALS = {
    "loss": 0.2, "decline": 0.2, "baisse": 0.2, "chute": 0.25, "perte": 0.25,
    "bearish": 0.3, "plunge": 0.25, "slump": 0.25, "underperform": 0.3, "miss": 0.2,
    "downgrade": 0.25, "bankruptcy": 0.4, "deficit": 0.25, "default": 0.3,
    "recession": 0.3, "layoff": 0.25, "investigation": 0.2, "fail": 0.25,
}

NEGATION_TERMS = {"not", "no", "never", "without", "pas", "non", "aucun", "sans"}


def analyze(text: str) -> dict[str, str | float]:
    """Calculate financial sentiment label and normalized score between -1.0 and 1.0."""
    if not text:
        return {"label": "neutral", "score": 0.0}

    tokens = re.findall(r"\b\w+\b", text.lower())
    score = 0.0
    negated = False

    for index, word in enumerate(tokens):
        if word in NEGATION_TERMS:
            negated = True
            continue

        weight = 0.0
        if word in POSITIVE_SIGNALS:
            weight = POSITIVE_SIGNALS[word]
            score += -weight if negated else weight
        elif word in NEGATIVE_SIGNALS:
            weight = NEGATIVE_SIGNALS[word]
            score += weight if negated else -weight

        # Reset negation after consuming the modified term
        if negated and (word in POSITIVE_SIGNALS or word in NEGATIVE_SIGNALS or index > 0 and tokens[index - 1] in NEGATION_TERMS):
            negated = False

    score = max(-1.0, min(1.0, score))
    label = "positive" if score > 0.1 else "negative" if score < -0.1 else "neutral"

    return {"label": label, "score": round(score, 4)}
