"""Forecast of one airport with intervals and explanations."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
m, fc, meta, bt = data["monthly"], data["forecasts"], data["meta"], data["backtest"]
a = ui.selected_airport()
last = m["date"].max()

ui.hero("🔮 " + t("page_forecast") + " · " + ui.short(a), t("fc_intro", h=meta["horizon"], level=int(meta["interval"] * 100)))
order = data["scores"]["model"].tolist()
c1, c2 = st.columns([2, 3])
model = c1.selectbox(t("fc_model"), order, index=order.index(meta["best_model"]), format_func=ui.model_name, key="fc_model")
months = c2.slider(t("fc_history"), 12, 84, 36, step=6, key="fc_hist")

f = fc[(fc["model"] == model) & (fc["airport"] == a)].sort_values("date")
if f.empty:
    st.warning(t("fc_none"))
    st.stop()
g = m[m["airport"] == a]
h = g[g["date"] > last - pd.DateOffset(months=months)]
l12 = g.loc[g["date"] > last - pd.DateOffset(months=12), "total"].sum()
abt = bt[(bt["airport"] == a) & (bt["model"] == model)]
err = 100 * (abt["actual"] - abt["forecast"]).abs().sum() / abt["actual"].sum() if abt["actual"].sum() > 0 else np.nan
nx = f.iloc[0]

c = st.columns(4)
c[0].metric(t("fc_next", month=ui.fmt_month(nx["date"])), ui.fmt_int(nx["forecast"]),
            help=t("fc_interval_help", lo=ui.fmt_int(nx["lower"]), hi=ui.fmt_int(nx["upper"])))
c[1].metric(t("fc_next12"), ui.fmt_int(f["forecast"].sum()), f"{ui.fmt_pct(100 * (f['forecast'].sum() / l12 - 1))} {t('vs_last12')}")
c[2].metric(t("fc_range"), f"{ui.fmt_short(nx['lower'])} – {ui.fmt_short(nx['upper'])}",
            help=t("fc_interval_help", lo=ui.fmt_int(nx["lower"]), hi=ui.fmt_int(nx["upper"])))
c[3].metric(t("fc_error"), ui.fmt_pct(err, sign=False), help=t("fc_error_help"))

ui.section(t("fc_chart"))
fig = go.Figure()
fig.add_scatter(x=f["date"], y=f["upper"], mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip")
fig.add_scatter(x=f["date"], y=f["lower"], mode="lines", line=dict(width=0), fill="tonexty",
                fillcolor="rgba(244,162,97,0.25)", name=t("interval80"), hoverinfo="skip")
fig.add_scatter(x=h["date"], y=h["total"], mode="lines", name=t("actual"), line=dict(color=ui.NAVY, width=2.5))
link = pd.concat([h.tail(1)[["date", "total"]].rename(columns={"total": "forecast"}), f[["date", "forecast"]]])
fig.add_scatter(x=link["date"], y=link["forecast"], mode="lines", name=f"{t('forecast')} ({ui.model_name(model)})",
                line=dict(color=ui.ORANGE, width=2.5, dash="dash"))
fig.update_yaxes(title=t("movements"), rangemode="tozero")
ui.chart(fig, 420)

left, right = st.columns(2)
with left:
    ui.section(t("fc_explain", month=ui.fmt_month(nx["date"])))
    e = data["shap"][data["shap"]["airport"] == a].copy()
    if e.empty:
        st.info(t("fc_no_explain"))
    else:
        e["effect"] = 100 * (np.exp(e["shap"]) - 1)
        e = e.reindex(e["effect"].abs().sort_values().index)
        e = e.assign(label=e["feature"].map(ui.feature_name), text=e["effect"].map(ui.fmt_pct),
                     up=np.where(e["effect"] >= 0, "up", "down"))
        fig = px.bar(e, x="effect", y="label", orientation="h", text="text", color="up",
                     color_discrete_map={"up": ui.GREEN, "down": ui.RED}, labels={"effect": t("fc_effect_axis"), "label": ""})
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        ui.chart(fig, 380)
        st.caption(t("fc_explain_note"))
with right:
    ui.section(t("fc_importance"))
    imp = data["importance"].iloc[::-1]
    imp = imp.assign(label=imp["feature"].map(ui.feature_name))
    fig = px.bar(imp, x="importance", y="label", orientation="h", color_discrete_sequence=[ui.SKY],
                 labels={"importance": "", "label": ""})
    ui.chart(fig, 380)
    st.caption(t("fc_importance_note"))

ui.section(t("fc_canada"))
allm = fc.groupby(["model", "date"])["forecast"].sum().reset_index()
allm["name"] = allm["model"].map(ui.model_name)
ca = m[m["date"] > last - pd.DateOffset(months=36)].groupby("date")["total"].sum().reset_index()
fig = px.line(allm, x="date", y="forecast", color="name",
              color_discrete_map={ui.model_name(k): v for k, v in ui.MODEL_COLORS.items()},
              labels={"date": "", "forecast": t("movements"), "name": ""})
fig.add_scatter(x=ca["date"], y=ca["total"], mode="lines", name=t("actual"), line=dict(color=ui.NAVY, width=2.5))
ui.chart(fig, 400)

ui.section(t("fc_table"))
tbl = f.assign(month=f["date"].map(ui.fmt_month))
ui.table(tbl, {"month": (t("month"), "text"), "forecast": (t("forecast"), "int"),
               "lower": (t("lower"), "int"), "upper": (t("upper"), "int")})
ui.download(f, f"forecast_{model}.csv", "dl_fc")
