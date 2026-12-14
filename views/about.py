"""About the data and the method."""
import streamlit as st

from airtraffic import ui
from airtraffic.ui import t

meta = ui.load()["meta"]
ui.hero("ℹ️ " + t("page_about"), "Jospin Ngouadjio")
st.markdown(t("about_md", airports=meta["airports"], first=ui.fmt_month(meta["first_month"] + "-01"),
              last=ui.fmt_month(meta["last_month"] + "-01"), origins=", ".join(meta["backtest_origins"]),
              updated=meta["generated_at"]))
st.markdown(f"[💻 {t('source_code')}]({ui.REPO}) · [Statistics Canada 23-10-0296-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=2310029601) · [OurAirports](https://ourairports.com/data/)")
