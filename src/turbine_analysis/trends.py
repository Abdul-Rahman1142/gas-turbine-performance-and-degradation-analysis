"""Trend analysis: rolling averages, baselines, and degradation slopes.

All functions operate on plain sequences of numbers (stdlib only), so
they can be tested with hand-checkable values.
"""

from __future__ import annotations

import statistics
from typing import Sequence


def rolling_average(values: Sequence[float], window: int) -> list[float]:
    """Return a trailing rolling average (window in samples).

    The first ``window - 1`` entries are averages over the samples
    available so far, so the output is the same length as the input.
    """
    if window < 1:
        raise ValueError("window must be >= 1")
    out: list[float] = []
    for i in range(len(values)):
        start = max(0, i - window + 1)
        out.append(statistics.fmean(values[start : i + 1]))
    return out


def baseline_stats(values: Sequence[float], n: int = 14) -> dict[str, float]:
    """Summarise the first ``n`` samples as the (clean) baseline."""
    if n < 1:
        raise ValueError("n must be >= 1")
    if len(values) < n:
        raise ValueError(f"need at least {n} samples, got {len(values)}")
    first = list(values[:n])
    return {
        "mean": statistics.fmean(first),
        "median": statistics.median(first),
        "min": min(first),
        "max": max(first),
        "n": float(n),
    }


def recent_stats(values: Sequence[float], n: int = 14) -> dict[str, float]:
    """Summarise the last ``n`` samples (the current state)."""
    if n < 1:
        raise ValueError("n must be >= 1")
    if len(values) < n:
        raise ValueError(f"need at least {n} samples, got {len(values)}")
    last = list(values[-n:])
    return {
        "mean": statistics.fmean(last),
        "median": statistics.median(last),
        "min": min(last),
        "max": max(last),
        "n": float(n),
    }


def linear_slope(values: Sequence[float]) -> float:
    """Return the least-squares slope of ``values`` vs sample index.

    Units are "units of value per day" when the samples are daily.
    A positive slope on heat rate means performance is getting worse.
    """
    n = len(values)
    if n < 2:
        raise ValueError("need at least 2 samples for a slope")
    x_mean = (n - 1) / 2.0
    y_mean = statistics.fmean(values)
    num = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(values))
    den = sum((i - x_mean) ** 2 for i in range(n))
    return num / den


def degradation_vs_baseline(values: Sequence[float], baseline_n: int = 14, recent_n: int = 14) -> dict[str, float]:
    """Compare recent performance with the baseline.

    Returns baseline/recent medians, absolute change, percentage change,
    and the slope of the recent window. For heat rate, a positive
    ``change_pct`` is degradation; for efficiency it is the reverse,
    so callers should state which quantity they passed in.
    """
    base = baseline_stats(values, baseline_n)["median"]
    recent = recent_stats(values, recent_n)["median"]
    return {
        "baseline_median": base,
        "recent_median": recent,
        "change": recent - base,
        "change_pct": (recent - base) / base * 100.0,
        "recent_slope_per_day": linear_slope(list(values[-recent_n:])),
    }
