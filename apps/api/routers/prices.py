from fastapi import APIRouter

router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("/{ticker}")
def get_prices(ticker: str, start: str | None = None, end: str | None = None):
    return {"ticker": ticker, "start": start, "end": end, "candles": []}
