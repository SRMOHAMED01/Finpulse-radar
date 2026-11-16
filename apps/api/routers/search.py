from fastapi import APIRouter, Query

from apps.api.repository import search_news

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(q: str = Query(min_length=1), ticker: str | None = None, limit: int = Query(default=10, ge=1, le=100)):
    hits = search_news(q, ticker=ticker, limit=limit)
    return {"q": q, "ticker": ticker.upper() if ticker else None, "limit": limit, "total": len(hits), "hits": hits}
