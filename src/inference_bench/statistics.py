"""Exploratory summary statistics for small measured samples."""

from __future__ import annotations

from typing import Any

import numpy as np


def summarise(values: list[float]) -> dict[str, Any]:
    """Return n, mean, median, p50, p95, sample stdev, min, max and IQR.

    Percentiles use NumPy's linear method. With n=10, p95 is exploratory and
    is not a production tail-latency claim.
    """
    n = len(values)
    if n == 0:
        return {
            "n": 0,
            "mean": None,
            "median": None,
            "p50": None,
            "p95": None,
            "stdev": None,
            "min": None,
            "max": None,
            "iqr": None,
            "p95_exploratory": True,
        }
    array = np.asarray(values, dtype=float)
    q1 = float(np.percentile(array, 25, method="linear"))
    q3 = float(np.percentile(array, 75, method="linear"))
    stdev = float(np.std(array, ddof=1)) if n >= 2 else None
    return {
        "n": n,
        "mean": float(np.mean(array)),
        "median": float(np.median(array)),
        "p50": float(np.percentile(array, 50, method="linear")),
        "p95": float(np.percentile(array, 95, method="linear")),
        "stdev": stdev,
        "min": float(np.min(array)),
        "max": float(np.max(array)),
        "iqr": q3 - q1,
        "p95_exploratory": True,
        "p95_note": (
            "Ten or fewer measured runs do not support production tail-latency claims."
            if n <= 10
            else "p95 remains sensitive to sample size and runtime conditions."
        ),
    }
