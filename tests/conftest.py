import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def monthly():
    """Synthetic monthly data: 6 airports with trend, seasonality and noise, 2019-01 to 2025-12."""
    rng = np.random.default_rng(0)
    dates = pd.date_range("2019-01-01", "2025-12-01", freq="MS")
    rows = []
    for i in range(6):
        base = 500 * (i + 1)
        season = 1 + 0.3 * np.sin(2 * np.pi * (dates.month - 4) / 12)
        trend = 1 + 0.02 * np.arange(len(dates)) / 12
        total = base * season * trend * rng.lognormal(0, 0.05, len(dates))
        province = "Ontario" if i % 2 else "Quebec"
        for d, v in zip(dates, total):
            rows.append({"date": d, "airport": f"Airport {i}, {province}", "province": province,
                         "total": round(v), "itinerant": round(v * 0.6), "local": round(v) - round(v * 0.6)})
    return pd.DataFrame(rows)
