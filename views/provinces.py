"""Provinces and territories."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
m, info = data["monthly"], data["info"]
ui.hero("🍁 " + t("page_provinces"), t("prov_intro"))

s = ui.airport_summary(m).merge(info[["airport", "province"]], on="airport")
p = s.groupby("province").agg(airports=("airport", "size"), last12=("last12", "sum"), prev12=("prev12", "sum")).reset_index()
y19 = s.dropna(subset=["y2019"]).groupby("province")[["last12", "y2019"]].sum()
p["yoy_pct"] = 100 * (p["last12"] / p["prev12"] - 1)
p["vs2019_pct"] = p["province"].map(100 * (y19["last12"] / y19["y2019"] - 1))
p["share"] = 100 * p["last12"] / p["last12"].sum()
p["name"] = p["province"].map(ui.prov)
p = p.sort_values("last12", ascending=False)

left, right = st.columns([3, 2])
with left:
    ui.section(t("prov_share"))
    tm = s[s["last12"] > 0].assign(prov_name=lambda x: x["province"].map(ui.prov), name=lambda x: x["airport"].map(ui.short))
    fig = px.treemap(tm, path=[px.Constant("Canada"), "prov_name", "name"], values="last12",
                     color_discrete_sequence=[ui.BLUE, ui.ORANGE, ui.GREEN, ui.PURPLE, ui.SKY, ui.RED, ui.GREY])
    fig.update_traces(root_color="#f5f8fc", hovertemplate="<b>%{label}</b><br>%{value:,.0f}<extra></extra>")
    ui.chart(fig, 460)
with right:
    ui.section(t("prov_table"))
    ui.table(p, {"name": (t("province"), "text"), "airports": (t("airports"), "int"), "last12": (t("last12"), "int"),
                 "share": (t("share"), "pct"), "yoy_pct": (t("yoy"), "pct"), "vs2019_pct": (t("vs2019"), "pct")}, height=460)

ui.section(t("prov_trend"))
choice = st.multiselect(t("prov_choose"), p["province"].tolist(), default=p["province"].head(5).tolist(),
                        format_func=ui.prov, key="prov_sel")
trend = m[m["province"].isin(choice)].groupby(["province", "date"])["total"].sum().reset_index()
trend["name"] = trend["province"].map(ui.prov)
fig = px.line(trend, x="date", y="total", color="name", labels={"date": "", "total": t("movements"), "name": ""})
ui.chart(ui.covid_band(fig), 400)

ui.download(p, "provinces.csv", "dl_prov")
