from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator

from apps.api.repository import get_prices as get_prices_from_repo
from apps.api.repository import ingest_price


router = APIRouter(prefix="/prices", tags=["prices"])


class PriceIngestRequest(BaseModel):
    ticker: str = Field(..., min_length=1, description="Ticker symbol, e.g., AAPL")
    ts: str = Field(..., description="ISO-8601 UTC timestamp")
    open: float = Field(..., gt=0)
    high: float = Field(..., gt=0)
    low: float = Field(..., gt=0)
    close: float = Field(..., gt=0)
    volume: float = Field(..., ge=0)
    currency: str | None = None
    source: str = "api"

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("ts")
    @classmethod
    def validate_timestamp(cls, value: str) -> str:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("ts must be an ISO 8601 timestamp") from exc
        if parsed.tzinfo is None:
            raise ValueError("ts must include a timezone")
        return value

    @model_validator(mode="after")
    def validate_ohlcv(self):
        if self.high < self.low:
            raise ValueError("high must be greater than or equal to low")
        if self.high < max(self.open, self.close) or self.low > min(self.open, self.close):
            raise ValueError("OHLC values must remain within high/low")
        return self


def _parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed


@router.post("", status_code=201)
def create_price(record: PriceIngestRequest):
    row = record.model_dump()
    ingest_price(row)
    return {"status": "ingested", "record": row}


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
