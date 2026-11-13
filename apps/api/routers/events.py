from fastapi import APIRouter, HTTPException, Query

from apps.api.repository import read_table

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
def list_events(
    ticker: str | None = None,
    sentiment: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    articles = read_table("silver", "news.jsonl")
    correlations = read_table("gold", "news_market_correlation.jsonl")
    by_event: dict[str, list[dict]] = {}
    for correlation in correlations:
        by_event.setdefault(correlation["event_id"], []).append(correlation)
    if ticker:
        ticker = ticker.upper()
        articles = [a for a in articles if ticker in {e["ticker"] for e in a.get("entities", [])}]
    if sentiment:
        sentiment = sentiment.lower()
        articles = [a for a in articles if a.get("sentiment", {}).get("label") == sentiment]
    articles.sort(key=lambda item: item.get("published_at", ""), reverse=True)
    total = len(articles)
    items = [{**article, "correlations": by_event.get(article["event_id"], [])} for article in articles[offset:offset + limit]]
    return {"warning": "Temporal association is not evidence of causation.", "items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{event_id}")
def get_event(event_id: str):
    article = next((a for a in read_table("silver", "news.jsonl") if a.get("event_id") == event_id), None)
    if article is None:
        raise HTTPException(status_code=404, detail="Event not found")
    correlations = [c for c in read_table("gold", "news_market_correlation.jsonl") if c.get("event_id") == event_id]
    return {**article, "correlations": correlations, "warning": "Temporal association is not evidence of causation."}
