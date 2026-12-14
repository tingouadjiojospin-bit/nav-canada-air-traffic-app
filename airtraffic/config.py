"""Settings used everywhere in the project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

STATCAN_URL = "https://www150.statcan.gc.ca/n1/tbl/csv/23100296-eng.zip"
OURAIRPORTS_URL = "https://davidmegginson.github.io/ourairports-data/airports.csv"

MIN_MONTHS = 80        # keep airports with at least this many months of data
HORIZON = 12           # forecast 12 months ahead
N_ORIGINS = 3          # number of cut dates in the backtest
ORIGIN_STEP = 6        # months between two cut dates
INTERVAL = 0.80        # level of the prediction intervals
RANDOM_STATE = 42

COVID_START = "2020-03-01"
COVID_END = "2021-12-01"
ETS_START = "2022-01-01"   # ETS is trained after COVID-19 so the trend is not broken

CLUSTER_FEATURES = ["log_size", "itinerant_share", "summer_ratio", "seasonality_cv"]
MODELS = ["ensemble", "ets", "seasonal_naive", "random_forest", "gradient_boosting"]
