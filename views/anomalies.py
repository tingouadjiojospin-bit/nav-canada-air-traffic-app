"""Unusual months."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
an, m = data["anomalies"].copy(), data["monthly"]
a = ui.selected_airport()
last = m["date"].max()

ui.hero("🚨 " + t("page_anomalies"), t("an_intro"))
hide = st.toggle(t("an_hide_covid"), value=True, key="an_hide")
if hide:
    an = an[~an["covid_period"]]
an["name"] = an["airport"].map(ui.short)
an["direction_label"] = an["direction"].map(lambda d: t("an_" + d))

recent = an[an["date"] > last - pd.DateOffset(months=12)]
c = st.columns(3)
c[0].metric(t("an_total"), ui.fmt_int(len(an)))
c[1].metric(t("an_last12"), ui.fmt_int(len(recent)))
c[2].metric(t("an_share_high"), ui.fmt_pct(100 * (an["direction"] == "high").mean() if len(an) else np.nan, sign=False))

ui.section(t("an_count"))
cnt = an.groupby(["date", "direction_label"]).size().reset_index(name="n")
fig = px.bar(cnt, x="date", y="n", color="direction_label",
             color_discrete_map={t("an_low"): ui.RED, t("an_high"): ui.GREEN},
             labels={"date": "", "n": t("an_airports"), "direction_label": ""})
if not hide:
    ui.covid_band(fig)
ui.chart(fig, 320)

left, right = st.columns([3, 2])
with left:
    ui.section(t("an_table"))
    tbl = an.assign(month=an["date"].map(ui.fmt_month))
    ui.table(tbl, {"month": (t("month"), "text"), "name": (t("name"), "text"), "actual": (t("actual"), "int"),
                   "expected": (t("an_expected"), "int"), "gap_pct": (t("an_gap"), "pct"),
                   "direction_label": (t("an_direction"), "text")}, height=420)
with right:
    ui.section(t("an_selected", name=ui.short(a)))
    g = m[m["airport"] == a]
    mine = an[an["airport"] == a]
    fig = go.Figure()
    fig.add_scatter(x=g["date"], y=g["total"], mode="lines", name=t("total"), line=dict(color=ui.NAVY, width=2))
    fig.add_scatter(x=mine["date"], y=mine["expected"], mode="markers", name=t("an_expected"),
                    marker=dict(color=ui.GREY, size=7, symbol="x"))
    fig.add_scatter(x=mine["date"], y=mine["actual"], mode="markers", name=t("an_marker"),
                    marker=dict(color="rgba(0,0,0,0)", size=13, line=dict(color=ui.RED, width=2.5)))
    fig.update_yaxes(title=t("movements"), rangemode="tozero")
    ui.chart(fig, 420)

ui.download(an.drop(columns=["name", "direction_label"]), "anomalies.csv", "dl_an")
