from fastapi import APIRouter

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
def list_events(ticker: str | None = None, limit: int = 20, offset: int = 0):
    return {"warning": "correlation, not causation", "items": [], "limit": limit, "offset": offset, "ticker": ticker}


@router.get("/{event_id}")
def get_event(event_id: str):
    return {"event_id": event_id, "warning": "correlation, not causation"}
