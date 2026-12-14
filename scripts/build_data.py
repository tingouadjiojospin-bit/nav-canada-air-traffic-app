"""Full pipeline: download, clean, backtest, forecast, explain and detect anomalies.

Run from the project folder:  python scripts/build_data.py   (a few minutes)
It writes all the files that the app reads in data/.
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from airtraffic import models  # noqa: E402
from airtraffic.anomalies import detect_anomalies  # noqa: E402
from airtraffic.clustering import cluster_airports  # noqa: E402
from airtraffic.config import DATA, HORIZON, INTERVAL, N_ORIGINS, ORIGIN_STEP, OURAIRPORTS_URL  # noqa: E402
from airtraffic.data import build_monthly, download_statcan  # noqa: E402
from airtraffic.features import feature_names, log_matrix, make_training_table  # noqa: E402
from airtraffic.geo import match_airports  # noqa: E402

DATE_FMT = "%Y-%m-%d"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def explain(df):
    """Permutation importance and SHAP values of the Random Forest."""
    import shap
    from sklearn.inspection import permutation_importance

    L = log_matrix(df)
    model, provinces = models.fit_tree(df, "random_forest", L)
    names = feature_names(provinces)
    prov_cols = [n for n in names if n.startswith("prov_")]

    table = make_training_table(df, provinces, L)
    recent = table[table["date"] > table["date"].max() - pd.DateOffset(months=12)]
    pi = permutation_importance(model, recent[names], recent["target"], n_repeats=5, random_state=0,
                                scoring="neg_mean_absolute_error")
    imp = pd.Series(pi.importances_mean, index=names)
    imp = imp.groupby(lambda n: "province" if n.startswith("prov_") else n).sum().sort_values(ascending=False)
    imp.rename("importance").rename_axis("feature").reset_index().to_csv(DATA / "feature_importance.csv", index=False)

    _, X = models.tree_forecast(model, provinces, df, 1, L, return_first_X=True)
    sv = pd.DataFrame(shap.TreeExplainer(model).shap_values(X), index=X.index, columns=names)
    sv["province"] = sv[prov_cols].sum(axis=1)
    sv = sv.drop(columns=prov_cols)
    values = X.drop(columns=prov_cols)
    long = sv.stack().rename("shap").rename_axis(["airport", "feature"]).reset_index()
    vals = values.stack().rename("value").rename_axis(["airport", "feature"]).reset_index()
    long.merge(vals, on=["airport", "feature"], how="left").round(5).to_csv(DATA / "shap_next_month.csv", index=False)


def main():
    DATA.mkdir(exist_ok=True)
    log("Downloading Statistics Canada data")
    df = build_monthly(download_statcan())
    first, last = df["date"].min(), df["date"].max()
    log(f"{df['airport'].nunique()} airports, {first:%Y-%m} to {last:%Y-%m}")
    df.to_csv(DATA / "airport_monthly.csv", index=False, date_format=DATE_FMT)

    ourairports = pd.read_csv(OURAIRPORTS_URL, keep_default_na=False, na_values=[""], low_memory=False)
    info = match_airports(sorted(df["airport"].unique()), ourairports).merge(cluster_airports(df), on="airport", how="left")
    info["name"] = info["airport"].str.rsplit(", ", n=1).str[0]
    info["province"] = info["airport"].str.rsplit(", ", n=1).str[-1]
    info.round(4).to_csv(DATA / "airport_info.csv", index=False)
    log(f"Coordinates for {info['lat'].notna().sum()} airports, groups: {info['group'].value_counts().to_dict()}")

    origins = [last - pd.DateOffset(months=HORIZON + ORIGIN_STEP * k) for k in reversed(range(N_ORIGINS))]
    log(f"Backtest origins: {[f'{o:%Y-%m}' for o in origins]}")
    bt = models.backtest(df, origins, HORIZON)
    size_now = df[df["date"] > last - pd.DateOffset(months=12)].groupby("airport")["total"].mean()
    cuts = list(np.quantile(size_now, [1 / 3, 2 / 3]))
    scores = models.score_models(bt).merge(models.interval_coverage(bt, cuts), on="model", how="left")
    print(scores.round(3).to_string(), flush=True)
    keep = ["model", "origin", "airport", "date", "horizon", "forecast", "actual"]
    bt[keep].round(1).to_csv(DATA / "backtest.csv", index=False, date_format=DATE_FMT)
    scores.round(4).to_csv(DATA / "model_scores.csv", index=False)
    models.scores_by_horizon(bt).round(4).to_csv(DATA / "model_scores_by_horizon.csv", index=False)

    log("Final forecasts")
    fc = models.add_intervals(models.all_forecasts(df, HORIZON), models.interval_table(bt, cuts), size_now, cuts)
    fc[["model", "airport", "date", "horizon", "forecast", "lower", "upper"]].round(1).to_csv(
        DATA / "forecasts.csv", index=False, date_format=DATE_FMT)

    log("Explaining random_forest")
    explain(df)

    log("Detecting anomalies")
    an = detect_anomalies(df)
    an.round(3).to_csv(DATA / "anomalies.csv", index=False, date_format=DATE_FMT)

    meta = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "first_month": f"{first:%Y-%m}", "last_month": f"{last:%Y-%m}",
        "airports": int(df["airport"].nunique()),
        "best_model": scores["model"].iloc[0], "explained_model": "random_forest",
        "backtest_origins": [f"{o:%Y-%m}" for o in origins], "horizon": HORIZON, "interval": INTERVAL,
        "anomalies": int(len(an)),
        "anomalies_last12": int(((an["date"] > last - pd.DateOffset(months=12)) & ~an["covid_period"]).sum()),
    }
    (DATA / "meta.json").write_text(json.dumps(meta, indent=2))
    log(f"Done. Best model: {meta['best_model']}")


if __name__ == "__main__":
    main()
