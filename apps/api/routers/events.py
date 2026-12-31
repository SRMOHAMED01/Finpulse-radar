from fastapi import APIRouter, HTTPException, Query

from apps.api.repository import filter_news, get_correlations
from apps.api.repository import get_event as get_event_record

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
def list_events(
    ticker: str | None = None,
    sentiment: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    q: str | None = Query(default=None, min_length=1),
):
    articles = filter_news(ticker=ticker, sentiment=sentiment, q=q)
    page = articles[offset:offset + limit]
    event_ids = {article["event_id"] for article in page}
    by_event: dict[str, list[dict]] = {}
    for correlation in get_correlations() if page else []:
        if correlation["event_id"] in event_ids:
            by_event.setdefault(correlation["event_id"], []).append(correlation)
    total = len(articles)
    items = [{**article, "correlations": by_event.get(article["event_id"], [])} for article in page]
    return {"warning": "Temporal association is not evidence of causation.", "items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{event_id}")
def get_event(event_id: str):
    article = get_event_record(event_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Event not found")
    correlations = get_correlations(event_id=event_id)
    return {**article, "correlations": correlations, "warning": "Temporal association is not evidence of causation."}
