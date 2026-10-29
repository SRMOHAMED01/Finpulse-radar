from processing.correlation_engine.windows import window_return
from processing.correlation_engine.anomalies import zscore
from processing.correlation_engine.scoring import relevance_score


def test_window_return():
    prices = [
        {"ticker": "AAPL", "ts": 0, "close": 100.0},
        {"ticker": "AAPL", "ts": 10, "close": 105.0},
    ]
    from datetime import timedelta
    r = window_return(prices, "AAPL", 0, timedelta(seconds=10))
    assert abs(r - 0.05) < 1e-9


def test_zscore_zero_std():
    assert zscore(5.0, 5.0, 0.0) == 0.0


def test_scoring_coherence():
    neg = relevance_score(5, -0.05, 4.0, -0.9)
    neu = relevance_score(60, 0.0, 0.0, 0.0)
    assert neg["score"] > neu["score"]
