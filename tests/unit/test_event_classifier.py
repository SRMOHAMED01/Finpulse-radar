from processing.nlp.event_classifier import classify


def test_classify_detects_earnings():
    result = classify("Apple reports record earnings and revenue growth")
    assert result["event_type"] == "earnings"
    assert result["matched"] in {"earnings", "revenue"}
    assert "earnings" in result["matches"]


def test_classify_detects_acquisition():
    result = classify("Company announces merger and acquisition deal")
    assert result["event_type"] == "acquisition"
    assert result["matched"] is not None


def test_classify_returns_other_for_unknown_text():
    result = classify("Weather remains calm in the region")
    assert result["event_type"] == "other"
    assert result["matched"] is None
    assert result["matches"] == []


def test_classify_handles_empty_text():
    assert classify("")["event_type"] == "other"
    assert classify(None)["event_type"] == "other"
