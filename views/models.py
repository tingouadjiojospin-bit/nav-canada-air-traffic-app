"""Model comparison (backtest)."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
scores, by_h, bt, meta = data["scores"], data["scores_h"], data["backtest"], data["meta"]

ui.hero("🏁 " + t("page_models"), t("mod_intro", origins=", ".join(meta["backtest_origins"]), h=meta["horizon"]))
best = scores.iloc[0]
c = st.columns(4)
c[0].metric(t("mod_best"), ui.model_name(best["model"]).split(" (")[0], help=ui.model_name(best["model"]))
c[1].metric(t("wape"), ui.fmt_pct(best["wape"], sign=False))
c[2].metric(t("mod_skill"), ui.fmt_pct(100 * best["skill_vs_naive"], sign=False))
c[3].metric(t("mod_coverage"), ui.fmt_pct(best["coverage"], sign=False))

ui.section(t("mod_scores"))
tb = scores.assign(name=scores["model"].map(ui.model_name), skill=100 * scores["skill_vs_naive"])
ui.table(tb, {"name": (t("model"), "text"), "wape": (t("wape"), "pct"), "bias_pct": (t("bias"), "pct"),
              "skill": (t("skill"), "pct"), "coverage": (t("coverage"), "pct"), "mae": (t("mae"), "int"),
              "rmse": (t("rmse"), "int")})
st.caption(t("mod_metrics_note"))

colors = {ui.model_name(k): v for k, v in ui.MODEL_COLORS.items()}
left, right = st.columns(2)
with left:
    ui.section(t("mod_horizon"))
    d = by_h.assign(name=by_h["model"].map(ui.model_name))
    fig = px.line(d, x="horizon", y="wape", color="name", markers=True, color_discrete_map=colors,
                  labels={"horizon": t("mod_months_ahead"), "wape": "WAPE (%)", "name": ""})
    fig.update_xaxes(dtick=1)
    ui.chart(fig, 400)
with right:
    ui.section(t("mod_canada"))
    origins = sorted(bt["origin"].unique())
    o = st.selectbox(t("mod_origin"), origins, index=len(origins) - 1, format_func=ui.fmt_month, key="mod_origin")
    sub = bt[bt["origin"] == o]
    sums = sub.groupby(["model", "date"])[["forecast", "actual"]].sum().reset_index()
    act = sums[sums["model"] == sums["model"].iloc[0]]
    sums["name"] = sums["model"].map(ui.model_name)
    fig = px.line(sums, x="date", y="forecast", color="name", markers=True, color_discrete_map=colors,
                  labels={"date": "", "forecast": t("movements"), "name": ""})
    fig.add_scatter(x=act["date"], y=act["actual"], mode="lines+markers", name=t("actual"), line=dict(color=ui.NAVY, width=3))
    ui.chart(fig, 340)

ui.section(t("mod_airports"))
model = st.selectbox(t("model"), scores["model"].tolist(), format_func=ui.model_name, key="mod_model")
per = bt[bt["model"] == model].groupby("airport").apply(
    lambda x: pd.Series({"wape": 100 * (x["actual"] - x["forecast"]).abs().sum() / max(x["actual"].sum(), 1),
                         "actual": x["actual"].sum()}), include_groups=False).reset_index()
per["name"] = per["airport"].map(ui.short)
ui.table(per.sort_values("actual", ascending=False),
         {"name": (t("name"), "text"), "actual": (t("movements"), "int"), "wape": (t("wape"), "pct")}, height=380)
ui.download(bt, "backtest.csv", "dl_bt")
