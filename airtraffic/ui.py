"""Shared helpers for the Streamlit pages: data loading, formatting and style."""
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from .config import COVID_END, COVID_START, DATA
from .i18n import FEATURES, GROUPS, MODELS, MONTHS, MONTHS_LONG, province_name, tr

REPO = "https://github.com/tingouadjiojospin-bit/nav-canada-air-traffic-app"
DEFAULT_AIRPORT = "Ottawa/Macdonald-Cartier International, Ontario"

NAVY, BLUE, SKY, ORANGE = "#0b2545", "#1f7ae0", "#5fa8f5", "#f4a261"
GREEN, RED, GREY, PURPLE = "#2a9d8f", "#e4572e", "#8d99ae", "#7b61ff"
GROUP_ORDER = ["commercial", "training", "seasonal", "northern"]
GROUP_COLORS = {"commercial": BLUE, "training": ORANGE, "seasonal": GREEN, "northern": PURPLE}
MODEL_COLORS = {"ensemble": ORANGE, "ets": BLUE, "seasonal_naive": GREY, "random_forest": GREEN, "gradient_boosting": PURPLE}


# ---------- language and formatting ----------
def lang():
    return st.session_state.get("lang", "en")


def t(key, **kwargs):
    return tr(key, lang(), **kwargs)


def _fr(s):
    return s.replace(",", " ").replace(".", ",")


def _bad(x):
    return x is None or pd.isna(x) or not np.isfinite(float(x))


def fmt_int(x):
    if _bad(x):
        return "–"
    s = f"{x:,.0f}"
    return _fr(s) if lang() == "fr" else s


def fmt_num(x, d=1):
    if _bad(x):
        return "–"
    s = f"{x:,.{d}f}"
    return _fr(s) if lang() == "fr" else s


def fmt_short(x):
    """Compact number: 8.4k, 1.2M."""
    if _bad(x):
        return "–"
    if abs(x) < 1000:
        return fmt_int(x)
    value, unit = (x / 1e6, "M") if abs(x) >= 1e6 else (x / 1e3, "k")
    s = f"{value:.1f}"
    return (s.replace(".", ",") + "\u00a0" + unit) if lang() == "fr" else s + unit


def fmt_pct(x, d=1, sign=True):
    if _bad(x):
        return "–"
    s = f"{x:+,.{d}f}" if sign else f"{x:,.{d}f}"
    return _fr(s) + " %" if lang() == "fr" else s + "%"


def month_names(long=False):
    return (MONTHS_LONG if long else MONTHS)[lang()]


def fmt_month(d, long=False):
    d = pd.Timestamp(d)
    return f"{month_names(long)[d.month - 1]} {d.year}"


def short(airport):
    return str(airport).rsplit(", ", 1)[0]


def group_name(g):
    return GROUPS.get(g, {}).get(lang(), "–")


def model_name(m):
    return MODELS.get(m, {}).get(lang(), m)


def feature_name(f):
    return FEATURES.get(f, {}).get(lang(), f)


def prov(p):
    return province_name(p, lang())


# ---------- data ----------
@st.cache_data(show_spinner=False)
def load():
    def csv(name, dates=("date",)):
        df = pd.read_csv(DATA / name)
        for c in dates:
            if c in df:
                df[c] = pd.to_datetime(df[c])
        return df

    return {
        "monthly": csv("airport_monthly.csv"),
        "info": csv("airport_info.csv"),
        "forecasts": csv("forecasts.csv"),
        "backtest": csv("backtest.csv", ("date", "origin")),
        "scores": csv("model_scores.csv"),
        "scores_h": csv("model_scores_by_horizon.csv"),
        "importance": csv("feature_importance.csv"),
        "shap": csv("shap_next_month.csv"),
        "anomalies": csv("anomalies.csv"),
        "meta": json.loads((DATA / "meta.json").read_text()),
    }


