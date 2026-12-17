"""Headline indicators shown in the KPI row.

To add an indicator, append a `Kpi` to `KPIS`; the layout and callback pick it up.
"""
from dataclasses import dataclass
from typing import Callable

import pandas as pd

import formatting as fmt


@dataclass(frozen=True)
class Kpi:
    label: str
    compute: Callable[[pd.DataFrame], float]
    format: Callable[[float], str]
    higher_is_better: bool = True


KPIS = [
    Kpi("Revenue", lambda d: d["amount"].sum(), fmt.compact),
    Kpi("Reservations", len, fmt.integer),
    Kpi("Avg booking value", lambda d: d["amount"].mean(), fmt.decimal),
    Kpi("Rooms booked", lambda d: d["nb_rooms"].sum(), fmt.integer),
    Kpi("Room-service revenue", lambda d: d["room_services"].sum(), fmt.compact),
    Kpi("Avg member discount", lambda d: d["member_discount"].mean(), fmt.decimal,
        higher_is_better=False),
]


@dataclass(frozen=True)
class KpiResult:
    label: str
    value: str
    change_pct: float | None      # vs previous period, None if not comparable
    is_good: bool | None          # None when there is no change to judge


def evaluate(current: pd.DataFrame, previous: pd.DataFrame) -> list[KpiResult]:
    results = []
    for kpi in KPIS:
        now = kpi.compute(current)
        before = kpi.compute(previous) if len(previous) else None
        change = fmt.percent_change(now, before)
        is_good = None if change is None else (change >= 0) == kpi.higher_is_better
        results.append(KpiResult(kpi.label, kpi.format(now), change, is_good))
    return results
