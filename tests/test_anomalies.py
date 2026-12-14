from airtraffic.anomalies import detect_anomalies


def test_detects_an_injected_spike(monthly):
    df = monthly.copy()
    first = df["airport"].iloc[0]
    spike = (df["airport"] == first) & (df["date"] == "2024-06-01")
    df.loc[spike, "total"] *= 3
    an = detect_anomalies(df)
    hit = an[(an["airport"] == first) & (an["date"] == "2024-06-01")]
    assert len(hit) == 1 and hit["direction"].iloc[0] == "high"
    assert len(an) <= 3  # normal noise is not flagged
