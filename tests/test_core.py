"""Tests of the framework-independent modules (data, filters, charts, KPIs)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import charts  # noqa: E402
import config  # noqa: E402
import kpis  # noqa: E402
from data import load_data  # noqa: E402
from filters import Filters, apply_filters  # noqa: E402


@pytest.fixture(scope="module")
def df():
    return load_data()


def test_cleaning(df):
    assert set(df["channel"].unique()) == {"On-line", "On site", "Phone"}
    assert "ND" not in set(df["continent"].unique())
    assert set(df["brand"].unique()) <= set(config.BRAND_ORDER)


def test_filters_and_previous_period(df):
    f = Filters(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-01-31"), {"brand": ["Ibis"]})
    subset = apply_filters(df, f)
    assert len(subset) > 0 and set(subset["brand"].unique()) == {"Ibis"}
    prev = f.previous_period()
    assert prev.end == pd.Timestamp("2024-12-31") and prev.period_days == 31


def test_every_chart_builds(df):
    sample = df.sample(5000, random_state=0)
    for metric in config.METRICS:
        charts.trend(sample, metric)
    for dimension in config.BREAKDOWN_DIMENSIONS:
        charts.breakdown(sample, dimension)
    charts.world_map(sample)
    charts.top_cities(sample)
    charts.seasonality_heatmap(sample)
    assert charts.country_table_rows(sample)


@pytest.mark.parametrize("start, end, expected_points", [
    ("2025-03-01", "2025-03-31", 31),    # one month -> daily
    ("2025-01-01", "2025-06-30", 25),    # half a year -> weekly, partial first/last weeks hidden
    ("2024-01-01", "2025-12-31", 24),    # two years -> monthly
])
def test_trend_adapts_time_step(df, start, end, expected_points):
    data = apply_filters(df, Filters(pd.Timestamp(start), pd.Timestamp(end), {}))
    ibis = charts.trend(data, "revenue").data[0]
    assert len(ibis.x) == expected_points


def test_kpis(df):
    results = kpis.evaluate(df.head(1000), df.iloc[1000:2000])
    assert len(results) == len(kpis.KPIS)
    assert all(r.value for r in results)
