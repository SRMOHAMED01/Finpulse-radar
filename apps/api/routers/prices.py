from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException

from apps.api.repository import read_table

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
    candles = [
        row for row in read_table("silver", "market_prices.jsonl")
        if row.get("ticker", "").upper() == ticker.upper()
    ]
    if start_dt:
        candles = [row for row in candles if _parse_timestamp(row["ts"]) >= start_dt]
    if end_dt:
        candles = [row for row in candles if _parse_timestamp(row["ts"]) <= end_dt]
    candles.sort(key=lambda row: row["ts"])
    return {"ticker": ticker.upper(), "start": start, "end": end, "candles": candles}
