import numpy as np

from airtraffic.features import feature_names, make_training_table, step_features


def test_target_is_change_vs_same_month_last_year(monthly):
    provinces = sorted(monthly["province"].unique())
    table = make_training_table(monthly, provinces)
    assert np.allclose(table["target"], table["log_mov"] - table["lag12"])
    assert not table["date"].between("2020-03-01", "2021-12-01").any()


def test_step_features_match_training_table(monthly):
    """The features used for forecasting are the same as the ones used for training."""
    provinces = sorted(monthly["province"].unique())
    table = make_training_table(monthly, provinces)
    row = table.iloc[-1]
    hist = monthly[(monthly["airport"] == row["airport"]) & (monthly["date"] < row["date"])].sort_values("date")
    x = step_features(list(np.log1p(hist["total"].values)), row["date"], row["province"], provinces)
    for name in feature_names(provinces):
        assert np.isclose(x[name], row[name]), name
