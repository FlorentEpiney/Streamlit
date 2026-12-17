"""Figure builders. Each function takes the already-filtered data and returns a Plotly figure.

Shared styling lives in the "accor" template below, so individual charts only
describe what is specific to them.
"""
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

import config
from config import INK

# --- Shared template ---------------------------------------------------------
_axis = dict(
    automargin=True,          # grow the margin so tick labels are never clipped
    ticklabelstandoff=6,      # small gap between labels and the plot area
    showline=False,
    zeroline=False,
    ticks="",
    tickfont=dict(color=INK["secondary"]),
    title=dict(font=dict(color=INK["secondary"])),
)
pio.templates["accor"] = go.layout.Template(layout=dict(
    font=dict(family=config.FONT_FAMILY, size=12, color=INK["primary"]),
    paper_bgcolor=INK["surface"],
    plot_bgcolor=INK["surface"],
    colorway=config.CATEGORICAL,
    margin=dict(l=8, r=8, t=8, b=8),
    xaxis=dict(_axis, showgrid=False),
    yaxis=dict(_axis, showgrid=True, gridcolor=INK["grid"]),
    hoverlabel=dict(bgcolor=INK["surface"], bordercolor=INK["grid"],
                    font=dict(family=config.FONT_FAMILY, color=INK["primary"])),
    legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title_text="",
                font=dict(color=INK["secondary"])),
    barcornerradius=4,
))
pio.templates.default = "accor"

_BAR_GAP_LINE = dict(width=2, color=INK["surface"])     # 2px surface gap between fills


def _metric_series(df: pd.DataFrame, by: list[str], metric: str) -> pd.DataFrame:
    """Aggregate `df` by `by` into a single column named 'value'."""
    grouped = df.groupby(by, observed=True)
    values = grouped["amount"].sum() if metric == "revenue" else grouped.size()
    return values.rename("value").reset_index()


def _brands_present(df: pd.DataFrame) -> list[str]:
    present = set(df["brand"].unique())
    return [b for b in config.BRAND_ORDER if b in present]


def empty_figure(message: str = "No reservations match these filters") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(color=INK["secondary"], size=14))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


# --- Charts ------------------------------------------------------------------
def _time_grain(df: pd.DataFrame) -> tuple[str, str, str]:
    """Pick day / week / month buckets from the span of the data (see config.TIME_GRAINS)."""
    span_days = (df["date"].max() - df["date"].min()).days + 1
    for max_days, code, unit, hover_format in config.TIME_GRAINS:
        if max_days is None or span_days <= max_days:
            return code, unit, hover_format
    raise ValueError("config.TIME_GRAINS must end with an open-ended (None) grain")


def _drop_partial_periods(data: pd.DataFrame, df: pd.DataFrame, code: str) -> pd.DataFrame:
    """Remove first/last weeks or months only partly covered by the data.

    A bucket holding 1 day out of 7 would otherwise look like a collapse.
    Kept as-is when fewer than two complete buckets would remain.
    """
    first_day, last_day = df["date"].min(), df["date"].max()
    starts = pd.Series(data["period"].unique())
    ends = (starts.dt.to_period(code).dt.end_time).dt.normalize()
    complete = set(starts[(starts >= first_day) & (ends <= last_day)])
    if len(complete) < 2:
        return data
    return data[data["period"].isin(complete)]


def trend(df: pd.DataFrame, metric: str) -> go.Figure:
    """Revenue or reservations over time, one line per brand, named at the line end.

    The time step (day, week or month) adapts to the selected period so that
    short periods still show a readable line.
    """
    code, unit, hover_format = _time_grain(df)
    df = df.assign(period=df["date"].dt.to_period(code).dt.start_time)
    data = _drop_partial_periods(_metric_series(df, ["period", "brand"], metric), df, code)
    fig = go.Figure()
    for brand in _brands_present(df):
        series = data[data["brand"] == brand]
        color = config.BRAND_COLORS[brand]
        fig.add_scatter(
            x=series["period"], y=series["value"], name=brand,
            mode="lines+markers" if len(series) <= config.SHOW_MARKERS_UP_TO else "lines",
            line=dict(color=color, width=2),
            marker=dict(size=8, color=color, line=dict(width=2, color=INK["surface"])),
            hovertemplate=f"{brand}: %{{y:,.0f}}<extra></extra>",
        )
        if len(series):
            last = series.iloc[-1]
            fig.add_annotation(x=last["period"], y=last["value"], text=brand, showarrow=False,
                               xanchor="left", xshift=8, font=dict(color=INK["primary"]))
    fig.update_layout(hovermode="x unified", margin=dict(r=70),
                      yaxis_title=f"{config.METRICS[metric]} per {unit}",
                      xaxis=dict(hoverformat=hover_format, showspikes=True, spikecolor=INK["axis"],
                                 spikethickness=1, spikedash="solid", spikemode="across"))
    return fig


