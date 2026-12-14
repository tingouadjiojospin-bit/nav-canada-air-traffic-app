"""Interactive map of the airports."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
d = data["info"].merge(ui.airport_summary(data["monthly"]), on="airport", how="left").dropna(subset=["lat", "lon"])

ui.hero("🗺️ " + t("page_map"), t("map_intro"))
color_by = st.radio(t("map_color"), ["group", "yoy_pct", "vs2019_pct"], format_func=lambda k: t("map_" + k),
                    horizontal=True, key="map_color")

d = d.assign(type=d["group"].map(ui.group_name), size=np.sqrt(d["last12"].fillna(0).clip(lower=1)),
             prov_name=d["province"].map(ui.prov))
d["tip"] = ("<b>" + d["name"] + "</b> (" + d["icao"] + ")<br>" + d["prov_name"] + " · " + d["type"]
            + "<br>" + t("last12") + ": " + d["last12"].map(ui.fmt_int)
            + "<br>" + t("yoy") + ": " + d["yoy_pct"].map(ui.fmt_pct)
            + "<br>" + t("vs2019") + ": " + d["vs2019_pct"].map(ui.fmt_pct))
common = dict(lat="lat", lon="lon", size="size", size_max=28, zoom=2.5, center=dict(lat=57, lon=-96),
              map_style="carto-positron", custom_data=["tip"])
if color_by == "group":
    fig = px.scatter_map(d, color="type", category_orders={"type": [ui.group_name(g) for g in ui.GROUP_ORDER]},
                         color_discrete_map={ui.group_name(g): c for g, c in ui.GROUP_COLORS.items()}, **common)
else:
    fig = px.scatter_map(d.assign(change=d[color_by].clip(-50, 50)), color="change", color_continuous_scale="RdBu",
                         range_color=(-50, 50), **common)
    fig.update_layout(coloraxis_colorbar=dict(title="%"))
fig.update_traces(hovertemplate="%{customdata[0]}<extra></extra>")
ui.chart(fig, 620)

ui.section(t("map_table"))
tbl = d.sort_values("last12", ascending=False)
ui.table(tbl, {"name": (t("name"), "text"), "icao": (t("icao"), "text"), "prov_name": (t("province"), "text"),
               "type": (t("type"), "text"), "last12": (t("last12"), "int"), "yoy_pct": (t("yoy"), "pct"),
               "vs2019_pct": (t("vs2019"), "pct")}, height=420)
ui.download(tbl.drop(columns=["tip", "size"]), "airports.csv", "dl_map")
