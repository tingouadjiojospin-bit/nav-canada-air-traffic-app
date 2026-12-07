"""Prepare the data used by the Streamlit app.

1. Download the monthly aircraft movements of NAV CANADA airports (Statistics Canada, table 23-10-0296-01).
2. Clean the data and save one row per airport and month.
3. Evaluate the forecasting model on the last 12 months (backtest) and save the metrics.
4. Group the airports by traffic profile with K-Means and save the clusters.

Run:  python train.py
"""
import json
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

from features import add_features, add_province_columns, feature_names

URL = 'https://www150.statcan.gc.ca/n1/tbl/csv/23100296-eng.zip'
DATA = Path('data')
CLASSES = {'Total, itinerant and local movements': 'total',
           'Itinerant movements': 'itinerant',
           'Local movements': 'local'}
RF_PARAMS = dict(n_estimators=200, max_depth=15, max_features=0.5, min_samples_leaf=5, random_state=42, n_jobs=-1)


def download(path: Path) -> pd.DataFrame:
    if not path.exists():
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as r:
            path.write_bytes(r.read())
    with zipfile.ZipFile(path) as z:
        return pd.read_csv(z.open('23100296.csv'), low_memory=False)


def build_monthly(raw: pd.DataFrame) -> pd.DataFrame:
    raw = raw.copy()
    raw['Airports'] = raw['Airports'].str.replace('\xa0', ' ', regex=False)
    raw = raw[raw['Class of operation'].isin(CLASSES) & ~raw['Airports'].str.startswith('Total')]
    raw['class'] = raw['Class of operation'].map(CLASSES)
    df = raw.pivot_table(index=['Airports', 'REF_DATE'], columns='class', values='VALUE', aggfunc='first').reset_index()
    df = df.rename(columns={'Airports': 'airport'})
    df['date'] = pd.to_datetime(df['REF_DATE'])
    df['province'] = df['airport'].str.split(',').str[-1].str.strip()

    # keep airports with at least 80 months of data and fill small gaps
    counts = df.dropna(subset=['total']).groupby('airport').size()
    df = df[df['airport'].isin(counts[counts >= 80].index)].sort_values(['airport', 'date'])
    cols = ['total', 'itinerant', 'local']
    df[cols] = df.groupby('airport')[cols].transform(lambda s: s.interpolate(limit=3, limit_direction='both'))
    df['local'] = df['local'].fillna(df['total'] - df['itinerant'])
    df = df.dropna(subset=['total', 'itinerant'])
    return df[['date', 'airport', 'province', 'total', 'itinerant', 'local']].reset_index(drop=True)


def evaluate_forecast(df: pd.DataFrame, provinces: list) -> dict:
    d = add_province_columns(add_features(df), provinces).dropna(subset=['lag1', 'lag2', 'lag3', 'lag12'])
    feats = feature_names(provinces)
    test_start = d['date'].max() - pd.DateOffset(months=11)
    train, test = d[d['date'] < test_start], d[d['date'] >= test_start]
    model = RandomForestRegressor(**RF_PARAMS).fit(train[feats], train['log_mov'])
    actual, pred = test['total'].values, np.expm1(model.predict(test[feats]))
    naive = np.expm1(test['lag12'].values)

    def wape(a, p):
        return float(np.abs(a - p).sum() / a.sum() * 100)

    return {'test_period': f"{test['date'].min():%Y-%m} to {test['date'].max():%Y-%m}",
            'airports': int(d['airport'].nunique()),
            'mae': float(mean_absolute_error(actual, pred)),
            'rmse': float(np.sqrt(mean_squared_error(actual, pred))),
            'r2': float(r2_score(actual, pred)),
            'wape': wape(actual, pred),
            'baseline_wape': wape(actual, naive),
            'baseline_mae': float(mean_absolute_error(actual, naive))}


def cluster_airports(df: pd.DataFrame) -> pd.DataFrame:
    recent = df[(df['date'] >= '2023-01-01') & (df['date'] <= '2025-12-01')].copy()
    recent['month'] = recent['date'].dt.month
    monthly = recent.groupby(['airport', 'month'])['total'].mean().unstack()
    prof = pd.DataFrame({
        'province': recent.groupby('airport')['province'].first(),
        'avg_movements': recent.groupby('airport')['total'].mean(),
        'itinerant_share': recent.groupby('airport')['itinerant'].sum() / recent.groupby('airport')['total'].sum(),
        'summer_ratio': monthly[[6, 7, 8, 9]].mean(axis=1) / monthly.mean(axis=1),
        'seasonality_cv': monthly.std(axis=1) / monthly.mean(axis=1)})
    prof['log_size'] = np.log10(prof['avg_movements'])
    feats = ['log_size', 'itinerant_share', 'summer_ratio', 'seasonality_cv']
    prof = prof.dropna(subset=feats)
    X = prof[feats].clip(prof[feats].quantile(0.02), prof[feats].quantile(0.98), axis=1)
    Xs = StandardScaler().fit_transform(X)
    km = KMeans(n_clusters=4, n_init=10, random_state=42).fit(Xs)
    prof['cluster'] = km.labels_

    # name the clusters from their profile
    s = prof.groupby('cluster')[feats].mean()
    c_train = s['itinerant_share'].idxmin()
    c_north = s['summer_ratio'].idxmin()
    rest = [c for c in s.index if c not in (c_train, c_north)]
    c_seas = s.loc[rest, 'seasonality_cv'].idxmax()
    c_comm = [c for c in rest if c != c_seas][0]
    names = {c_comm: 'Commercial (year-round)', c_train: 'Training / local flights',
             c_seas: 'Small seasonal', c_north: 'Northern remote'}
    prof['group'] = prof['cluster'].map(names)
    pcs = PCA(n_components=2, random_state=42).fit_transform(Xs)
    prof['pc1'], prof['pc2'] = pcs[:, 0], pcs[:, 1]
    prof.index.name = 'airport'
    return prof.reset_index().drop(columns='cluster')


def main():
    DATA.mkdir(exist_ok=True)
    raw = download(Path('23100296-eng.zip'))
    df = build_monthly(raw)
    df.to_csv(DATA / 'airport_monthly.csv', index=False)
    provinces = sorted(df['province'].unique())
    metrics = evaluate_forecast(df, provinces)
    (DATA / 'metrics.json').write_text(json.dumps(metrics, indent=2))
    clusters = cluster_airports(df)
    clusters.to_csv(DATA / 'airport_clusters.csv', index=False)
    print(f"{df['airport'].nunique()} airports, {df['date'].min():%Y-%m} to {df['date'].max():%Y-%m}")
    print('Backtest:', json.dumps(metrics, indent=2))
    print(clusters['group'].value_counts())


if __name__ == '__main__':
    main()
