# Accor reservations dashboard (Streamlit)

Interactive Streamlit dashboard over `Data_Accor.xlsx` (179k reservations, May 2023 – Apr 2026).
Same content as the Plotly Dash version in `../Plotly_Dash`.

## Run

```powershell
# In PowerShell Prompt Anaconda
conda init powershell
conda activate Dashboarding

conda init --reverse powershell
# Just for one session
conda deactivate
```

```bash
pip install -r requirements.txt
streamlit run app.py      # opens http://localhost:8501
python -m pytest tests    # tests (the page itself is run headlessly with AppTest)
```

If `streamlit` is not found, use `python -m streamlit run app.py`.

The first start reads the Excel file (~20 s) and caches the cleaned data in `.cache/`
(and in memory with `st.cache_data`). The cache is rebuilt automatically when the Excel
file changes. To use another file: set `ACCOR_DATA_FILE=path\to\file.xlsx`.

## What's on the page

- **Filters**: period, brand, continent, country (narrowed by continent), channel, reason,
  room type, reset.
- **KPIs** (`st.metric`) with the change vs the previous period of the same length.
- **Trend by brand** (revenue or reservations); day / week / month depending on the period.
- **Revenue map**: click a country to add it to the country filter.
- **Top cities**, **reservation mix** (choose the dimension), **seasonality heatmap**.
- **Country table**: sortable, with a share-of-revenue bar.

## Code layout

| File | Responsibility |
|---|---|
| `app.py` | the page, top to bottom (Streamlit re-runs it on every interaction) |
| `widgets.py` | filter bar, KPI row, map click handler; filter values live in `st.session_state` |
| `config.py` | paths, column names, data fixes, colours, labels: change settings here first |
| `countries.py` | country name to ISO code (map) and display names |
| `data.py` | load Excel, clean, add derived columns, cache |
| `filters.py` | `Filters` state + `apply_filters()` |
| `kpis.py` | KPI definitions (add one = add a line to `KPIS`) |
| `charts.py` | one function per Plotly figure + shared template |
| `.streamlit/config.toml` | theme colours and server options |

`config.py`, `countries.py`, `data.py`, `filters.py`, `kpis.py`, `formatting.py` and `charts.py`
are identical to the Dash project: only `app.py` and `widgets.py` are Streamlit-specific.

### Adding a chart

1. Write `def my_chart(df) -> go.Figure` in `charts.py`.
2. In `app.py`, inside a `st.container(border=True)`:
   `show_chart(charts.my_chart(data), key="my_chart")`.

### Adding a filter

1. Add the column to `config.FILTER_DIMENSIONS`: the multiselect, the reset and the
   filtering follow automatically.
2. If it does not fit in the two rows, add a slot in `widgets.filter_bar`.
