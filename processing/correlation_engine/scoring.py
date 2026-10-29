def relevance_score(minutes_after: float, ret: float, volume_z: float, sentiment: float) -> dict:
    time_prox = 1.0 / (1.0 + abs(minutes_after) / 60.0)
    amp = min(abs(ret) * 10.0, 1.0)
    vol = min(abs(volume_z) / 5.0, 1.0)
    sent = min(abs(sentiment), 1.0)
    components = {
        "time_proximity": round(time_prox, 4),
        "amplitude": round(amp, 4),
        "volume_anomaly": round(vol, 4),
        "sentiment_strength": round(sent, 4),
    }
    score = 0.35 * time_prox + 0.25 * amp + 0.2 * vol + 0.2 * sent
    # coherence bonus: negative sentiment + negative return (or positive+positive)
    if sentiment * ret > 0:
        score += 0.1
    return {"score": round(score, 4), "components": components}
