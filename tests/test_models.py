import numpy as np
import pandas as pd

from airtraffic import models


def test_seasonal_naive_repeats_last_year(monthly):
    fc = models.seasonal_naive(monthly, horizon=3)
    a = fc["airport"].iloc[0]
    last_year = monthly[(monthly["airport"] == a) & (monthly["date"] == "2025-01-01")]["total"].iloc[0]
    got = fc[(fc["airport"] == a) & (fc["horizon"] == 1)]["log_forecast"].iloc[0]
    assert np.isclose(np.expm1(got), last_year)


def test_tree_forecast_is_reasonable(monthly):
    model, provinces = models.fit_tree(monthly, "random_forest")
    fc = models.tree_forecast(model, provinces, monthly, horizon=12)
    assert len(fc) == 6 * 12 and fc["log_forecast"].notna().all()
    actual_last_year = monthly[monthly["date"].dt.year == 2025]["total"].sum()
    assert 0.8 < np.expm1(fc["log_forecast"]).sum() / actual_last_year < 1.3


def test_backtest_scores_and_intervals(monthly):
    bt = models.backtest(monthly, [pd.Timestamp("2024-12-01")], horizon=6)
    assert set(bt["model"]) == {"seasonal_naive", "ets", "random_forest", "gradient_boosting", "ensemble"}
    assert bt["date"].min() > pd.Timestamp("2024-12-01")
    scores = models.score_models(bt)
    assert (scores["wape"] > 0).all() and scores["wape"].is_monotonic_increasing
    q = models.interval_table(bt, cuts=[1000, 2000], level=0.8)
    assert (q["q_lo"] <= q["q_hi"]).all()


def test_wape():
    assert models.wape([100, 100], [90, 110]) == 10.0
