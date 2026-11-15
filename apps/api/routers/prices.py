from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException

from apps.api.repository import get_prices as get_prices_from_repo

router = APIRouter(prefix="/prices", tags=["prices"])


def _parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed


@router.get("/{ticker}")
def get_prices(ticker: str, start: str | None = None, end: str | None = None):
    try:
        start_dt = _parse_timestamp(start) if start else None
        end_dt = _parse_timestamp(end) if end else None
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="start/end must be ISO 8601 timestamps") from exc
    if start_dt and end_dt and start_dt > end_dt:
        raise HTTPException(status_code=422, detail="start must not be later than end")
    candles = get_prices_from_repo(ticker, start=start, end=end)
    candles.sort(key=lambda row: str(row.get("ts", "")))
    return {"ticker": ticker.upper(), "start": start, "end": end, "candles": candles}
