from fastapi import APIRouter

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(q: str, ticker: str | None = None, limit: int = 10):
    return {"q": q, "ticker": ticker, "limit": limit, "hits": []}
