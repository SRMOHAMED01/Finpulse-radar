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
        required = ("ticker", "ts", "open", "high", "low", "close", "volume", "source")
        missing = [field for field in required if row.get(field) is None]
        if missing:
            raise ValueError(f"Missing market fields: {missing}")
        if row["high"] < row["low"]:
            raise ValueError("high must be greater than or equal to low")
        if any(float(row[field]) <= 0 for field in ("open", "high", "low", "close")):
            raise ValueError("OHLC prices must be positive")
        if float(row["volume"]) < 0:
            raise ValueError("volume must not be negative")
        return True
