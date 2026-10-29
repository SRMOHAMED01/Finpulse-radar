from ingestion.common.tickers import resolve


def extract(text: str):
    found = []
    if not text:
        return found
    words = text.split()
    for w in words:
        t = resolve(w.strip(".,:;()"))
        if t:
            found.append({"ticker": t, "mention": w, "sentence": text})
    # dedupe by ticker
    seen = set()
    out = []
    for f in found:
        if f["ticker"] in seen:
            continue
        seen.add(f["ticker"])
        out.append(f)
    return out
