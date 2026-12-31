from datetime import datetime, timedelta

WINDOWS = {"5m": timedelta(minutes=5), "1h": timedelta(hours=1), "1d": timedelta(days=1)}


def _observation_at(prices, ts):
    return max((p for p in prices if p["ts"] <= ts), key=lambda p: p["ts"], default=None)


def window_return(prices, ticker, t0, delta):
    seconds = delta.total_seconds() if hasattr(delta, "total_seconds") else delta
    target = t0 + delta if isinstance(t0, datetime) and isinstance(delta, timedelta) else t0 + seconds
    ticker_prices = [p for p in prices if p["ticker"] == ticker]
    if not any(p["ts"] >= target for p in ticker_prices):
        return None
    baseline = _observation_at(ticker_prices, t0)
    end = _observation_at(ticker_prices, target)
    if baseline is None or end is None or end["ts"] <= t0 or baseline["close"] == 0:
        return None
    return end["close"] / baseline["close"] - 1.0
