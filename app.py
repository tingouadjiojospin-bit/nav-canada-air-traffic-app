"""Canadian Air Traffic Explorer - Streamlit app built on NAV CANADA aircraft movement data."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
from sklearn.ensemble import RandomForestRegressor

from features import add_features, add_province_columns, feature_names, forecast_airport

DATA = Path(__file__).parent / 'data'
RF_PARAMS = dict(n_estimators=200, max_depth=15, max_features=0.5, min_samples_leaf=5, random_state=42, n_jobs=-1)

# colours of the app
NAVY, BLUE, SKY, AMBER, GREY = '#0b2545', '#13315c', '#1f7ae0', '#f2a541', '#8da2bb'
GROUP_COLORS = {'Commercial (year-round)': SKY, 'Training / local flights': AMBER,
                'Small seasonal': '#2e9e5b', 'Northern remote': '#9b59b6'}

st.set_page_config(page_title='Canadian Air Traffic Explorer', page_icon='✈️', layout='wide')

# one Plotly style for every chart
pio.templates['air'] = go.layout.Template(layout=dict(
    font=dict(family='Inter, Segoe UI, Helvetica, sans-serif', color='#1b2a41', size=13),
    colorway=[SKY, AMBER, '#2e9e5b', '#9b59b6', '#e74c3c'],
    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
    title=dict(font=dict(size=17, color=NAVY), x=0.01, xanchor='left'),
    xaxis=dict(showgrid=False, linecolor='#c9d6e8', ticks='outside', tickcolor='#c9d6e8'),
    yaxis=dict(gridcolor='#e3eaf3', zeroline=False),
    legend=dict(orientation='h', yanchor='bottom', y=1.02, x=0, title=None),
    hovermode='x unified', hoverlabel=dict(bgcolor='white', font_size=13),
    margin=dict(l=10, r=10, t=70, b=10)))
pio.templates.default = 'plotly_white+air'

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1250px;}
.hero {background: linear-gradient(120deg, #0b2545 0%, #13315c 55%, #1f7ae0 100%);
       border-radius: 18px; padding: 28px 34px; margin-bottom: 18px; color: white;
       box-shadow: 0 8px 24px rgba(11, 37, 69, 0.25);}
.hero-title {font-size: 2.1rem; font-weight: 800; letter-spacing: -0.5px;}
.hero-sub {font-size: 1.02rem; opacity: 0.85; margin-top: 4px;}
.hero-chips {margin-top: 14px;}
.chip {display: inline-block; background: rgba(255, 255, 255, 0.14); border: 1px solid rgba(255, 255, 255, 0.25);
       border-radius: 999px; padding: 4px 12px; margin-right: 8px; font-size: 0.85rem;}
[data-testid="stMetric"] {background: white; border-radius: 14px; padding: 16px 18px;
       box-shadow: 0 2px 10px rgba(11, 37, 69, 0.08); border-left: 5px solid #1f7ae0;}
[data-testid="stMetricLabel"] p {font-size: 0.8rem; color: #5b6b82; font-weight: 700;
       text-transform: uppercase; letter-spacing: 0.04em;}
[data-testid="stMetricValue"] {color: #0b2545; font-weight: 800;}
[data-testid="stPlotlyChart"] {background: white; border-radius: 14px; padding: 8px 10px;
       box-shadow: 0 2px 10px rgba(11, 37, 69, 0.06);}
.stTabs [data-baseweb="tab-list"] {gap: 6px;}
.stTabs [data-baseweb="tab"] {background: #e8eff8; border-radius: 10px 10px 0 0; padding: 8px 18px;}
.stTabs [data-baseweb="tab"] p {font-weight: 700; color: #13315c;}
.stTabs [aria-selected="true"] {background: #0b2545;}
.stTabs [aria-selected="true"] p {color: white;}
.stTabs [data-baseweb="tab-highlight"] {background: #f2a541;}
.section {font-size: 1.15rem; font-weight: 800; color: #0b2545; margin: 18px 0 6px 0;
          border-left: 4px solid #f2a541; padding-left: 10px;}
.airport-card {background: white; border-radius: 14px; padding: 16px 22px; margin-bottom: 14px;
               box-shadow: 0 2px 10px rgba(11, 37, 69, 0.08);}
.airport-name {font-size: 1.45rem; font-weight: 800; color: #0b2545;}
.badge {display: inline-block; color: white; border-radius: 999px; padding: 3px 12px;
        font-size: 0.82rem; font-weight: 700; margin-top: 6px;}
.footer {text-align: center; color: #8da2bb; font-size: 0.85rem; margin-top: 30px;}
[data-testid="stSidebar"] {border-right: 1px solid #dbe5f1;}
</style>
""", unsafe_allow_html=True)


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


def section(title):
    st.markdown(f'<div class="section">{title}</div>', unsafe_allow_html=True)


df, clusters, metrics = load_data()
airports = sorted(df['airport'].unique())
default_airport = 'Ottawa/Macdonald-Cartier International, Ontario'
last_month = df['date'].max()
n_airports = df['airport'].nunique()

