"""Compare 2 to 5 airports."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
m, info = data["monthly"], data["info"]
airports = sorted(info["airport"])
default = [ui.selected_airport(), "Toronto/Lester B. Pearson International, Ontario",
           "Vancouver International, British Columbia", "Montréal/Pierre Elliott Trudeau International, Quebec"]
default = [a for a in dict.fromkeys(default) if a in airports][:5]

ui.hero("⚖️ " + t("page_compare"), t("cmp_intro"))
sel = st.multiselect(t("cmp_choose"), airports, default=default, format_func=ui.short, max_selections=5, key="cmp_sel")
if len(sel) < 2:
    st.info(t("cmp_need2"))
    st.stop()
scale = st.radio(t("cmp_scale"), ["abs", "index"], format_func=lambda k: t("cmp_" + k), horizontal=True, key="cmp_scale")

d = m[m["airport"].isin(sel)].copy()
d["name"] = d["airport"].map(ui.short)
if scale == "index":
    base = d[d["date"].dt.year == 2019].groupby("airport")["total"].mean()
    d["value"] = 100 * d["total"] / d["airport"].map(base)
else:
    d["value"] = d["total"]

ui.section(t("cmp_monthly"))
fig = px.line(d, x="date", y="value", color="name",
              labels={"date": "", "value": t("cmp_abs") if scale == "abs" else t("cmp_index_axis"), "name": ""})
ui.chart(ui.covid_band(fig), 420)

left, right = st.columns(2)
with left:
    ui.section(t("cmp_table"))
    s = ui.airport_summary(m).merge(info[["airport", "group"]], on="airport")
    s = s[s["airport"].isin(sel)].assign(name=lambda x: x["airport"].map(ui.short), type=lambda x: x["group"].map(ui.group_name))
    ui.table(s.sort_values("last12", ascending=False),
             {"name": (t("name"), "text"), "type": (t("type"), "text"), "last12": (t("last12"), "int"),
              "yoy_pct": (t("yoy"), "pct"), "vs2019_pct": (t("vs2019"), "pct"),
              "itinerant_share": (t("itinerant_share"), "pct")})
with right:
    ui.section(t("cmp_season"))
    recent = d[d["date"] > d["date"].max() - pd.DateOffset(months=36)]
    prof = recent.groupby(["name", recent["date"].dt.month])["total"].mean().rename("avg").reset_index()
    prof["pct"] = 100 * prof["avg"] / prof.groupby("name")["avg"].transform("mean")
    fig = px.line(prof, x="date", y="pct", color="name", markers=True,
                  labels={"date": "", "pct": t("cmp_season_axis"), "name": ""})
    fig.update_xaxes(tickvals=list(range(1, 13)), ticktext=ui.month_names())
    fig.add_hline(y=100, line_dash="dot", line_color=ui.GREY)
    ui.chart(fig, 340)

ui.download(d.drop(columns=["name", "value"]), "comparison.csv", "dl_compare")
