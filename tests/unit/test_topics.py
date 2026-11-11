import pytest

from streaming.topics import TOPICS, is_known_topic, require_known_topic


def test_known_topics_are_recognized():
    assert TOPICS == ["news.raw", "market.raw", "processing.dlq"]
    assert is_known_topic("news.raw")
    assert is_known_topic("market.raw")
    assert is_known_topic("processing.dlq")
    assert not is_known_topic("bad.topic")


def test_unknown_topic_raises_clear_error():
    with pytest.raises(ValueError, match="Unsupported Kafka topic"):
        require_known_topic("bad.topic")