# ---------------- sidebar
st.sidebar.markdown('## ✈️ Air Traffic Explorer')
st.sidebar.markdown('Monthly aircraft movements (take-offs and landings) at Canadian airports '
                    'with NAV CANADA towers and flight service stations.')
airport = st.sidebar.selectbox('Choose an airport', airports,
                               index=airports.index(default_airport) if default_airport in airports else 0)
st.sidebar.divider()
st.sidebar.caption(f'**Data:** Statistics Canada, table 23-10-0296-01 (Open Licence). '
                   f"{n_airports} airports, {df['date'].min():%b %Y} to {last_month:%b %Y}.")
st.sidebar.markdown('[💻 Source code on GitHub](https://github.com/tingouadjiojospin-bit/nav-canada-air-traffic-app)')

# ---------------- header
st.markdown(f"""
<div class="hero">
  <div class="hero-title">✈️ Canadian Air Traffic Explorer</div>
  <div class="hero-sub">Explore and forecast monthly aircraft movements at Canadian airports</div>
  <div class="hero-chips">
    <span class="chip">🛬 {n_airports} airports</span>
    <span class="chip">📅 {df['date'].min():%Y} to {last_month:%b %Y}</span>
    <span class="chip">🤖 Random Forest forecast</span>
    <span class="chip">🧭 K-Means airport types</span>
  </div>
</div>
""", unsafe_allow_html=True)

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
    c4.metric('Airports', f'{n_airports}')

    section('Traffic in Canada')
    fig = px.area(nat, x='date', y=['itinerant', 'local'], labels={'value': 'Movements', 'date': '', 'variable': ''},
                  color_discrete_sequence=[SKY, AMBER], title='Monthly movements: itinerant vs local flights')
    fig.update_traces(line_width=1.5)
    fig.add_vrect(x0='2020-03-01', x1='2021-12-01', fillcolor='#e74c3c', opacity=0.08, line_width=0,
                  annotation_text='COVID-19', annotation_position='top left')
    st.plotly_chart(fig, width='stretch')

    section('Busiest airports')
    top = (df[df['date'] > last_month - pd.DateOffset(months=12)].groupby('airport')['total'].sum()
           .sort_values(ascending=False).head(15).reset_index())
    top['airport'] = top['airport'].map(short)
    fig = px.bar(top.iloc[::-1], x='total', y='airport', orientation='h', text='total', color='total',
                 color_continuous_scale=['#a9c9f2', SKY, NAVY],
                 labels={'total': 'Movements (last 12 months)', 'airport': ''}, title='Last 12 months, top 15')
    fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside', cliponaxis=False)
    fig.update_layout(coloraxis_showscale=False, hovermode='closest', height=520)
    st.plotly_chart(fig, width='stretch')

# ---------------- airport explorer
with tab2:
    a = df[df['airport'] == airport].sort_values('date')
    g = clusters.loc[clusters['airport'] == airport, 'group']
    group = g.iloc[0] if len(g) else None
    badge = (f'<span class="badge" style="background:{GROUP_COLORS.get(group, GREY)}">{group}</span>' if group else '')
    st.markdown(f'<div class="airport-card"><div class="airport-name">🛫 {short(airport)}</div>'
                f'<div style="color:#5b6b82">{airport.split(", ")[-1]}</div>{badge}</div>', unsafe_allow_html=True)

    l12 = a[a['date'] > last_month - pd.DateOffset(months=12)]
    p12 = a[(a['date'] <= last_month - pd.DateOffset(months=12)) & (a['date'] > last_month - pd.DateOffset(months=24))]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Average per month (last 12 months)', f"{l12['total'].mean():,.0f}",
              f"{(l12['total'].sum() / p12['total'].sum() - 1) * 100:+.1f}% vs previous year" if len(p12) else None)
    c2.metric('Itinerant share', f"{l12['itinerant'].sum() / l12['total'].sum():.0%}")
    busiest = int(a.groupby(a['date'].dt.month)['total'].mean().idxmax())
    c3.metric('Busiest month (average)', pd.Timestamp(2000, busiest, 1).strftime('%B'))
    c4.metric('Record month', f"{a['total'].max():,.0f}", a.loc[a['total'].idxmax(), 'date'].strftime('%b %Y'),
              delta_color='off')

    section('Monthly movements')
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=a['date'], y=a['total'], name='Total', line=dict(color=NAVY, width=2.5),
                             fill='tozeroy', fillcolor='rgba(31, 122, 224, 0.10)'))
    fig.add_trace(go.Scatter(x=a['date'], y=a['itinerant'], name='Itinerant', line=dict(color=SKY, width=1.5)))
    fig.add_trace(go.Scatter(x=a['date'], y=a['local'], name='Local', line=dict(color=AMBER, width=1.5)))
    fig.update_layout(title=f'{short(airport)}', yaxis_title='Movements')
    st.plotly_chart(fig, width='stretch')

    section('Seasonal profile')
    seas = a[(a['date'] >= '2023-01-01') & (a['date'] <= '2025-12-01')].groupby(a['date'].dt.month)['total'].mean()
    colors = [AMBER if m == seas.idxmax() else SKY for m in seas.index]
    labels = [pd.Timestamp(2000, m, 1).strftime('%b') for m in seas.index]
    fig = go.Figure(go.Bar(x=labels, y=seas.values, marker_color=colors, text=seas.values,
                           texttemplate='%{text:,.0f}', textposition='outside', cliponaxis=False))
    fig.update_layout(title='Average movements by month, 2023 to 2025 (busiest month in amber)',
                      yaxis_title='Average movements', hovermode='closest')
    st.plotly_chart(fig, width='stretch')

