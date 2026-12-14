"""Group the airports by their traffic profile (K-Means)."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from .config import CLUSTER_FEATURES as FEATURES
from .config import RANDOM_STATE


def airport_profile(monthly, months=36):
    last = monthly["date"].max()
    d = monthly[monthly["date"] > last - pd.DateOffset(months=months)]
    rows = []
    for a, g in d.groupby("airport"):
        prof = g.groupby(g["date"].dt.month)["total"].mean().reindex(range(1, 13), fill_value=0)
        if len(g) < 24 or prof.mean() <= 0:
            continue
        rows.append({"airport": a,
                     "log_size": np.log1p(g["total"].mean()),
                     "itinerant_share": g["itinerant"].sum() / max(g["total"].sum(), 1),
                     "summer_ratio": np.log((prof.loc[[6, 7, 8]].mean() + 1) / (prof.loc[[12, 1, 2]].mean() + 1)),
                     "seasonality_cv": prof.std() / prof.mean()})
    return pd.DataFrame(rows)


def _names(centers):
    """Give a readable name to each cluster from its average profile."""
    c, names = centers.copy(), {}
    for name, col, how in [("training", "itinerant_share", "min"), ("northern", "summer_ratio", "min"),
                           ("seasonal", "summer_ratio", "max")]:
        k = c[col].idxmin() if how == "min" else c[col].idxmax()
        names[k] = name
        c = c.drop(k)
    names[c.index[0]] = "commercial"
    return names


def cluster_airports(monthly, k=4):
    prof = airport_profile(monthly)
    X = StandardScaler().fit_transform(prof[FEATURES])
    prof["cluster"] = KMeans(k, n_init=20, random_state=RANDOM_STATE).fit_predict(X)
    pcs = PCA(2, random_state=RANDOM_STATE).fit_transform(X)
    prof["pc1"], prof["pc2"] = pcs[:, 0], pcs[:, 1]
    prof["group"] = prof["cluster"].map(_names(prof.groupby("cluster")[FEATURES].mean()))
    return prof.drop(columns="cluster")
