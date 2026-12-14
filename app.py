"""Canadian Air Traffic Explorer and Forecast (Streamlit app).

Run with:  streamlit run app.py
"""
import streamlit as st

from airtraffic import ui
from airtraffic.config import ROOT
from airtraffic.ui import t

ASSETS = ROOT / "assets"
st.set_page_config(page_title="Canadian Air Traffic", page_icon=str(ASSETS / "icon.png"), layout="wide")
st.logo(str(ASSETS / "logo.png"), icon_image=str(ASSETS / "icon.png"), size="large")
ui.setup_style()

data = ui.load()
meta = data["meta"]
airports = sorted(data["info"]["airport"])
if st.session_state.get("airport") not in airports:
    st.session_state["airport"] = ui.DEFAULT_AIRPORT if ui.DEFAULT_AIRPORT in airports else airports[0]

with st.sidebar:
    st.radio("Language / Langue", ["en", "fr"], key="lang", horizontal=True,
             format_func=lambda x: {"en": "English", "fr": "Français"}[x])
    st.selectbox(t("airport"), airports, key="airport", format_func=ui.short)
    st.caption(t("data_note", n=meta["airports"], first=ui.fmt_month(meta["first_month"] + "-01"),
                 last=ui.fmt_month(meta["last_month"] + "-01"), updated=meta["generated_at"][:10]))
    st.markdown(f"[💻 {t('source_code')}]({ui.REPO})")


def page(path, key, icon, **kwargs):
    return st.Page(path, title=t(key), icon=icon, **kwargs)


pages = {
    t("nav_explore"): [
        page("views/overview.py", "page_overview", "🏠", default=True),
        page("views/map.py", "page_map", "🗺️", url_path="map"),
        page("views/explorer.py", "page_airport", "🛫", url_path="airport"),
        page("views/compare.py", "page_compare", "⚖️", url_path="compare"),
        page("views/provinces.py", "page_provinces", "🍁", url_path="provinces"),
    ],
    t("nav_predict"): [
        page("views/forecast.py", "page_forecast", "🔮", url_path="forecast"),
        page("views/models.py", "page_models", "🏁", url_path="models"),
        page("views/anomalies.py", "page_anomalies", "🚨", url_path="anomalies"),
    ],
    t("nav_more"): [
        page("views/types.py", "page_types", "🧭", url_path="types"),
        page("views/about.py", "page_about", "ℹ️", url_path="about"),
    ],
}

st.navigation(pages, position="top").run()
ui.footer()