# ---------------- forecast
with tab3:
    model, provinces = train_model(df)
    months = st.slider('Months to forecast', 1, 12, 6)
    hist = df[df['airport'] == airport].sort_values('date')
    fc = forecast_airport(model, hist, provinces, months)
    recent = hist[hist['date'] > last_month - pd.DateOffset(months=36)]

    c1, c2, c3 = st.columns(3)
    c1.metric(f'Forecast, next {months} months', f"{fc['forecast'].sum():,.0f}")
    c2.metric('Same months last year', f"{fc['same_month_last_year'].sum():,.0f}")
    c3.metric('Expected change', f"{(fc['forecast'].sum() / fc['same_month_last_year'].sum() - 1) * 100:+.1f}%")

    section('Forecast')
    fig = go.Figure()
    fig.add_vrect(x0=fc['date'].min() - pd.DateOffset(days=15), x1=fc['date'].max() + pd.DateOffset(days=15),
                  fillcolor=AMBER, opacity=0.08, line_width=0, annotation_text='Forecast', annotation_position='top left')
    fig.add_trace(go.Scatter(x=recent['date'], y=recent['total'], name='History', line=dict(color=NAVY, width=2.5)))
    fig.add_trace(go.Scatter(x=fc['date'], y=fc['forecast'], name='Forecast', mode='lines+markers',
                             line=dict(color=AMBER, width=3, dash='dash'), marker=dict(size=8)))
    fig.add_trace(go.Scatter(x=fc['date'], y=fc['same_month_last_year'], name='Same month last year',
                             mode='markers', marker=dict(color=GREY, symbol='x', size=9)))
    fig.update_layout(title=f'{short(airport)}: next {months} months', yaxis_title='Movements')
    st.plotly_chart(fig, width='stretch')
    table = fc.assign(month=fc['date'].dt.strftime('%b %Y'))[['month', 'forecast', 'same_month_last_year']]
    table.columns = ['Month', 'Forecast', 'Same month last year']
    st.dataframe(table.style.format({'Forecast': '{:,.0f}', 'Same month last year': '{:,.0f}'}), hide_index=True,
                 width='stretch')

    section('How good is the model?')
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
                'summer peak and seasonality (2023 to 2025).')
    cl = clusters.copy()
    cl['name'] = cl['airport'].map(short)
    cl['selected'] = np.where(cl['airport'] == airport, 16, 7)

    if airport in set(cl['airport']):
        row = cl[cl['airport'] == airport].iloc[0]
        f = ['log_size', 'itinerant_share', 'summer_ratio', 'seasonality_cv']
        z = (cl[f] - cl[f].mean()) / cl[f].std()
        dist = np.linalg.norm(z.values - z[cl['airport'] == airport].values, axis=1)
        similar = cl.assign(dist=dist).sort_values('dist')['name'].iloc[1:6].tolist()
        st.info(f"**{short(airport)}** is a **{row['group']}** airport. Most similar airports: {', '.join(similar)}.")

    section('Map of the airports')
    fig = px.scatter(cl, x='pc1', y='pc2', color='group', size='selected', hover_name='name',
                     color_discrete_map=GROUP_COLORS,
                     hover_data={'avg_movements': ':,.0f', 'itinerant_share': ':.0%', 'summer_ratio': ':.2f',
                                 'pc1': False, 'pc2': False, 'selected': False},
                     labels={'pc1': 'Component 1', 'pc2': 'Component 2', 'group': ''},
                     title='PCA projection (the bigger point is the selected airport)')
    fig.update_traces(marker=dict(line=dict(width=1, color='white'), opacity=0.9))
    fig.update_layout(hovermode='closest', height=520)
    st.plotly_chart(fig, width='stretch')

    section('The 4 airport types')
    summary = cl.groupby('group').agg(Airports=('airport', 'size'), **{'Median movements / month': ('avg_movements', 'median')},
                                      **{'Itinerant share': ('itinerant_share', 'mean')}, **{'Summer ratio': ('summer_ratio', 'mean')})
    st.dataframe(summary.style.format({'Median movements / month': '{:,.0f}', 'Itinerant share': '{:.0%}', 'Summer ratio': '{:.2f}'}),
                 width='stretch')

st.markdown('<div class="footer">Built by Jospin Ngouadjio with Python, scikit-learn, Plotly and Streamlit · '
            'Data: Statistics Canada (Open Licence)</div>', unsafe_allow_html=True)
