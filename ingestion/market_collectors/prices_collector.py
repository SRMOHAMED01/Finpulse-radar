import os
from ingestion.market_collectors.base_collector import BaseCollector


class PricesCollector(BaseCollector):
    source = "mock"

    def fetch(self, tickers, start, end):
        rows = []
        for t in tickers:
            rows.append(self.normalize({
                "ticker": t,
                "ts": start,
                "open": 100.0,
                "high": 101.0,
                "low": 99.0,
                "close": 100.5,
                "volume": 1000,
                "currency": "USD",
            }))
            self.validate(rows[-1])
        return rows


if __name__ == "__main__":
    c = PricesCollector()
    print(c.fetch(["AAPL", "MSFT"], "2026-10-01T00:00:00Z", "2026-10-02T00:00:00Z"))
