from fastapi import APIRouter, HTTPException, Query

from apps.api.repository import get_correlations, get_news
from apps.api.repository import get_event as get_event_record

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
def list_events(
    ticker: str | None = None,
    sentiment: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    articles = get_news()
    correlations = get_correlations()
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
    article = get_event_record(event_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Event not found")
    correlations = get_correlations(event_id=event_id)
    return {**article, "correlations": correlations, "warning": "Temporal association is not evidence of causation."}
