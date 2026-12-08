# ✈️ Canadian Air Traffic Explorer

An interactive web app to explore, forecast and compare the air traffic of **121 Canadian airports**, built with real **NAV CANADA** data published by Statistics Canada.

**Live app:** https://nav-canada-air-traffic.streamlit.app

![App screenshot](assets/screenshot.png)

![Airport explorer](assets/explorer.png)

## What the app does

| Tab | What you can do |
|---|---|
| 📊 **Overview** | national traffic since 2019 (itinerant vs local flights), COVID-19 drop and recovery, busiest airports |
| 🛫 **Airport explorer** | choose an airport and see its monthly history, its share of itinerant flights and its seasonal profile |
| 📈 **Forecast** | forecast the next 1 to 12 months of any airport with a machine learning model |
| 🧭 **Airport types** | map of the airports grouped by K-Means into 4 types, and the most similar airports |

## Key results

- **Forecasting:** a Random Forest trained on lag features (1, 2, 3 and 12 months), trend, month and province.
  - Backtest on the last 12 months (all airports): **WAPE = 11.6%** and **R² = 0.975**.
  - The model beats the "same month last year" baseline.
- **Clustering:** K-Means (k = 4) finds 4 clear types of airports:
  - **Commercial (year-round):** the big hubs and regional airports, with stable traffic.
  - **Training / local flights:** flight schools, with about half of the movements being local flights.
  - **Small seasonal:** strong summer peak.
  - **Northern remote:** peaks in spring and fall, when winter roads are closed.
- **COVID-19 insight:** commercial airports dropped the most in 2020 and are still below their 2019 level, while remote northern airports are above it.

## Screenshots

| Forecast | Airport types |
|---|---|
| ![Forecast](assets/forecast.png) | ![Airport types](assets/airport_types.png) |

## Tech stack

Python · pandas · scikit-learn (Random Forest, K-Means, PCA) · Plotly · Streamlit

## Project structure

```
├── app.py            # Streamlit app (4 tabs)
├── features.py       # feature engineering + recursive forecast (shared by app and training)
├── train.py          # downloads the data, cleans it, backtests the model, clusters the airports
├── data/
│   ├── airport_monthly.csv   # cleaned monthly data (one row per airport and month)
│   ├── airport_clusters.csv  # airport types (K-Means) and PCA coordinates
│   └── metrics.json          # backtest results
└── requirements.txt
```

## Run it locally

```bash
pip install -r requirements.txt
python train.py        # optional: refresh the data from Statistics Canada
streamlit run app.py
```

## Data

Statistics Canada. *Table 23-10-0296-01, Aircraft movements, by class of operation and airport, airports with NAV CANADA services and other selected airports, monthly.* Statistics Canada Open Licence.

## Related projects

- [Forecasting model notebook (final project)](https://github.com/tingouadjiojospin-bit/colab-git-final-project-nj)
- [Airport clustering notebook](https://github.com/tingouadjiojospin-bit/colab-git-airport-clustering-nj)

---
**Author:** Jospin Ngouadjio · [GitHub](https://github.com/tingouadjiojospin-bit)

## Author

**Jospin Ngouadjio** - [GitHub](https://github.com/tingouadjiojospin-bit) · [LinkedIn](https://www.linkedin.com/in/jospin-ngouadjio-06255618a)
