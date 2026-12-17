"""Streamlit UI pieces: filter bar, KPI row and the map click handler.

All filter values live in `st.session_state` under the keys below, so that
buttons (reset) and the map (click to filter) can change them.
"""
import pandas as pd
import streamlit as st

import config
import kpis
from filters import Filters

DATE_KEY = "filter_date"
BRAND_KEY = "filter_brand"
MAP_KEY = "map_chart"


def filter_key(column: str) -> str:
    return f"filter_{column}"


# --- State -------------------------------------------------------------------
def _defaults(df: pd.DataFrame) -> dict:
    defaults = {
        DATE_KEY: (df["date"].min().date(), df["date"].max().date()),
        BRAND_KEY: list(config.BRAND_ORDER),
    }
    defaults.update({filter_key(c): [] for c in config.FILTER_DIMENSIONS})
    return defaults


def init_state(df: pd.DataFrame) -> None:
    """Give every filter its default value the first time the page loads."""
    for key, value in _defaults(df).items():
        st.session_state.setdefault(key, value)


def reset_filters(df: pd.DataFrame) -> None:
    """Button callback: put every filter back to its default."""
    st.session_state.update(_defaults(df))


def add_clicked_countries(df: pd.DataFrame) -> None:
    """Map callback: add the clicked country (or countries) to the country filter."""
    points = st.session_state[MAP_KEY].selection.points
    iso_to_country = dict(zip(df["iso3"], df["country"]))
    clicked = []
    for point in points:
        customdata = point.get("customdata")
        name = customdata[0] if customdata else iso_to_country.get(point.get("location"))
        if name:
            clicked.append(name)
    key = filter_key("country")
    current = st.session_state.get(key, [])
    st.session_state[key] = current + [c for c in clicked if c not in current]


# --- Filter bar --------------------------------------------------------------
def _dimension_options(df: pd.DataFrame, column: str) -> list[str]:
    """Options of a dimension filter; countries are narrowed to the chosen continents."""
    source = df
    if column == "country" and st.session_state.get(filter_key("continent")):
        source = df[df["continent"].isin(st.session_state[filter_key("continent")])]
    options = sorted(source[column].unique())
    # A selected value that is no longer an option would make Streamlit raise an error.
    key = filter_key(column)
    st.session_state[key] = [v for v in st.session_state.get(key, []) if v in options]
    return options


def filter_bar(df: pd.DataFrame) -> Filters:
    """Draw the filters (two rows of four) and return the current filter state."""
    with st.container(border=True):
        row1 = st.columns([1.4, 1.4, 1, 1])
        row2 = st.columns([1, 1, 1, 0.6], vertical_alignment="bottom")

        row1[0].date_input("Period", key=DATE_KEY, format="DD.MM.YYYY",
                           min_value=df["date"].min().date(), max_value=df["date"].max().date())
        row1[1].pills("Brand", config.BRAND_ORDER, selection_mode="multi", key=BRAND_KEY)

        dimension_slots = [row1[2], row1[3], row2[0], row2[1], row2[2]]
        for slot, (column, label) in zip(dimension_slots, config.FILTER_DIMENSIONS.items()):
            slot.multiselect(label, _dimension_options(df, column),
                             key=filter_key(column), placeholder="All")

        row2[3].button("Reset filters", on_click=reset_filters, args=(df,),
                       width="stretch")

    return _current_filters(df)


def _current_filters(df: pd.DataFrame) -> Filters:
    dates = st.session_state[DATE_KEY]
    start = dates[0] if len(dates) > 0 else df["date"].min()
    end = dates[1] if len(dates) > 1 else start       # while the user is picking the 2nd date
    selections = {c: st.session_state[filter_key(c)] for c in config.FILTER_DIMENSIONS}
    # No brand selected means "no brand", not "all brands".
    selections["brand"] = st.session_state[BRAND_KEY] or ["__none__"]
    return Filters(pd.Timestamp(start), pd.Timestamp(end), selections)


# --- KPI row -----------------------------------------------------------------
def kpi_row(current: pd.DataFrame, previous: pd.DataFrame) -> None:
    results = kpis.evaluate(current, previous)
    for column, kpi, result in zip(st.columns(len(results)), kpis.KPIS, results):
        if result.change_pct is None:
            # Same wording as the Dash version, shown under the value.
            column.metric(result.label, result.value, border=True,
                          delta="no previous period to compare", delta_color="off",
                          delta_arrow="off")
            continue
        column.metric(
            result.label, result.value, border=True,
            delta=f"{abs(result.change_pct):,.1f}%",
            delta_arrow="up" if result.change_pct >= 0 else "down",
            delta_color="green" if result.is_good else "red",
            delta_description="vs previous period",
        )
