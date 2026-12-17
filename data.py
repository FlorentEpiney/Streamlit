"""Loading and cleaning of the Accor reservations file."""
import pandas as pd

import config
from countries import ISO3, display_name


def load_data() -> pd.DataFrame:
    """Return the cleaned reservations table.

    Reading the 180k-row Excel file takes a while, so the cleaned result is
    cached as a pickle and reused until the Excel file changes.
    """
    source_mtime = int(config.DATA_FILE.stat().st_mtime)
    cache_file = config.CACHE_DIR / f"reservations_{source_mtime}.pkl"
    if cache_file.exists():
        return pd.read_pickle(cache_file)

    df = clean(pd.read_excel(config.DATA_FILE))

    config.CACHE_DIR.mkdir(exist_ok=True)
    for old in config.CACHE_DIR.glob("reservations_*.pkl"):
        old.unlink()
    df.to_pickle(cache_file)
    return df


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Rename columns, fix inconsistent values and add derived columns."""
    df = raw.rename(columns=config.COLUMN_RENAMES)

    for column, fixes in config.VALUE_FIXES.items():
        df[column] = df[column].replace(fixes)

    df["iso3"] = df["country"].map(ISO3)
    df["country"] = df["country"].map(display_name)
    df["city"] = df["city"].str.strip()

    # Missing amounts (a few hundred rows) stay NaN: they count as reservations
    # but are ignored in revenue sums and averages.
    df["weekday"] = df["date"].dt.dayofweek          # 0 = Monday
    df["month_of_year"] = df["date"].dt.month

    categorical = ["channel", "continent", "country", "city", "brand", "room_type", "reason"]
    df[categorical] = df[categorical].astype("category")
    return df
