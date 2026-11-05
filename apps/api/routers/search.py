from fastapi import APIRouter, Query

from apps.api.repository import read_table

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(q: str = Query(min_length=1), ticker: str | None = None, limit: int = Query(default=10, ge=1, le=100)):
    query = q.strip().casefold()
    if not query:
        return {"q": q, "ticker": ticker, "limit": limit, "total": 0, "hits": []}
    articles = read_table("silver", "news.jsonl")
    if ticker:
        wanted = ticker.upper()
        articles = [a for a in articles if wanted in {e["ticker"] for e in a.get("entities", [])}]
    hits = [
        article for article in articles
        if query in f"{article.get('title', '')} {article.get('body', '')}".casefold()
    ]
    hits.sort(key=lambda item: item.get("published_at", ""), reverse=True)
    return {"q": q, "ticker": ticker.upper() if ticker else None, "limit": limit, "total": len(hits), "hits": hits[:limit]}
