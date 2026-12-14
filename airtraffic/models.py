"""Forecasting models, backtest, metrics and conformal prediction intervals."""
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from .config import ETS_START, HORIZON, INTERVAL, RANDOM_STATE
from .features import HISTORY, feature_names, log_matrix, make_training_table, step_features

RF_PARAMS = dict(n_estimators=300, min_samples_leaf=20, max_features=0.3, n_jobs=-1, random_state=RANDOM_STATE)
GB_PARAMS = dict(max_iter=150, learning_rate=0.03, max_depth=3, min_samples_leaf=50, l2_regularization=5.0,
                 random_state=RANDOM_STATE)
KEYS = ["airport", "date", "horizon"]


def _active_airports(L):
    """Airports with data in the last month and enough history."""
    last, n = L.iloc[-1], L.notna().sum()
    return [a for a in L.columns if pd.notna(last[a]) and n[a] > HISTORY]


def _future(L, horizon):
    return pd.date_range(L.index[-1] + pd.DateOffset(months=1), periods=horizon, freq="MS")


def _rows(airport, dates, values):
    return pd.DataFrame({"airport": airport, "date": dates, "horizon": np.arange(1, len(dates) + 1),
                         "log_forecast": np.asarray(values, dtype=float)})


def seasonal_naive(monthly, horizon=HORIZON, L=None):
    """Same month last year."""
    L = log_matrix(monthly) if L is None else L
    dates, out = _future(L, horizon), []
    for a in _active_airports(L):
        s = L[a]
        vals = [s.get(d - pd.DateOffset(months=12 * ((h - 1) // 12 + 1)), np.nan) for h, d in enumerate(dates, 1)]
        out.append(_rows(a, dates, vals))
    return pd.concat(out, ignore_index=True)


def ets(monthly, horizon=HORIZON, L=None):
    """Holt-Winters (damped additive trend, additive seasonality) on the log traffic since 2022."""
    L = log_matrix(monthly) if L is None else L
    dates = _future(L, horizon)
    naive = seasonal_naive(monthly, horizon, L).set_index(["airport", "horizon"])["log_forecast"]
    out = []
    for a in _active_airports(L):
        y = L[a].loc[ETS_START:].dropna()
        try:
            if len(y) < 30:
                raise ValueError("too short")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = ExponentialSmoothing(y.values, trend="add", damped_trend=True, seasonal="add",
                                           seasonal_periods=12, initialization_method="estimated").fit()
                vals = fit.forecast(horizon)
            if not np.all(np.isfinite(vals)):
                raise ValueError("bad forecast")
        except Exception:
            vals = naive.loc[a].values
        out.append(_rows(a, dates, np.maximum(vals, 0)))
    return pd.concat(out, ignore_index=True)


def fit_tree(monthly, kind, L=None):
    """One global model for all airports. kind = 'random_forest' or 'gradient_boosting'."""
    provinces = sorted(monthly["province"].unique())
    table = make_training_table(monthly, provinces, L)
    model = RandomForestRegressor(**RF_PARAMS) if kind == "random_forest" else HistGradientBoostingRegressor(**GB_PARAMS)
    model.fit(table[feature_names(provinces)], table["target"])
    return model, provinces


def tree_forecast(model, provinces, monthly, horizon=HORIZON, L=None, return_first_X=False):
    """Recursive forecast: each predicted month is used to build the features of the next one."""
    L = log_matrix(monthly) if L is None else L
    dates, names = _future(L, horizon), feature_names(provinces)
    province = monthly.drop_duplicates("airport").set_index("airport")["province"]
    airports = _active_airports(L)
    hist = {a: list(L[a].dropna().values[-(HISTORY + 12):]) for a in airports}
    out, first_X = [], None
    for h, d in enumerate(dates, 1):
        X = pd.DataFrame([step_features(hist[a], d, province[a], provinces) for a in airports], index=airports)
        X.index.name = "airport"
        if h == 1:
            first_X = X[names]
        pred = np.maximum(model.predict(X[names]) + X["lag12"].values, 0)
        for a, p in zip(airports, pred):
            hist[a].append(p)
        out.append(pd.DataFrame({"airport": airports, "date": d, "horizon": h, "log_forecast": pred}))
    fc = pd.concat(out, ignore_index=True)
    return (fc, first_X) if return_first_X else fc


def all_forecasts(monthly, horizon=HORIZON):
    """Forecasts of the 5 models, in log scale."""
    L = log_matrix(monthly)
    parts = {"seasonal_naive": seasonal_naive(monthly, horizon, L), "ets": ets(monthly, horizon, L)}
    for kind in ["random_forest", "gradient_boosting"]:
        model, provinces = fit_tree(monthly, kind, L)
        parts[kind] = tree_forecast(model, provinces, monthly, horizon, L)
    ens = parts["ets"].merge(parts["seasonal_naive"], on=KEYS, suffixes=("_ets", "_naive"))
    ens["log_forecast"] = ens[["log_forecast_ets", "log_forecast_naive"]].mean(axis=1)
    parts["ensemble"] = ens[KEYS + ["log_forecast"]]
    return pd.concat([p.assign(model=m) for m, p in parts.items()], ignore_index=True)


def backtest(monthly, origins, horizon=HORIZON):
    """Rolling-origin backtest: train before each cut date, forecast the next months, compare."""
    actual = monthly[["airport", "date", "total"]].rename(columns={"total": "actual"})
    out = []
    for origin in origins:
        origin = pd.Timestamp(origin)
        train = monthly[monthly["date"] <= origin]
        size = (train[train["date"] > origin - pd.DateOffset(months=12)]
                .groupby("airport")["total"].mean().rename("size"))
        fc = all_forecasts(train, horizon).merge(actual, on=["airport", "date"]).merge(size, on="airport", how="left")
        out.append(fc.assign(origin=origin))
    bt = pd.concat(out, ignore_index=True).dropna(subset=["log_forecast", "actual"])
    bt["forecast"] = np.expm1(bt["log_forecast"])
    return bt


def wape(actual, pred):
    """Weighted absolute percentage error, in %."""
    a, p = np.asarray(actual, dtype=float), np.asarray(pred, dtype=float)
    return float(100 * np.abs(a - p).sum() / np.abs(a).sum())


def _scores(g):
    a, p = g["actual"].values, g["forecast"].values
    return {"wape": wape(a, p), "mae": float(np.mean(np.abs(a - p))), "rmse": float(np.sqrt(np.mean((a - p) ** 2))),
            "bias_pct": float(100 * (p - a).sum() / a.sum())}


def score_models(bt):
    s = pd.DataFrame([{"model": m, **_scores(g)} for m, g in bt.groupby("model")])
    naive = s.set_index("model")["wape"].get("seasonal_naive", np.nan)
    s["skill_vs_naive"] = 1 - s["wape"] / naive
    return s.sort_values("wape").reset_index(drop=True)


def scores_by_horizon(bt):
    return pd.DataFrame([{"model": m, "horizon": h, "wape": wape(g["actual"], g["forecast"])}
                         for (m, h), g in bt.groupby(["model", "horizon"])])


def size_group(size, cuts):
    """0 = small, 1 = medium, 2 = large airport."""
    return np.digitize(np.asarray(size, dtype=float), cuts)


def interval_table(bt, cuts, level=INTERVAL):
    """Split conformal: quantiles of the backtest errors (log scale) by model, horizon and size."""
    d = bt.assign(group=size_group(bt["size"], cuts), resid=np.log1p(bt["actual"]) - bt["log_forecast"])
    lo, hi = (1 - level) / 2, 1 - (1 - level) / 2
    q = d.groupby(["model", "horizon", "group"])["resid"].quantile([lo, hi]).unstack()
    q.columns = ["q_lo", "q_hi"]
    return q.reset_index()


def add_intervals(fc, q, size, cuts):
    """Add forecast, lower and upper (number of movements) to a table of log forecasts."""
    fc = fc.assign(group=size_group(fc["airport"].map(size), cuts)).merge(q, on=["model", "horizon", "group"], how="left")
    fc["forecast"] = np.expm1(fc["log_forecast"]).clip(lower=0)
    fc["lower"] = np.expm1(fc["log_forecast"] + fc["q_lo"].fillna(0)).clip(lower=0)
    fc["upper"] = np.expm1(fc["log_forecast"] + fc["q_hi"].fillna(0)).clip(lower=0)
    return fc.drop(columns=["group", "q_lo", "q_hi"])


def interval_coverage(bt, cuts, level=INTERVAL):
    """Leave one origin out: intervals built on the other origins, checked on this one."""
    out = []
    for o in bt["origin"].unique():
        test = bt[bt["origin"] == o]
        q = interval_table(bt[bt["origin"] != o], cuts, level)
        test = add_intervals(test, q, test.groupby("airport")["size"].first(), cuts)
        out.append(test.assign(inside=test["actual"].between(test["lower"], test["upper"])))
    d = pd.concat(out)
    return d.groupby("model")["inside"].mean().mul(100).rename("coverage").reset_index()
