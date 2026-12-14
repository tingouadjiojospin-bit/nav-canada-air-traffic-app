import pandas as pd

from airtraffic.data import build_monthly


def raw_table():
    rows = []
    for airport, n in [("Alpha, Ontario", 12), ("Beta, Quebec", 12), ("Gamma, Alberta", 5)]:
        for d in pd.date_range("2020-01-01", periods=n, freq="MS"):
            for cls, v in [("Total, itinerant and local movements", 100), ("Itinerant movements", 60),
                           ("Local movements", 40), ("Civil local movements", 30)]:
                rows.append({"REF_DATE": d.strftime("%Y-%m"), "Airports": airport.replace(" ", "\xa0", 1),
                             "Class of operation": cls, "VALUE": v})
    rows.append({"REF_DATE": "2020-01", "Airports": "Total, all airports",
                 "Class of operation": "Total, itinerant and local movements", "VALUE": 999})
    return pd.DataFrame(rows)


def test_build_monthly_one_row_per_airport_and_month():
    df = build_monthly(raw_table(), min_months=10)
    assert len(df) == 24
    assert set(df["airport"]) == {"Alpha, Ontario", "Beta, Quebec"}
    assert set(df["province"]) == {"Ontario", "Quebec"}
    assert (df["total"] == df["itinerant"] + df["local"]).all()


def test_build_monthly_drops_short_airports():
    df = build_monthly(raw_table(), min_months=10)
    assert "Gamma, Alberta" not in set(df["airport"])


def test_build_monthly_fills_small_gaps():
    raw = raw_table()
    raw = raw[~((raw["Airports"].str.startswith("Alpha")) & (raw["REF_DATE"] == "2020-05"))]
    df = build_monthly(raw, min_months=10)
    alpha = df[df["airport"] == "Alpha, Ontario"]
    assert len(alpha) == 12 and alpha["total"].eq(100).all()
