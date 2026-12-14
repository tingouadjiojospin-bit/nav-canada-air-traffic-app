<img src="assets/logo.svg" alt="Canadian Air Traffic logo" width="320">

# Canadian Air Traffic Explorer and Forecast

[![Open the app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://nav-canada-air-traffic.streamlit.app)
![Tests](https://github.com/tingouadjiojospin-bit/nav-canada-air-traffic-app/actions/workflows/ci.yml/badge.svg)
![Data update](https://github.com/tingouadjiojospin-bit/nav-canada-air-traffic-app/actions/workflows/update-data.yml/badge.svg)

A bilingual (English / French) Streamlit app to explore and forecast aircraft movements at **121 Canadian airports** with a NAV CANADA tower or flight service station. The data comes from Statistics Canada (table 23-10-0296-01, January 2019 to September 2026) and it is updated automatically every month.

**Live app:** https://nav-canada-air-traffic.streamlit.app

![Overview page](assets/screenshot.png)

## What you can do in the app

| Menu | Pages |
|---|---|
| **Explore** | Canada overview (KPIs, busiest airports, recovery vs 2019) · Interactive map · One airport in detail · Compare 2 to 5 airports · Provinces and territories |
| **Predict** | 12-month forecast with an 80% interval and a SHAP explanation · Model comparison (backtest) · Anomaly detection |
| **More** | Airport types (clustering) · About the data and the method |

Also:
- English or French with one click in the sidebar (numbers and months are formatted for each language).
- Every page has a button to download its data as a CSV file.
- The airport you choose in the sidebar stays selected when you change page.

## Forecasting models

I compared 5 models with an honest **rolling-origin backtest**. I cut the data at 3 dates (Sep 2024, Mar 2025, Sep 2025), trained the models only on the data before the cut and forecast the next 12 months of every airport. The models never see the months they predict.

| Model | WAPE (12 months) | Bias | Real values inside the 80% interval |
|---|---|---|---|
| **Ensemble (ETS + seasonal naive)** | **12.2%** | -0.3% | 76.9% |
| Exponential smoothing (ETS) | 12.8% | +1.0% | 77.1% |
| Seasonal naive (same month last year) | 13.3% | -1.2% | 76.2% |
| Random Forest | 13.7% | +1.1% | 75.0% |
| Gradient Boosting | 13.9% | +0.3% | 74.4% |

WAPE = total absolute error divided by the total traffic. For the ensemble, the error goes from 10.8% one month ahead to 12.3% twelve months ahead.

What I learned:
- The tree models are global models (one model for all airports). They predict the change compared to the same month last year and the forecast is built month by month. When they predicted the traffic level directly, the error was much worse (16.7%).
- ETS is a Holt-Winters model with a damped trend on the log traffic. It is trained from 2022 so the COVID-19 crash does not break the trend.
- A simple average of ETS and the seasonal naive model is the best. Averaging models with different errors helps.
- The 80% intervals use split conformal prediction: the backtest errors are grouped by model, horizon and airport size, and their 10% and 90% quantiles are added around the forecast. The coverage is checked by leaving one cut date out.
- An older version of this app reported 11.6%, but it was a one-month-ahead test, which is easier. The new number is for a full 12-month horizon.
- The forecast page explains the next month with SHAP values of the Random Forest and shows the permutation importance of the features.

![Forecast page](assets/forecast.png)

## Anomaly detection

For each airport I decompose the log traffic with a robust STL (trend + seasonality + remainder). A month is flagged when the remainder is very large (robust z-score above 5) and the traffic is at least 30% away from the expected value. The COVID-19 period is hidden by default because almost every month was unusual.

## Airport types

K-Means groups the airports with 4 features of the last 36 months: size, share of itinerant flights, summer peak and seasonality. It finds 4 groups: commercial (43), flight training (42), seasonal (33) and remote airports with a winter peak (3).

## Project structure

```
app.py                  # navigation and sidebar (language, airport)
views/                  # one file per page
airtraffic/
    config.py           # settings (URLs, horizon, interval level...)
    data.py             # download and clean the Statistics Canada table
    geo.py              # match the airports with OurAirports coordinates
    features.py         # features of the tree models
    models.py           # models, backtest, metrics, conformal intervals
    anomalies.py        # STL anomaly detection
    clustering.py       # airport types
    i18n.py             # English and French texts
    ui.py               # data loading, formatting, style
scripts/build_data.py   # full pipeline -> data/*.csv
tests/                  # pytest: data, features, models, anomalies, every page in EN and FR
.github/workflows/      # tests on each push + monthly data update
```

The app only reads the CSV files in data/, so it starts fast and only needs streamlit, pandas, numpy and plotly. The heavy work (download, backtest, SHAP) is done by scripts/build_data.py.

## Automatic monthly update

The GitHub Action update-data.yml runs on the 18th of every month (it can also be started by hand). It downloads the new Statistics Canada data, runs the backtest again, makes new forecasts, runs the tests and commits the new files in data/. Streamlit Cloud then redeploys the app by itself.

## Run it on your computer

```bash
git clone https://github.com/tingouadjiojospin-bit/nav-canada-air-traffic-app.git
cd nav-canada-air-traffic-app
pip install -r requirements.txt
streamlit run app.py

# optional: rebuild the data and run the tests
pip install -r requirements-build.txt
python scripts/build_data.py
pytest
```

## More screenshots

| Map | Model comparison |
|---|---|
| ![Map](assets/map.png) | ![Models](assets/models.png) |
| **Compare airports** | **Anomalies** |
| ![Compare](assets/compare.png) | ![Anomalies](assets/anomalies.png) |

## Data sources

- Statistics Canada. Table 23-10-0296-01, Aircraft movements by class of operation, airports with NAV CANADA towers and flight service stations, monthly. Open Government Licence - Canada.
- OurAirports (public domain) for the airport coordinates.

## Author

Jospin Ngouadjio · [GitHub](https://github.com/tingouadjiojospin-bit) · [LinkedIn](https://www.linkedin.com/in/jospin-ngouadjio-06255618a)
