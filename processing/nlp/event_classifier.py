KEYWORDS = {
    "earnings": ["resultats", "earnings", "chiffre d'affaires", "revenue"],
    "acquisition": ["acquisition", "rachat", "merge"],
    "layoffs": ["licenciement", "suppression", "layoffs"],
    "sanction": ["sanction", "amende", "fine"],
    "partnership": ["partenariat", "partnership", "alliance"],
}


def classify(text: str) -> dict:
    text_l = (text or "").lower()
    for etype, words in KEYWORDS.items():
        for w in words:
            if w in text_l:
                return {"event_type": etype, "matched": w}
    return {"event_type": "other", "matched": None}
