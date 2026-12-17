"""Entry point: `streamlit run app.py` (opens http://localhost:8501).

Streamlit re-runs this whole script from top to bottom after every interaction,
so the page simply reads the current filters and draws everything again.
"""
import streamlit as st

import charts
import config
import widgets
from data import load_data
from filters import apply_filters

st.set_page_config(page_title="Accor reservations", page_icon="🏨", layout="wide")


def show_chart(figure, key: str, height: int = 340, **kwargs) -> None:
    """Display a Plotly figure with its own styling (charts.py), not Streamlit's theme."""
    st.plotly_chart(figure, key=key, height=height, width="stretch", theme=None,
                    config={"displaylogo": False}, **kwargs)


@st.cache_data(show_spinner="Loading reservations…")
def get_data():
    """Loaded once per server process, then shared by every rerun and user."""
    return load_data()


df = get_data()
widgets.init_state(df)

# --- Header + filters --------------------------------------------------------
st.title("Accor reservations dashboard")
st.caption(f"{len(df):,} reservations · {df['date'].min():%d %b %Y} to {df['date'].max():%d %b %Y}")

filters = widgets.filter_bar(df)
data = apply_filters(df, filters)
previous = apply_filters(df, filters.previous_period())

widgets.kpi_row(data, previous)

if data.empty:
    st.info("No reservations match these filters. Widen the period or clear some filters.")
    st.stop()

# --- Trend -------------------------------------------------------------------
with st.container(border=True):
    title, control = st.columns([3, 1], vertical_alignment="center")
    title.subheader("Trend by brand")
    title.caption("Daily, weekly or monthly depending on the selected period; "
                  "incomplete first and last weeks/months are hidden")
    metric = control.segmented_control(
        "Metric", options=list(config.METRICS), format_func=config.METRICS.get,
        default="revenue", required=True, key="trend_metric", label_visibility="collapsed",
    )
    show_chart(charts.trend(data, metric), key="trend_chart")

# --- Map + top cities --------------------------------------------------------
left, right = st.columns(2)
with left.container(border=True):
    st.subheader("Revenue by country")
    st.caption("Click a country to add it to the country filter")
    show_chart(charts.world_map(data), key=widgets.MAP_KEY, height=380, selection_mode="points",
               on_select=lambda: widgets.add_clicked_countries(df))
with right.container(border=True):
    st.subheader("Top cities by revenue")
    show_chart(charts.top_cities(data), key="cities_chart", height=380)

# --- Mix + seasonality -------------------------------------------------------
left, right = st.columns(2)
with left.container(border=True):
    title, control = st.columns([2, 1], vertical_alignment="center")
    title.subheader("Reservation mix")
    dimension = control.selectbox(
        "Breakdown", options=list(config.BREAKDOWN_DIMENSIONS),
        format_func=config.BREAKDOWN_DIMENSIONS.get, key="mix_dimension",
        label_visibility="collapsed",
    )
    show_chart(charts.breakdown(data, dimension), key="mix_chart")
with right.container(border=True):
    st.subheader("Seasonality")
    st.caption("Reservations by day of week and month of year")
    show_chart(charts.seasonality_heatmap(data), key="heatmap_chart")

# --- Country table -----------------------------------------------------------
with st.container(border=True):
    st.subheader("Countries in detail")
    st.caption("Click a column header to sort; follows the filters above")
    st.dataframe(
        charts.country_table_rows(data), hide_index=True, width="stretch",
        column_config={
            "continent": "Continent",
            "country": "Country",
            "reservations": st.column_config.NumberColumn("Reservations", format="localized"),
            "revenue": st.column_config.NumberColumn("Revenue", format="localized"),
            "avg_value": st.column_config.NumberColumn("Avg booking value", format="%.1f"),
            "share": st.column_config.ProgressColumn("Share of revenue", format="percent",
                                                     min_value=0, max_value=1),
        },
    )