def world_map(df: pd.DataFrame) -> go.Figure:
    """Revenue by country. Click a country to filter on it."""
    data = (df.dropna(subset=["iso3"])
              .groupby(["iso3", "country"], observed=True)
              .agg(revenue=("amount", "sum"), reservations=("reservation_id", "size"))
              .reset_index())
    fig = go.Figure(go.Choropleth(
        locations=data["iso3"], z=data["revenue"], customdata=data[["country", "reservations"]],
        colorscale=config.SEQUENTIAL, marker_line=dict(color=INK["surface"], width=0.5),
        # Scale from 0: with a single country left, an auto range would collapse to one value.
        zmin=0, zmax=max(float(data["revenue"].max()), 1.0),
        colorbar=dict(title="Revenue", thickness=10, len=0.7, outlinewidth=0,
                      tickfont=dict(color=INK["secondary"])),
        hovertemplate="<b>%{customdata[0]}</b><br>Revenue: %{z:,.0f}"
                      "<br>Reservations: %{customdata[1]:,}<extra></extra>",
    ))
    # Fixed world view (fitting to the data wraps the map when countries span the
    # Americas and Asia); Antarctica and the far north are cropped.
    fig.update_geos(projection_type="natural earth", lataxis_range=[-40, 75],
                    showframe=False, showcoastlines=False, showcountries=True,
                    countrycolor=INK["surface"], showland=True, landcolor="#f3f3f3",
                    bgcolor=INK["surface"])
    return fig


def breakdown(df: pd.DataFrame, dimension: str) -> go.Figure:
    """Reservations by a chosen dimension, stacked by brand."""
    data = _metric_series(df, [dimension, "brand"], "reservations")
    order = data.groupby(dimension, observed=True)["value"].sum().sort_values().index.tolist()
    totals = data.groupby(dimension, observed=True)["value"].transform("sum")
    data["share"] = data["value"] / totals * 100
    fig = go.Figure()
    for brand in _brands_present(df):
        rows = data[data["brand"] == brand]
        fig.add_bar(
            y=rows[dimension], x=rows["value"], name=brand, orientation="h",
            marker=dict(color=config.BRAND_COLORS[brand], line=_BAR_GAP_LINE),
            customdata=rows["share"],
            hovertemplate=f"%{{y}} · {brand}<br>%{{x:,}} reservations"
                          f" (%{{customdata:.0f}}% of row)<extra></extra>",
        )
    fig.update_layout(barmode="stack", bargap=0.4, legend_traceorder="normal",
                      yaxis=dict(categoryorder="array", categoryarray=order, showgrid=False),
                      xaxis=dict(showgrid=True, gridcolor=INK["grid"], title="Reservations"))
    return fig


def top_cities(df: pd.DataFrame) -> go.Figure:
    """Top cities by revenue (single series, so one colour and no legend)."""
    data = (df.groupby("city", observed=True)
              .agg(revenue=("amount", "sum"), reservations=("reservation_id", "size"))
              .nlargest(config.TOP_N_CITIES, "revenue")
              .iloc[::-1].reset_index())
    fig = go.Figure(go.Bar(
        y=data["city"], x=data["revenue"], orientation="h",
        marker=dict(color=config.SINGLE_SERIES, line=_BAR_GAP_LINE),
        customdata=data["reservations"],
        hovertemplate="<b>%{y}</b><br>Revenue: %{x:,.0f}"
                      "<br>Reservations: %{customdata:,}<extra></extra>",
    ))
    fig.update_layout(bargap=0.4, showlegend=False,
                      yaxis=dict(showgrid=False),
                      xaxis=dict(showgrid=True, gridcolor=INK["grid"], title="Revenue"))
    return fig


def seasonality_heatmap(df: pd.DataFrame) -> go.Figure:
    """Reservations by month of year x day of week."""
    counts = (df.groupby(["weekday", "month_of_year"]).size()
                .unstack(fill_value=0)
                .reindex(index=range(7), columns=range(1, 13), fill_value=0))
    fig = go.Figure(go.Heatmap(
        z=counts.values, x=config.MONTHS, y=config.WEEKDAYS,
        colorscale=config.SEQUENTIAL, xgap=2, ygap=2,
        colorbar=dict(title="Reservations", thickness=10, outlinewidth=0,
                      tickfont=dict(color=INK["secondary"])),
        hovertemplate="%{y} in %{x}: %{z:,} reservations<extra></extra>",
    ))
    fig.update_layout(xaxis=dict(side="top"),
                      yaxis=dict(autorange="reversed", showgrid=False))
    return fig


def country_table_rows(df: pd.DataFrame) -> list[dict]:
    """Rows for the sortable country table (the accessible twin of the map)."""
    data = (df.groupby(["continent", "country"], observed=True)
              .agg(reservations=("reservation_id", "size"),
                   revenue=("amount", "sum"),
                   avg_value=("amount", "mean"))
              .reset_index()
              .sort_values("revenue", ascending=False))
    total = data["revenue"].sum()
    data["share"] = data["revenue"] / total if total else 0
    return data.round({"revenue": 0, "avg_value": 1, "share": 4}).to_dict("records")
