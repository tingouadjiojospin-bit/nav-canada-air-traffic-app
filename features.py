"""Feature engineering shared by the training script and the Streamlit app."""
import numpy as np
import pandas as pd

BASE_FEATURES = ['lag1', 'lag2', 'lag3', 'lag12', 'roll3', 'growth', 'month_sin', 'month_cos', 'covid']
COVID_START, COVID_END = '2020-03-01', '2021-12-01'


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add lag, trend, calendar and COVID features to a monthly airport table.

    df needs the columns: date, airport, province, total.
    The target is log_mov = log(1 + total movements).
    """
    d = df.sort_values(['airport', 'date']).copy()
    d['log_mov'] = np.log1p(d['total'])
    g = d.groupby('airport')['log_mov']
    for k in [1, 2, 3, 12]:
        d[f'lag{k}'] = g.shift(k)
    d['roll3'] = d[['lag1', 'lag2', 'lag3']].mean(axis=1)
    d['growth'] = d['lag1'] - d['lag12']
    d['month_sin'] = np.sin(2 * np.pi * d['date'].dt.month / 12)
    d['month_cos'] = np.cos(2 * np.pi * d['date'].dt.month / 12)
    d['covid'] = d['date'].between(COVID_START, COVID_END).astype(int)
    return d


def add_province_columns(d: pd.DataFrame, provinces: list) -> pd.DataFrame:
    """One-hot encode the province with a fixed list of columns."""
    for p in provinces:
        d[f'prov_{p}'] = (d['province'] == p).astype(int)
    return d


def feature_names(provinces: list) -> list:
    return BASE_FEATURES + [f'prov_{p}' for p in provinces]


def forecast_airport(model, history: pd.DataFrame, provinces: list, months: int = 6) -> pd.DataFrame:
    """Recursive forecast: each predicted month becomes the lag of the next month.

    history: rows of one airport with the columns date, province, total (sorted by date).
    """
    h = history.sort_values('date')
    logs = list(np.log1p(h['total'].values))
    last = h['date'].max()
    province = h['province'].iloc[0]
    rows = []
    for i in range(1, months + 1):
        d = last + pd.DateOffset(months=i)
        x = {'lag1': logs[-1], 'lag2': logs[-2], 'lag3': logs[-3], 'lag12': logs[-12],
             'month_sin': np.sin(2 * np.pi * d.month / 12), 'month_cos': np.cos(2 * np.pi * d.month / 12),
             'covid': 0}
        x['roll3'] = np.mean([x['lag1'], x['lag2'], x['lag3']])
        x['growth'] = x['lag1'] - x['lag12']
        for p in provinces:
            x[f'prov_{p}'] = int(p == province)
        pred = model.predict(pd.DataFrame([x])[feature_names(provinces)])[0]
        logs.append(pred)
        rows.append({'date': d, 'forecast': float(np.expm1(pred)), 'same_month_last_year': float(np.expm1(logs[-13]))})
    return pd.DataFrame(rows)
