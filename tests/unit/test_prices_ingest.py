import json

from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)

def test_create_price_ingest(tmp_path, monkeypatch):
    # Point the repository to a temporary lakehouse directory
    temp_lake = tmp_path / "lakehouse"
    silver_dir = temp_lake / "silver"
    silver_dir.mkdir(parents=True)
    monkeypatch.setenv("LAKEHOUSE_PATH", str(temp_lake))

    target_file = silver_dir / "market_prices.jsonl"
    assert not target_file.exists()

    payload = {
        "ticker": "AAPL",
        "ts": "2024-01-01T12:00:00+00:00",
        "open": 150.0,
        "high": 155.0,
        "low": 149.0,
        "close": 154.0,
        "volume": 1000000,
        "currency": "USD",
        "source": "api",
    }

    response = client.post("/prices/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "ingested"

    # Verify the JSONL file was created with one line
    assert target_file.exists()
    lines = target_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    for key, value in payload.items():
        assert record[key] == value
