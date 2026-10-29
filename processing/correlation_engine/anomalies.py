def zscore(value: float, mean: float, std: float) -> float:
    if std == 0:
        return 0.0 if value == mean else float("inf") if value > mean else float("-inf")
    return (value - mean) / std


def is_anomaly(z: float, threshold: float = 3.0) -> bool:
    return abs(z) > threshold