@st.cache_data(show_spinner=False)
def airport_summary(monthly):
    """Last 12 months, previous 12 months and 2019 for each airport."""
    last = monthly["date"].max()

    def window(months_back):
        end = last - pd.DateOffset(months=months_back)
        d = monthly[(monthly["date"] > end - pd.DateOffset(months=12)) & (monthly["date"] <= end)]
        return d.groupby("airport")[["total", "itinerant"]].sum()

    cur, prev = window(0), window(12)
    y19 = monthly[monthly["date"].dt.year == 2019].groupby("airport")["total"].agg(["sum", "size"])
    s = pd.DataFrame({"last12": cur["total"], "prev12": prev["total"],
                      "y2019": y19.loc[y19["size"] == 12, "sum"]})
    s["yoy_pct"] = 100 * (s["last12"] / s["prev12"] - 1)
    s["vs2019_pct"] = 100 * (s["last12"] / s["y2019"] - 1)
    s["itinerant_share"] = 100 * cur["itinerant"] / cur["total"]
    return s.replace([np.inf, -np.inf], np.nan).rename_axis("airport").reset_index()


def selected_airport():
    return st.session_state.get("airport", DEFAULT_AIRPORT)


# ---------- style and widgets ----------
CSS = """
<style>
.block-container {padding-top: 3.6rem; max-width: 1320px;}
.hero {background: linear-gradient(120deg, #0b2545 0%, #13315c 55%, #1f7ae0 100%); color: white;
       padding: 22px 28px; border-radius: 14px; margin-bottom: 16px; box-shadow: 0 6px 18px rgba(11,37,69,0.18);}
.hero h1 {color: white; font-size: 1.85rem; margin: 0 0 4px 0; padding: 0;}
.hero p {color: #dce7f5; margin: 0; font-size: 0.98rem;}
.section {font-weight: 700; font-size: 1.05rem; color: #0b2545; border-left: 4px solid #f4a261;
          padding-left: 10px; margin: 20px 0 8px 0;}
.chip {display: inline-block; background: #e8eff8; color: #0b2545; border-radius: 999px; padding: 5px 13px;
       margin: 4px 8px 6px 0; font-size: 0.88rem;}
div[data-testid="stMetric"] {background: white; border: 1px solid #e3e9f2; border-radius: 12px; padding: 12px 16px;
       box-shadow: 0 1px 3px rgba(11,37,69,0.06);}
.foot {color: #6b7a8f; font-size: 0.8rem; margin-top: 30px; border-top: 1px solid #e3e9f2; padding-top: 10px;}
</style>
"""


def setup_style():
    tpl = go.layout.Template(pio.templates["plotly_white"])
    tpl.layout.font = dict(family="Inter, Segoe UI, Helvetica, Arial, sans-serif", size=13, color="#1d2b3a")
    tpl.layout.colorway = [BLUE, ORANGE, GREEN, PURPLE, RED, SKY, GREY, NAVY]
    tpl.layout.hoverlabel = dict(bgcolor="white", font_size=12)
    pio.templates["air"] = tpl
    pio.templates.default = "air"
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, subtitle=""):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="section">{title}</div>', unsafe_allow_html=True)


def chips(items):
    st.markdown("".join(f'<span class="chip">{i}</span>' for i in items), unsafe_allow_html=True)


def covid_band(fig):
    fig.add_vrect(x0=COVID_START, x1=COVID_END, fillcolor=RED, opacity=0.07, line_width=0,
                  annotation_text=t("covid"), annotation_position="top left", annotation_font_color=RED)
    return fig


def chart(fig, height=380, key=None):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=36, b=10), separators=", " if lang() == "fr" else ".,",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""))
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False}, key=key)


def table(df, spec, height=None):
    """spec = {column: (label, kind)} with kind in int, num, pct, text."""
    cfg = {}
    for col, (label, kind) in spec.items():
        if kind == "int":
            cfg[col] = st.column_config.NumberColumn(label, format="localized")
        elif kind == "num":
            cfg[col] = st.column_config.NumberColumn(label, format="%.2f")
        elif kind == "pct":
            cfg[col] = st.column_config.NumberColumn(label, format="%.1f %%")
        else:
            cfg[col] = st.column_config.TextColumn(label)
    out = df[list(spec)].copy()
    for col, (_, kind) in spec.items():
        if kind == "int":
            out[col] = out[col].round()
    kwargs = {"height": height} if height else {}
    st.dataframe(out, hide_index=True, width="stretch", column_config=cfg, **kwargs)


def download(df, filename, key):
    st.download_button("⬇️ " + t("download_csv"), df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=filename, mime="text/csv", key=key)


def footer():
    st.markdown(f'<div class="foot">{t("footer")} · <a href="{REPO}">GitHub</a></div>', unsafe_allow_html=True)
