def analyze(text: str) -> dict:
    text_l = (text or "").lower()
    neg_words = ["baisse", "perte", "chute", "decline", "loss"]
    pos_words = ["hausse", "gain", "record", "growth", "profit"]
    score = 0.0
    for w in pos_words:
        if w in text_l:
            score += 0.2
    for w in neg_words:
        if w in text_l:
            score -= 0.2
    score = max(-1.0, min(1.0, score))
    label = "positive" if score > 0.1 else "negative" if score < -0.1 else "neutral"
    return {"label": label, "score": round(score, 4)}
