"""Filter state shared by every chart, and the function that applies it."""
from dataclasses import dataclass, field

import pandas as pd


@dataclass
class Filters:
    start: pd.Timestamp
    end: pd.Timestamp
    # Column name -> selected values. An empty list means "no filter".
    selections: dict[str, list[str]] = field(default_factory=dict)

    @property
    def period_days(self) -> int:
        return int((self.end - self.start).days) + 1

    def previous_period(self) -> "Filters":
        """Same filters, shifted to the period of equal length just before."""
        length = self.end - self.start + pd.Timedelta(1, unit="D")
        return Filters(self.start - length, self.end - length, self.selections)


def apply_filters(df: pd.DataFrame, filters: Filters) -> pd.DataFrame:
    mask = df["date"].between(filters.start, filters.end)
    for column, values in filters.selections.items():
        if values:
            mask &= df[column].isin(values)
    return df[mask]
