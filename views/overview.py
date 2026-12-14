"""Canada overview."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

data = ui.load()
m, meta, fc = data["monthly"], data["meta"], data["forecasts"]
last = m["date"].max()
year_ago = last - pd.DateOffset(months=12)

ui.hero("🇨🇦 " + t("page_overview"), t("ov_intro", n=meta["airports"], last=ui.fmt_month(last, long=True)))

canada = m.groupby("date")[["total", "itinerant", "local"]].sum().reset_index()
s = ui.airport_summary(m)
l12, p12 = s["last12"].sum(), s["prev12"].sum()
y19 = canada.loc[canada["date"].dt.year == 2019, "total"].sum()
now = canada["total"].iloc[-1]
before = canada.loc[canada["date"] == year_ago, "total"].sum()
best = meta["best_model"]
nxt = fc.loc[fc["model"] == best, "forecast"].sum()

c = st.columns(4)
c[0].metric(t("kpi_last12"), ui.fmt_int(l12), f"{ui.fmt_pct(100 * (l12 / p12 - 1))} {t('yoy')}")
c[1].metric(t("kpi_vs2019"), ui.fmt_pct(100 * (l12 / y19 - 1)), help=t("kpi_vs2019_help"))
c[2].metric(t("kpi_last_month", month=ui.fmt_month(last)), ui.fmt_int(now),
            f"{ui.fmt_pct(100 * (now / before - 1))} {t('vs_last_year')}")
c[3].metric(t("kpi_next12"), ui.fmt_int(nxt), f"{ui.fmt_pct(100 * (nxt / l12 - 1))} {t('vs_last12')}",
            help=t("kpi_next12_help", model=ui.model_name(best)))
ui.chips(["🏆 " + t("chip_best", model=ui.model_name(best)),
          "🚨 " + t("chip_anomalies", n=meta["anomalies_last12"]),
          "🔄 " + t("chip_updated", date=meta["generated_at"][:10])])

ui.section(t("ov_trend"))
long = canada.melt("date", ["itinerant", "local"], var_name="kind", value_name="value")
long["kind"] = long["kind"].map(t)
fig = px.area(long, x="date", y="value", color="kind", color_discrete_sequence=[ui.BLUE, ui.SKY],
              labels={"date": "", "value": t("movements"), "kind": ""})
ui.chart(ui.covid_band(fig), 360)
st.caption(t("ov_kinds_note"))

left, right = st.columns(2)
with left:
    ui.section(t("ov_top"))
    top = s.nlargest(15, "last12").iloc[::-1]
    top = top.assign(name=top["airport"].map(ui.short), label=top["last12"].map(ui.fmt_int))
    fig = px.bar(top, x="last12", y="name", orientation="h", text="label", color_discrete_sequence=[ui.BLUE],
                 labels={"last12": t("last12"), "name": ""})
    fig.update_traces(textposition="outside", cliponaxis=False)
    ui.chart(fig, 470)
with right:
    ui.section(t("ov_recovery"))
    p = s.merge(data["info"][["airport", "province"]], on="airport").dropna(subset=["y2019"])
    p = p.groupby("province")[["last12", "y2019"]].sum()
    p["pct"] = 100 * (p["last12"] / p["y2019"] - 1)
    p = p.sort_values("pct").reset_index()
    p = p.assign(name=p["province"].map(ui.prov), label=p["pct"].map(ui.fmt_pct), up=np.where(p["pct"] >= 0, "up", "down"))
    fig = px.bar(p, x="pct", y="name", orientation="h", text="label", color="up",
                 color_discrete_map={"up": ui.GREEN, "down": ui.RED}, labels={"pct": t("vs2019") + " (%)", "name": ""})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False)
    ui.chart(fig, 470)

ui.download(canada, "canada_monthly.csv", "dl_overview")
