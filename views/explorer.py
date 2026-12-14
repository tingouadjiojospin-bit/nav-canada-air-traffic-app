"""One airport in detail."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
m, info = data["monthly"], data["info"].set_index("airport")
a = ui.selected_airport()
row = info.loc[a]
g = m[m["airport"] == a].sort_values("date")
s = ui.airport_summary(m).set_index("airport")
rank = int(s["last12"].rank(ascending=False, method="min").loc[a])

ui.hero("🛫 " + ui.short(a), f"{ui.prov(row['province'])} · {row['icao']} · {ui.group_name(row['group'])}")
st.caption("👈 " + t("ap_choose_hint"))

c = st.columns(4)
c[0].metric(t("last12"), ui.fmt_int(s.loc[a, "last12"]), f"{ui.fmt_pct(s.loc[a, 'yoy_pct'])} {t('yoy')}")
c[1].metric(t("vs2019"), ui.fmt_pct(s.loc[a, "vs2019_pct"]))
c[2].metric(t("itinerant_share"), ui.fmt_pct(s.loc[a, "itinerant_share"], sign=False))
c[3].metric(t("ap_rank"), f"{rank} / {len(s)}")

ui.section(t("ap_monthly"))
fig = go.Figure()
fig.add_scatter(x=g["date"], y=g["total"], name=t("total"), line=dict(color=ui.NAVY, width=2.5))
fig.add_scatter(x=g["date"], y=g["itinerant"], name=t("itinerant"), line=dict(color=ui.BLUE, width=1.5))
fig.add_scatter(x=g["date"], y=g["local"], name=t("local"), line=dict(color=ui.ORANGE, width=1.5))
fig.update_yaxes(title=t("movements"), rangemode="tozero")
ui.chart(ui.covid_band(fig), 380)

left, right = st.columns(2)
with left:
    ui.section(t("ap_season"))
    years = sorted(g["date"].dt.year.unique())
    show = sorted(set([y for y in [2019] if y in years] + years[-3:]))
    sea = g[g["date"].dt.year.isin(show)]
    sea = sea.assign(year=sea["date"].dt.year.astype(str), month=sea["date"].dt.month)
    fig = px.line(sea, x="month", y="total", color="year", markers=True,
                  labels={"month": "", "total": t("movements"), "year": ""})
    fig.update_xaxes(tickvals=list(range(1, 13)), ticktext=ui.month_names())
    ui.chart(fig, 340)
with right:
    ui.section(t("ap_yearly"))
    yr = g.groupby(g["date"].dt.year)["total"].agg(["sum", "size"]).reset_index()
    yr.columns = ["year", "total", "months"]
    yr["label"] = yr["year"].astype(str) + np.where(yr["months"] < 12, "*", "")
    yr["text"] = yr["total"].map(ui.fmt_int)
    fig = px.bar(yr, x="label", y="total", text="text", color_discrete_sequence=[ui.BLUE],
                 labels={"label": "", "total": t("movements")})
    ui.chart(fig, 340)
    st.caption(t("ap_partial_year"))

ui.download(g, f"{row['icao']}_monthly.csv", "dl_airport")
