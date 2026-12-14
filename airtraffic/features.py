"""Features for the global tree models.

The tree models do not predict the traffic directly. They predict the change of the
log traffic compared to the same month last year (seasonal difference).
Forecast = log traffic 12 months before + predicted change.
"""
import numpy as np
import pandas as pd

from .config import COVID_END, COVID_START

BASE_FEATURES = ["d1", "d2", "d3", "d_avg3", "d6", "level", "month", "month_sin", "month_cos"]
HISTORY = 18  # months of history needed to build the features


def feature_names(provinces):
    return BASE_FEATURES + [f"prov_{p}" for p in provinces]


def log_matrix(monthly):
    """log(1 + total) with one row per month and one column per airport (gaps filled)."""
    wide = monthly.pivot_table(index="date", columns="airport", values="total")
    wide = wide.reindex(pd.date_range(wide.index.min(), wide.index.max(), freq="MS"))
    wide.index.name, wide.columns.name = "date", "airport"
    return np.log1p(wide).interpolate(limit_area="inside")


def _month_features(month):
    return {"month": month, "month_sin": np.sin(2 * np.pi * month / 12), "month_cos": np.cos(2 * np.pi * month / 12)}


def step_features(logs, date, province, provinces):
    """Features to forecast the month 'date' from the past log values (oldest to newest)."""
    logs = np.asarray(logs, dtype=float)

    def sdiff(k):  # seasonal difference k months before
        return logs[-k] - logs[-k - 12]

    x = {"d1": sdiff(1), "d2": sdiff(2), "d3": sdiff(3)}
    x["d_avg3"] = (x["d1"] + x["d2"] + x["d3"]) / 3
    x["d6"] = float(np.mean([sdiff(k) for k in range(1, 7)]))
    x["level"] = float(logs[-12:].mean())
    x.update(_month_features(pd.Timestamp(date).month))
    for p in provinces:
        x[f"prov_{p}"] = float(p == province)
    x["lag12"] = logs[-12]
    return x


def make_training_table(monthly, provinces, L=None):
    """Same features as step_features, for every airport and month (vectorized)."""
    L = log_matrix(monthly) if L is None else L
    sd = L - L.shift(12)
    parts = {"d1": sd.shift(1), "d2": sd.shift(2), "d3": sd.shift(3)}
    parts["d_avg3"] = (parts["d1"] + parts["d2"] + parts["d3"]) / 3
    parts["d6"] = sum(sd.shift(k) for k in range(1, 7)) / 6
    parts["level"] = L.shift(1).rolling(12).mean()
    parts["lag12"] = L.shift(12)
    parts["log_mov"] = L
    parts["target"] = sd
    table = pd.DataFrame({k: v.stack() for k, v in parts.items()}).dropna().reset_index()

    # remove months whose features or target touch the COVID-19 period
    covid_end = pd.Timestamp(COVID_END) + pd.DateOffset(months=HISTORY)
    table = table[~table["date"].between(pd.Timestamp(COVID_START), covid_end)]

    province = monthly.drop_duplicates("airport").set_index("airport")["province"]
    table["province"] = table["airport"].map(province)
    month = table["date"].dt.month
    table["month"] = month
    table["month_sin"] = np.sin(2 * np.pi * month / 12)
    table["month_cos"] = np.cos(2 * np.pi * month / 12)
    for p in provinces:
        table[f"prov_{p}"] = (table["province"] == p).astype(float)
    return table.reset_index(drop=True)
