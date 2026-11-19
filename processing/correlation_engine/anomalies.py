"""Simple anomaly helpers used by the local correlation pipeline."""

from __future__ import annotations

from collections.abc import Iterable


def mean(values: Iterable[float]) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def std(values: Iterable[float]) -> float:
    values = list(values)
    if len(values) < 2:
        return 0.0
    avg = mean(values)
    variance = sum((value - avg) ** 2 for value in values) / len(values)
    return variance ** 0.5


def zscore(value: float, avg: float, deviation: float) -> float:
    if deviation == 0:
        return 0.0 if value == avg else float("inf") if value > avg else float("-inf")
    return (value - avg) / deviation


def is_anomaly(z: float, threshold: float = 3.0) -> bool:
    return abs(z) > threshold


def volume_zscore(volumes: Iterable[float], value: float) -> float:
    volumes = list(volumes)
    if not volumes:
        return 0.0
    return zscore(float(value), mean(float(v) for v in volumes), std(float(v) for v in volumes))
