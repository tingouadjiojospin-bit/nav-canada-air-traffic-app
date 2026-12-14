"""Download and clean the Statistics Canada table 23-10-0296-01."""
import io
import urllib.request
import zipfile

import numpy as np
import pandas as pd

from .config import MIN_MONTHS, STATCAN_URL

CLASSES = {
    "Total, itinerant and local movements": "total",
    "Itinerant movements": "itinerant",
    "Local movements": "local",
}
COLUMNS = ["date", "airport", "province", "total", "itinerant", "local"]


def download_statcan(url=STATCAN_URL):
    """Download the full table (zip file with one csv)."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (air-traffic-app)"})
    with urllib.request.urlopen(req, timeout=180) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    with z.open("23100296.csv") as f:
        return pd.read_csv(f, low_memory=False)


def build_monthly(raw, min_months=MIN_MONTHS):
    """One row per airport and month with total, itinerant and local movements."""
    df = raw[["REF_DATE", "Airports", "Class of operation", "VALUE"]].copy()
    df["airport"] = df["Airports"].astype(str).str.replace("\xa0", " ").str.strip()
    df = df[~df["airport"].str.startswith("Total") & df["Class of operation"].isin(CLASSES)]
    df["kind"] = df["Class of operation"].map(CLASSES)
    df["date"] = pd.to_datetime(df["REF_DATE"])
    wide = df.pivot_table(index=["airport", "date"], columns="kind", values="VALUE", aggfunc="sum").reset_index()
    for c in CLASSES.values():
        if c not in wide:
            wide[c] = np.nan

    counts = wide.dropna(subset=["total"]).groupby("airport").size()
    keep = counts[counts >= min_months].index
    parts = []
    for airport, g in wide[wide["airport"].isin(keep)].groupby("airport"):
        g = g.set_index("date").sort_index()
        g = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="MS"))
        cols = list(CLASSES.values())
        # small gaps (3 months or less) are filled with a straight line
        g[cols] = g[cols].interpolate(limit=3, limit_area="inside").clip(lower=0).round()
        g["airport"] = airport
        parts.append(g.rename_axis("date").reset_index())
    if not parts:
        return pd.DataFrame(columns=COLUMNS)

    out = pd.concat(parts, ignore_index=True)
    # drop airports with no traffic at all in the last 12 months (stations that stopped reporting)
    recent = out[out["date"] > out["date"].max() - pd.DateOffset(months=12)]
    active = recent.groupby("airport")["total"].sum()
    out = out[out["airport"].isin(active[active > 0].index)]
    both = out["itinerant"].notna() & out["local"].notna()
    out.loc[both, "total"] = out.loc[both, "itinerant"] + out.loc[both, "local"]
    out = out.dropna(subset=["total"])
    out["province"] = out["airport"].str.rsplit(", ", n=1).str[-1]
    for c in ["total", "itinerant", "local"]:
        out[c] = out[c].fillna(0).astype(int)
    return out[COLUMNS].sort_values(["airport", "date"]).reset_index(drop=True)
