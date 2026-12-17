"""Number formatting helpers used by KPI tiles, hovers and the table."""
import math


def _is_missing(value) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def compact(value: float) -> str:
    """12_345_678 -> '12.3M', 45_600 -> '45.6k'."""
    if _is_missing(value):
        return "–"
    for threshold, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(value) >= threshold:
            return f"{value / threshold:.1f}{suffix}"
    return f"{value:,.0f}"


def integer(value: float) -> str:
    return "–" if _is_missing(value) else f"{value:,.0f}"


def decimal(value: float, digits: int = 1) -> str:
    return "–" if _is_missing(value) else f"{value:,.{digits}f}"


def percent_change(current: float, previous: float) -> float | None:
    """Relative change in %, or None when there is nothing to compare to."""
    if _is_missing(current) or _is_missing(previous) or previous == 0:
        return None
    return (current - previous) / previous * 100
