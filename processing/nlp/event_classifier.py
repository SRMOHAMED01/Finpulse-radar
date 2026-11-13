"""Rule-based financial event classification for news enrichment."""

from __future__ import annotations

import re

KEYWORDS = {
    "earnings": ["earnings", "résultats", "resultats", "chiffre d'affaires", "revenue", "profit", "guidance"],
    "acquisition": ["acquisition", "rachat", "merge", "merger", "buyout", "takeover"],
    "layoffs": ["layoff", "layoffs", "licenciement", "licenciements", "job cuts", "suppression de postes"],
    "sanction": ["sanction", "sanctions", "amende", "fine", "penalty", "investigation"],
    "partnership": ["partnership", "partenariat", "alliance", "collaboration", "joint venture"],
    "product": ["launch", "lancement", "product", "produit", "release", "unveil"],
    "market": ["ipo", "dividend", "dividende", "split", "buyback", "rachat d'actions"],
}


def classify(text: str) -> dict:
    """Return the dominant event type and matched evidence from text."""
    text_l = (text or "").lower()
    best_type = "other"
    best_matches: list[str] = []
    for event_type, words in KEYWORDS.items():
        matches = [word for word in words if re.search(rf"\b{re.escape(word.lower())}\b", text_l)]
        if len(matches) > len(best_matches):
            best_type = event_type
            best_matches = matches
    return {
        "event_type": best_type,
        "matched": best_matches[0] if best_matches else None,
        "matches": best_matches,
    }

