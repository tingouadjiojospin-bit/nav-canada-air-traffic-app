"""Canadian Air Traffic Explorer - Streamlit app built on NAV CANADA aircraft movement data."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.ensemble import RandomForestRegressor

from features import add_features, add_province_columns, feature_names, forecast_airport

DATA = Path(__file__).parent / 'data'
RF_PARAMS = dict(n_estimators=200, max_depth=15, max_features=0.5, min_samples_leaf=5, random_state=42, n_jobs=-1)
GROUP_COLORS = {'Commercial (year-round)': '#2a6fdb', 'Training / local flights': '#e07b39',
                'Small seasonal': '#2e9e5b', 'Northern remote': '#9b59b6'}

st.set_page_config(page_title='Canadian Air Traffic Explorer', page_icon='✈️', layout='wide')


@st.cache_data
def load_data():
    df = pd.read_csv(DATA / 'airport_monthly.csv', parse_dates=['date'])
    clusters = pd.read_csv(DATA / 'airport_clusters.csv')
    metrics = json.loads((DATA / 'metrics.json').read_text())
    return df, clusters, metrics


@st.cache_resource(show_spinner='Training the forecasting model (first visit only)...')
def train_model(df):
    provinces = sorted(df['province'].unique())
    d = add_province_columns(add_features(df), provinces).dropna(subset=['lag1', 'lag2', 'lag3', 'lag12'])
    model = RandomForestRegressor(**RF_PARAMS).fit(d[feature_names(provinces)], d['log_mov'])
    return model, provinces


def short(name):
    return name.split(',')[0]


df, clusters, metrics = load_data()
airports = sorted(df['airport'].unique())
default_airport = 'Ottawa/Macdonald-Cartier International, Ontario'
last_month = df['date'].max()

# ---------------- sidebar
st.sidebar.title('✈️ Air Traffic Explorer')
st.sidebar.markdown('Monthly aircraft movements (take-offs and landings) at Canadian airports '
                    'with NAV CANADA towers and flight service stations.')
airport = st.sidebar.selectbox('Airport', airports, index=airports.index(default_airport) if default_airport in airports else 0)
st.sidebar.caption(f'Data: Statistics Canada, table 23-10-0296-01 (Open Licence). '
                   f"{df['airport'].nunique()} airports, {df['date'].min():%b %Y} to {last_month:%b %Y}.")
st.sidebar.markdown('[Source code on GitHub](https://github.com/tingouadjiojospin-bit/nav-canada-air-traffic-app)')

st.title('Canadian Air Traffic Explorer')
tab1, tab2, tab3, tab4 = st.tabs(['📊 Overview', '🛫 Airport explorer', '📈 Forecast', '🧭 Airport types'])

# ---------------- overview
with tab1:
    nat = df.groupby('date')[['total', 'itinerant', 'local']].sum().reset_index()
    cur = nat[nat['date'] == last_month]['total'].iloc[0]
    prev = nat[nat['date'] == last_month - pd.DateOffset(years=1)]['total'].iloc[0]
    last12 = nat[nat['date'] > last_month - pd.DateOffset(months=12)]['total'].sum()
    pre = nat[nat['date'].dt.year == 2019]['total'].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f'Movements in {last_month:%b %Y}', f'{cur:,.0f}', f'{(cur / prev - 1) * 100:+.1f}% vs last year')
    c2.metric('Last 12 months', f'{last12 / 1e6:.2f} M')
    c3.metric('Compared to 2019', f'{last12 / pre * 100:.0f}%')
    c4.metric('Airports', f"{df['airport'].nunique()}")

    fig = px.line(nat, x='date', y=['itinerant', 'local'], labels={'value': 'Movements', 'date': '', 'variable': ''},
                  title='Monthly movements in Canada: itinerant vs local flights')
    fig.add_vrect(x0='2020-03-01', x1='2021-12-01', fillcolor='red', opacity=0.08, line_width=0,
                  annotation_text='COVID-19', annotation_position='top left')
    st.plotly_chart(fig, width='stretch')

    top = (df[df['date'] > last_month - pd.DateOffset(months=12)].groupby('airport')['total'].sum()
           .sort_values(ascending=False).head(15).reset_index())
    top['airport'] = top['airport'].map(short)
    fig = px.bar(top.iloc[::-1], x='total', y='airport', orientation='h', labels={'total': 'Movements (last 12 months)', 'airport': ''},
                 title='Busiest airports in the last 12 months')
    st.plotly_chart(fig, width='stretch')

# ---------------- airport explorer
with tab2:
    a = df[df['airport'] == airport].sort_values('date')
    g = clusters.loc[clusters['airport'] == airport, 'group']
    l12 = a[a['date'] > last_month - pd.DateOffset(months=12)]
    p12 = a[(a['date'] <= last_month - pd.DateOffset(months=12)) & (a['date'] > last_month - pd.DateOffset(months=24))]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Average per month (last 12 months)', f"{l12['total'].mean():,.0f}",
              f"{(l12['total'].sum() / p12['total'].sum() - 1) * 100:+.1f}% vs previous year" if len(p12) else None)
    c2.metric('Itinerant share', f"{l12['itinerant'].sum() / l12['total'].sum():.0%}")
    busiest = int(a.groupby(a['date'].dt.month)['total'].mean().idxmax())
    c3.metric('Busiest month (average)', pd.Timestamp(2000, busiest, 1).strftime('%B'))
    c4.metric('Airport type', g.iloc[0] if len(g) else 'n/a')

    fig = px.line(a, x='date', y=['total', 'itinerant', 'local'], labels={'value': 'Movements', 'date': '', 'variable': ''},
                  title=f'{short(airport)}: monthly movements')
    st.plotly_chart(fig, width='stretch')

    seas = a[(a['date'] >= '2023-01-01') & (a['date'] <= '2025-12-01')].groupby(a['date'].dt.month)['total'].mean()
    seas.index = [pd.Timestamp(2000, m, 1).strftime('%b') for m in seas.index]
    fig = px.bar(x=seas.index, y=seas.values, labels={'x': '', 'y': 'Average movements'},
                 title='Seasonal profile (average by month, 2023-2025)')
    st.plotly_chart(fig, width='stretch')

# ---------------- forecast
with tab3:
    model, provinces = train_model(df)
    months = st.slider('Months to forecast', 1, 12, 6)
    hist = df[df['airport'] == airport].sort_values('date')
    fc = forecast_airport(model, hist, provinces, months)
    recent = hist[hist['date'] > last_month - pd.DateOffset(months=36)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=recent['date'], y=recent['total'], name='History', line=dict(color='black')))
    fig.add_trace(go.Scatter(x=fc['date'], y=fc['forecast'], name='Forecast', mode='lines+markers',
                             line=dict(color='#d62728', dash='dash')))
    fig.add_trace(go.Scatter(x=fc['date'], y=fc['same_month_last_year'], name='Same month last year',
                             mode='markers', marker=dict(color='gray', symbol='x')))
    fig.update_layout(title=f'{short(airport)}: forecast of the next {months} months', yaxis_title='Movements')
    st.plotly_chart(fig, width='stretch')
    table = fc.assign(month=fc['date'].dt.strftime('%b %Y'))[['month', 'forecast', 'same_month_last_year']]
    table.columns = ['Month', 'Forecast', 'Same month last year']
    st.dataframe(table.style.format({'Forecast': '{:,.0f}', 'Same month last year': '{:,.0f}'}), hide_index=True)

    st.subheader('How good is the model?')
    m1, m2, m3 = st.columns(3)
    m1.metric('Error on total traffic (WAPE)', f"{metrics['wape']:.1f}%",
              f"{metrics['wape'] - metrics['baseline_wape']:+.1f} pts vs same month last year", delta_color='inverse')
    m2.metric('Mean absolute error', f"{metrics['mae']:,.0f} movements")
    m3.metric('R²', f"{metrics['r2']:.3f}")
    st.caption(f"Backtest: the model was trained without the last 12 months ({metrics['test_period']}) and tested on them, "
               f"for {metrics['airports']} airports. Model: Random Forest on lags (1, 2, 3 and 12 months), "
               'rolling mean, growth, month and province, trained on the log of the movements.')

# ---------------- airport types
with tab4:
    st.markdown('Airports grouped by **K-Means** on 4 features: size, share of itinerant flights, '
                'summer peak and seasonality (2023-2025).')
    cl = clusters.copy()
    cl['name'] = cl['airport'].map(short)
    cl['selected'] = np.where(cl['airport'] == airport, 14, 7)
    fig = px.scatter(cl, x='pc1', y='pc2', color='group', size='selected', hover_name='name', color_discrete_map=GROUP_COLORS,
                     hover_data={'avg_movements': ':,.0f', 'itinerant_share': ':.0%', 'summer_ratio': ':.2f',
                                 'pc1': False, 'pc2': False, 'selected': False},
                     labels={'pc1': 'Component 1', 'pc2': 'Component 2', 'group': ''},
                     title='Map of the airports (PCA projection), the bigger point is the selected airport')
    st.plotly_chart(fig, width='stretch')

    summary = cl.groupby('group').agg(Airports=('airport', 'size'), **{'Median movements / month': ('avg_movements', 'median')},
                                      **{'Itinerant share': ('itinerant_share', 'mean')}, **{'Summer ratio': ('summer_ratio', 'mean')})
    st.dataframe(summary.style.format({'Median movements / month': '{:,.0f}', 'Itinerant share': '{:.0%}', 'Summer ratio': '{:.2f}'}))

    if airport in set(cl['airport']):
        row = cl[cl['airport'] == airport].iloc[0]
        f = ['log_size', 'itinerant_share', 'summer_ratio', 'seasonality_cv']
        z = (cl[f] - cl[f].mean()) / cl[f].std()
        dist = np.linalg.norm(z.values - z[cl['airport'] == airport].values, axis=1)
        similar = cl.assign(dist=dist).sort_values('dist')['name'].iloc[1:6].tolist()
        st.info(f"**{short(airport)}** is a **{row['group']}** airport. Most similar airports: {', '.join(similar)}.")
