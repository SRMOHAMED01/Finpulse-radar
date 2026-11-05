from datetime import datetime, timedelta

WINDOWS = {"5m": timedelta(minutes=5), "1h": timedelta(hours=1), "1d": timedelta(days=1)}


def _price_at(prices, ticker, ts):
    candidates = [p for p in prices if p["ticker"] == ticker and p["ts"] <= ts]
    if not candidates:
        return None
    return max(candidates, key=lambda p: p["ts"])["close"]


def window_return(prices, ticker, t0, delta):
    p0 = _price_at(prices, ticker, t0)
    seconds = delta.total_seconds() if hasattr(delta, "total_seconds") else delta
    target = t0 + delta if isinstance(t0, datetime) and isinstance(delta, timedelta) else t0 + seconds
    p1 = _price_at(prices, ticker, target)
    if p0 is None or p1 is None or p0 == 0:
        return None
    return p1 / p0 - 1.0
