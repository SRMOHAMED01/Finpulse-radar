import json
from importlib.resources import files

from jsonschema import FormatChecker, ValidationError, validate

SCHEMA_FILES = {
    "news.raw": "news_raw.schema.json",
    "market.raw": "market_raw.schema.json",
}


def load_schema(topic: str) -> dict:
    """Return the JSON schema for a known Kafka topic contract."""
    try:
        schema_name = SCHEMA_FILES[topic]
    except KeyError as exc:
        raise KeyError(f"Unsupported topic schema: {topic}") from exc

    schema_text = files("streaming.schemas").joinpath(schema_name).read_text(encoding="utf-8")
    return json.loads(schema_text)


def validate_payload(payload: dict, topic: str) -> None:
    """Validate a payload against the repo data contract for that topic."""
    schema = load_schema(topic)
    validate(instance=payload, schema=schema, format_checker=FormatChecker())


__all__ = ["SCHEMA_FILES", "ValidationError", "load_schema", "validate_payload"]
