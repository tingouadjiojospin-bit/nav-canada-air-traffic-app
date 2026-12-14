"""Unusual months with a robust STL decomposition."""
import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

from .config import COVID_END, COVID_START
from .features import log_matrix

THRESHOLD = 5.0   # robust z-score
MIN_GAP = 30.0    # and at least 30% away from the expected value
COLUMNS = ["airport", "date", "actual", "expected", "z", "direction", "gap_pct", "covid_period"]


def detect_anomalies(monthly, threshold=THRESHOLD, min_gap=MIN_GAP):
    L = log_matrix(monthly)
    actual = monthly.pivot_table(index="date", columns="airport", values="total")
    parts = []
    for a in L.columns:
        y = L[a].dropna()
        if len(y) < 36:
            continue
        res = STL(y, period=12, robust=True).fit()
        r = res.resid
        mad = 1.4826 * np.median(np.abs(r - np.median(r)))
        if mad == 0:
            continue
        parts.append(pd.DataFrame({"airport": a, "date": y.index, "actual": actual[a].reindex(y.index).values,
                                   "expected": np.expm1(res.trend + res.seasonal).values,
                                   "z": ((r - np.median(r)) / mad).values}))
    an = pd.concat(parts, ignore_index=True).dropna(subset=["actual"])
    an["gap_pct"] = 100 * (an["actual"] - an["expected"]) / an["expected"].clip(lower=1)
    an = an[(an["z"].abs() > threshold) & (an["gap_pct"].abs() >= min_gap)].copy()
    an["direction"] = np.where(an["z"] > 0, "high", "low")
    # the STL trend is unstable just before and after the COVID-19 crash, so these months are flagged too
    start = pd.Timestamp(COVID_START) - pd.DateOffset(months=3)
    end = pd.Timestamp(COVID_END) + pd.DateOffset(months=6)
    an["covid_period"] = an["date"].between(start, end)
    an["expected"] = an["expected"].round()
    return an.sort_values(["date", "airport"], ascending=[False, True]).reset_index(drop=True)[COLUMNS]
