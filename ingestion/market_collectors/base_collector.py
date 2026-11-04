from abc import ABC, abstractmethod


class BaseCollector(ABC):
    source = "unknown"

    @abstractmethod
    def fetch(self, tickers, start, end):
        ...

    def normalize(self, raw):
        return {
            "ticker": raw["ticker"],
            "ts": raw["ts"],
            "open": raw["open"],
            "high": raw["high"],
            "low": raw["low"],
            "close": raw["close"],
            "volume": raw["volume"],
            "currency": raw.get("currency"),
            "source": self.source,
        }

    def validate(self, row):
        assert row["high"] >= row["low"]
        assert row["open"] > 0 and row["high"] > 0 and row["low"] > 0 and row["close"] > 0
        assert row["volume"] >= 0
        return True
