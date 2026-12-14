"""Airport types (clustering)."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
info = data["info"].dropna(subset=["group"]).copy()
info["type"] = info["group"].map(ui.group_name)
info["prov_name"] = info["province"].map(ui.prov)
info["avg_monthly"] = np.expm1(info["log_size"])
info["itinerant_pct"] = 100 * info["itinerant_share"]
info["summer_x"] = np.exp(info["summer_ratio"])

ui.hero("🧭 " + t("page_types"), t("types_intro"))
cols = st.columns(4)
for col, g in zip(cols, ui.GROUP_ORDER):
    with col.container(border=True):
        n = int((info["group"] == g).sum())
        st.markdown(f"<span style='color:{ui.GROUP_COLORS[g]};font-size:1.4rem'>●</span> **{ui.group_name(g)}** · {n}",
                    unsafe_allow_html=True)
        st.caption(t("types_desc_" + g))

colors = {ui.group_name(g): c for g, c in ui.GROUP_COLORS.items()}
left, right = st.columns([3, 2])
with left:
    ui.section(t("types_scatter"))
    fig = px.scatter(info, x="pc1", y="pc2", color="type", hover_name="name", color_discrete_map=colors,
                     size=np.sqrt(info["avg_monthly"]), size_max=22,
                     category_orders={"type": [ui.group_name(g) for g in ui.GROUP_ORDER]}, labels={"pc1": "PC1", "pc2": "PC2", "type": ""})
    fig.update_traces(hovertemplate="<b>%{hovertext}</b><extra></extra>")
    ui.chart(fig, 440)
    st.caption(t("types_scatter_note"))
with right:
    ui.section(t("types_profile"))
    prof = info.groupby("group").agg(n=("airport", "size"), avg_monthly=("avg_monthly", "median"),
                                     itinerant_pct=("itinerant_pct", "mean"), summer_x=("summer_x", "median"),
                                     seasonality_cv=("seasonality_cv", "mean")).reindex(ui.GROUP_ORDER).dropna(how="all").reset_index()
    prof["type"] = prof["group"].map(ui.group_name)
    ui.table(prof, {"type": (t("type"), "text"), "n": (t("airports"), "int"), "avg_monthly": (t("avg_monthly"), "int"),
                    "itinerant_pct": (t("itinerant_share"), "pct"), "summer_x": (t("summer_winter"), "num"),
                    "seasonality_cv": (t("seasonality"), "num")})

ui.section(t("types_list"))
ui.table(info.sort_values(["group", "avg_monthly"], ascending=[True, False]),
         {"name": (t("name"), "text"), "prov_name": (t("province"), "text"), "type": (t("type"), "text"),
          "avg_monthly": (t("avg_monthly"), "int"), "itinerant_pct": (t("itinerant_share"), "pct"),
          "summer_x": (t("summer_winter"), "num")}, height=420)
ui.download(info.drop(columns=["type", "prov_name"]), "airport_types.csv", "dl_types")
