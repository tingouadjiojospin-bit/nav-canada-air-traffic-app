"""English and French texts of the app."""

TEXT = {
    # navigation
    "nav_explore": {"en": "Explore", "fr": "Explorer"},
    "nav_predict": {"en": "Predict", "fr": "Prévoir"},
    "nav_more": {"en": "More", "fr": "Plus"},
    "page_overview": {"en": "Canada overview", "fr": "Vue d'ensemble"},
    "page_map": {"en": "Map", "fr": "Carte"},
    "page_airport": {"en": "Airport", "fr": "Aéroport"},
    "page_compare": {"en": "Compare airports", "fr": "Comparer"},
    "page_provinces": {"en": "Provinces", "fr": "Provinces"},
    "page_forecast": {"en": "Forecast", "fr": "Prévisions"},
    "page_models": {"en": "Model comparison", "fr": "Comparaison des modèles"},
    "page_anomalies": {"en": "Anomalies", "fr": "Anomalies"},
    "page_types": {"en": "Airport types", "fr": "Types d'aéroports"},
    "page_about": {"en": "About", "fr": "À propos"},
    # sidebar and common words
    "airport": {"en": "Airport", "fr": "Aéroport"},
    "airports": {"en": "Airports", "fr": "Aéroports"},
    "data_note": {"en": "Data: Statistics Canada, table 23-10-0296-01 (Open Government Licence). {n} airports, {first} to {last}. Updated {updated}.",
                  "fr": "Données : Statistique Canada, tableau 23-10-0296-01 (licence du gouvernement ouvert). {n} aéroports, de {first} à {last}. Mise à jour : {updated}."},
    "source_code": {"en": "Source code on GitHub", "fr": "Code source sur GitHub"},
    "footer": {"en": "Made by Jospin Ngouadjio · data from Statistics Canada and OurAirports · not an official NAV CANADA product",
               "fr": "Réalisé par Jospin Ngouadjio · données de Statistique Canada et OurAirports · produit non officiel de NAV CANADA"},
    "movements": {"en": "Movements", "fr": "Mouvements"},
    "total": {"en": "Total", "fr": "Total"},
    "itinerant": {"en": "Itinerant", "fr": "Itinérants"},
    "local": {"en": "Local", "fr": "Locaux"},
    "covid": {"en": "COVID-19", "fr": "COVID-19"},
    "download_csv": {"en": "Download the data (CSV)", "fr": "Télécharger les données (CSV)"},
    "last12": {"en": "Last 12 months", "fr": "12 derniers mois"},
    "yoy": {"en": "vs previous 12 months", "fr": "vs 12 mois précédents"},
    "vs2019": {"en": "vs 2019", "fr": "vs 2019"},
    "vs_last_year": {"en": "vs last year", "fr": "vs l'an dernier"},
    "vs_last12": {"en": "vs last 12 months", "fr": "vs 12 derniers mois"},
    "itinerant_share": {"en": "Itinerant share", "fr": "Part itinérante"},
    "forecast": {"en": "Forecast", "fr": "Prévision"},
    "actual": {"en": "Actual", "fr": "Réel"},
    "interval80": {"en": "80% interval", "fr": "Intervalle à 80 %"},
    "lower": {"en": "Low (10%)", "fr": "Bas (10 %)"},
    "upper": {"en": "High (90%)", "fr": "Haut (90 %)"},
    "name": {"en": "Airport", "fr": "Aéroport"},
    "province": {"en": "Province", "fr": "Province"},
    "type": {"en": "Type", "fr": "Type"},
    "icao": {"en": "Code", "fr": "Code"},
    "month": {"en": "Month", "fr": "Mois"},
    "model": {"en": "Model", "fr": "Modèle"},
    # overview
    "ov_intro": {"en": "Aircraft movements at {n} Canadian airports with a NAV CANADA tower or flight service station. Latest data: {last}.",
                 "fr": "Mouvements d'aéronefs dans {n} aéroports canadiens avec une tour ou une station d'information de vol de NAV CANADA. Dernières données : {last}."},
    "kpi_last12": {"en": "Movements, last 12 months", "fr": "Mouvements, 12 derniers mois"},
    "kpi_vs2019": {"en": "Compared to 2019", "fr": "Par rapport à 2019"},
    "kpi_vs2019_help": {"en": "Last 12 months compared to the year 2019, before COVID-19.", "fr": "12 derniers mois comparés à l'année 2019, avant la COVID-19."},
    "kpi_last_month": {"en": "Movements in {month}", "fr": "Mouvements en {month}"},
    "kpi_next12": {"en": "Forecast, next 12 months", "fr": "Prévision, 12 prochains mois"},
    "kpi_next12_help": {"en": "Sum of the forecasts of all airports with the best model ({model}).", "fr": "Somme des prévisions de tous les aéroports avec le meilleur modèle ({model})."},
    "chip_best": {"en": "Best model: {model}", "fr": "Meilleur modèle : {model}"},
    "chip_anomalies": {"en": "{n} unusual airport-months in the last 12 months", "fr": "{n} mois inhabituels dans les 12 derniers mois"},
    "chip_updated": {"en": "Updated automatically every month ({date})", "fr": "Mise à jour automatique chaque mois ({date})"},
    "ov_trend": {"en": "Monthly movements in Canada", "fr": "Mouvements mensuels au Canada"},
    "ov_kinds_note": {"en": "Itinerant: flights between airports. Local: flights that stay near the airport (training, circuits).",
                      "fr": "Itinérants : vols entre aéroports. Locaux : vols qui restent près de l'aéroport (formation, tours de piste)."},
    "ov_top": {"en": "Busiest airports, last 12 months", "fr": "Aéroports les plus achalandés, 12 derniers mois"},
    "ov_recovery": {"en": "Last 12 months compared to 2019, by province", "fr": "12 derniers mois comparés à 2019, par province"},
    # map
    "map_intro": {"en": "Each circle is an airport. The size shows the traffic of the last 12 months.", "fr": "Chaque cercle est un aéroport. La taille montre le trafic des 12 derniers mois."},
    "map_color": {"en": "Color by", "fr": "Couleur selon"},
    "map_group": {"en": "Airport type", "fr": "Type d'aéroport"},
    "map_yoy_pct": {"en": "Change vs previous 12 months", "fr": "Variation vs 12 mois précédents"},
    "map_vs2019_pct": {"en": "Change vs 2019", "fr": "Variation vs 2019"},
    "map_table": {"en": "All airports", "fr": "Tous les aéroports"},
    # airport
    "ap_choose_hint": {"en": "Change the airport in the sidebar.", "fr": "Changez d'aéroport dans la barre latérale."},
    "ap_rank": {"en": "Rank in Canada", "fr": "Rang au Canada"},
    "ap_monthly": {"en": "Monthly movements", "fr": "Mouvements mensuels"},
    "ap_season": {"en": "Seasonality: one line per year", "fr": "Saisonnalité : une ligne par année"},
    "ap_yearly": {"en": "Movements per year", "fr": "Mouvements par année"},
    "ap_partial_year": {"en": "* year not complete", "fr": "* année incomplète"},
    # compare
    "cmp_intro": {"en": "Choose 2 to 5 airports and compare their traffic.", "fr": "Choisissez de 2 à 5 aéroports et comparez leur trafic."},
    "cmp_choose": {"en": "Airports", "fr": "Aéroports"},
    "cmp_need2": {"en": "Choose at least 2 airports.", "fr": "Choisissez au moins 2 aéroports."},
    "cmp_scale": {"en": "Scale", "fr": "Échelle"},
    "cmp_abs": {"en": "Movements", "fr": "Mouvements"},
    "cmp_index": {"en": "Index (2019 = 100)", "fr": "Indice (2019 = 100)"},
    "cmp_index_axis": {"en": "Index (average month of 2019 = 100)", "fr": "Indice (mois moyen de 2019 = 100)"},
    "cmp_monthly": {"en": "Monthly movements", "fr": "Mouvements mensuels"},
    "cmp_table": {"en": "Key numbers", "fr": "Chiffres clés"},
    "cmp_season": {"en": "Seasonal profile (last 3 years)", "fr": "Profil saisonnier (3 dernières années)"},
    "cmp_season_axis": {"en": "% of an average month", "fr": "% d'un mois moyen"},
    # provinces
    "prov_intro": {"en": "Traffic by province and territory.", "fr": "Trafic par province et territoire."},
    "prov_share": {"en": "Share of the traffic, last 12 months", "fr": "Part du trafic, 12 derniers mois"},
    "prov_table": {"en": "Provinces and territories", "fr": "Provinces et territoires"},
    "prov_trend": {"en": "Monthly movements", "fr": "Mouvements mensuels"},
    "prov_choose": {"en": "Provinces", "fr": "Provinces"},
    "share": {"en": "Share", "fr": "Part"},
    # forecast
    "fc_intro": {"en": "Forecast of the next {h} months with an {level}% prediction interval.", "fr": "Prévision des {h} prochains mois avec un intervalle de prévision à {level} %."},
    "fc_model": {"en": "Model", "fr": "Modèle"},
    "fc_history": {"en": "Months of history to show", "fr": "Mois d'historique à afficher"},
    "fc_none": {"en": "No forecast for this airport.", "fr": "Pas de prévision pour cet aéroport."},
    "fc_next": {"en": "Forecast for {month}", "fr": "Prévision pour {month}"},
    "fc_interval_help": {"en": "80% interval: {lo} to {hi}", "fr": "Intervalle à 80 % : {lo} à {hi}"},
    "fc_next12": {"en": "Next 12 months", "fr": "12 prochains mois"},
    "fc_range": {"en": "80% interval, next month", "fr": "Intervalle 80 %, mois prochain"},
    "fc_error": {"en": "Backtest error (WAPE)", "fr": "Erreur au backtest (WAPE)"},
    "fc_error_help": {"en": "Average error of this model for this airport in the backtest (12 months ahead).", "fr": "Erreur moyenne de ce modèle pour cet aéroport au backtest (12 mois à l'avance)."},
    "fc_chart": {"en": "History and forecast", "fr": "Historique et prévision"},
    "fc_explain": {"en": "Why this forecast for {month}? (Random Forest, SHAP)", "fr": "Pourquoi cette prévision pour {month} ? (Random Forest, SHAP)"},
    "fc_effect_axis": {"en": "Effect on the forecast (%)", "fr": "Effet sur la prévision (%)"},
    "fc_explain_note": {"en": "Each bar shows how much a feature moves the Random Forest forecast up or down compared to an average airport-month. The model predicts the change compared to the same month last year.",
                        "fr": "Chaque barre montre de combien une variable fait monter ou descendre la prévision du Random Forest par rapport à un aéroport-mois moyen. Le modèle prédit la variation par rapport au même mois l'an dernier."},
    "fc_no_explain": {"en": "No explanation for this airport.", "fr": "Pas d'explication pour cet aéroport."},
    "fc_importance": {"en": "What the model relies on (all airports)", "fr": "Ce sur quoi le modèle s'appuie (tous les aéroports)"},
    "fc_importance_note": {"en": "Permutation importance: how much the error grows when a feature is shuffled.", "fr": "Importance par permutation : de combien l'erreur augmente quand une variable est mélangée."},
    "fc_canada": {"en": "Canada total: forecasts of all the models", "fr": "Total Canada : prévisions de tous les modèles"},
    "fc_table": {"en": "Forecast table", "fr": "Tableau des prévisions"},
    # models
    "mod_intro": {"en": "Rolling-origin backtest: the models are trained before each cut date ({origins}) and forecast the next {h} months of every airport. They never see the months they predict.",
                  "fr": "Backtest à origine glissante : les modèles sont entraînés avant chaque date de coupure ({origins}) et prévoient les {h} mois suivants de chaque aéroport. Ils ne voient jamais les mois qu'ils prédisent."},
    "mod_best": {"en": "Best model", "fr": "Meilleur modèle"},
    "mod_skill": {"en": "Better than seasonal naive by", "fr": "Meilleur que le naïf saisonnier de"},
    "mod_coverage": {"en": "Real values inside the 80% interval", "fr": "Valeurs réelles dans l'intervalle 80 %"},
    "mod_scores": {"en": "Scores of the models", "fr": "Scores des modèles"},
    "mod_metrics_note": {"en": "WAPE: total absolute error divided by total traffic (lower is better). Bias: positive when the model forecasts too much. Skill: share of the error of the seasonal naive model that is removed. Coverage: share of real values inside the 80% interval (target 80%).",
                         "fr": "WAPE : erreur absolue totale divisée par le trafic total (plus bas = mieux). Biais : positif quand le modèle prévoit trop. Gain : part de l'erreur du modèle naïf saisonnier qui est éliminée. Couverture : part des valeurs réelles dans l'intervalle à 80 % (cible 80 %)."},
    "mod_horizon": {"en": "Error by horizon (WAPE, %)", "fr": "Erreur selon l'horizon (WAPE, %)"},
    "mod_months_ahead": {"en": "Months ahead", "fr": "Mois à l'avance"},
    "mod_canada": {"en": "Canada total: actual vs forecasts", "fr": "Total Canada : réel vs prévisions"},
    "mod_origin": {"en": "Cut date", "fr": "Date de coupure"},
    "mod_airports": {"en": "Error by airport", "fr": "Erreur par aéroport"},
    "wape": {"en": "WAPE (%)", "fr": "WAPE (%)"},
    "bias": {"en": "Bias (%)", "fr": "Biais (%)"},
    "skill": {"en": "Skill vs naive (%)", "fr": "Gain vs naïf (%)"},
    "coverage": {"en": "Coverage 80% (%)", "fr": "Couverture 80 % (%)"},
    "mae": {"en": "MAE", "fr": "MAE"},
    "rmse": {"en": "RMSE", "fr": "RMSE"},
    # anomalies
    "an_intro": {"en": "A month is unusual when its traffic is far from what the trend and the usual seasonality of the airport predict (robust STL decomposition, |z| > 5) and differs by at least 30%.",
                 "fr": "Un mois est inhabituel quand son trafic est loin de ce que prévoient la tendance et la saisonnalité habituelle de l'aéroport (décomposition STL robuste, |z| > 5) et s'en écarte d'au moins 30 %."},
    "an_hide_covid": {"en": "Hide the COVID-19 period (Dec 2019 to Jun 2022)", "fr": "Masquer la période COVID-19 (déc. 2019 à juin 2022)"},
    "an_high": {"en": "higher than expected", "fr": "plus haut que prévu"},
    "an_low": {"en": "lower than expected", "fr": "plus bas que prévu"},
    "an_total": {"en": "Unusual airport-months", "fr": "Mois inhabituels"},
    "an_last12": {"en": "In the last 12 months", "fr": "Dans les 12 derniers mois"},
    "an_share_high": {"en": "Higher than expected", "fr": "Plus hauts que prévu"},
    "an_count": {"en": "Number of unusual airport-months", "fr": "Nombre de mois inhabituels"},
    "an_airports": {"en": "Airports", "fr": "Aéroports"},
    "an_table": {"en": "Unusual months, latest first", "fr": "Mois inhabituels, les plus récents d'abord"},
    "an_selected": {"en": "Selected airport: {name}", "fr": "Aéroport choisi : {name}"},
    "an_expected": {"en": "Expected", "fr": "Attendu"},
    "an_gap": {"en": "Gap (%)", "fr": "Écart (%)"},
    "an_direction": {"en": "Direction", "fr": "Sens"},
    "an_marker": {"en": "Unusual months", "fr": "Mois inhabituels"},
    # types
    "types_intro": {"en": "K-Means groups the airports with 4 features of the last 36 months: size, share of itinerant flights, summer peak and seasonality.",
                    "fr": "K-Means regroupe les aéroports avec 4 variables des 36 derniers mois : taille, part des vols itinérants, pointe d'été et saisonnalité."},
    "types_desc_commercial": {"en": "Mostly itinerant flights (airlines, cargo, charters), steady all year.", "fr": "Surtout des vols itinérants (lignes aériennes, fret, nolisés), stables toute l'année."},
    "types_desc_training": {"en": "Many local flights: flight schools doing circuits. Often the busiest airports.", "fr": "Beaucoup de vols locaux : écoles de pilotage qui font des tours de piste. Souvent les plus achalandés."},
    "types_desc_seasonal": {"en": "Small airports with a strong summer peak (tourism, float planes, fire season).", "fr": "Petits aéroports avec une forte pointe en été (tourisme, hydravions, feux de forêt)."},
    "types_desc_northern": {"en": "Remote airports busier in winter, often linked to winter roads and supply flights.", "fr": "Aéroports éloignés plus actifs en hiver, souvent liés aux routes d'hiver et au ravitaillement."},
    "types_scatter": {"en": "Map of the airport profiles (PCA)", "fr": "Carte des profils d'aéroports (ACP)"},
    "types_scatter_note": {"en": "Two airports close to each other have a similar traffic profile.", "fr": "Deux aéroports proches ont un profil de trafic semblable."},
    "types_profile": {"en": "Average profile of each type", "fr": "Profil moyen de chaque type"},
    "types_list": {"en": "Airports and their type", "fr": "Aéroports et leur type"},
    "avg_monthly": {"en": "Average movements per month", "fr": "Mouvements moyens par mois"},
    "summer_winter": {"en": "Summer / winter ratio", "fr": "Ratio été / hiver"},
    "seasonality": {"en": "Seasonality (CV)", "fr": "Saisonnalité (CV)"},
    # about
    "about_md": {"en": """
### What is this app?
A student project to explore and forecast aircraft movements in Canada. It uses the open data of Statistics Canada
(table 23-10-0296-01) for **{airports} airports** with a NAV CANADA tower or flight service station, from **{first}** to **{last}**.

### Method
- **Data:** monthly total, itinerant and local movements. Small gaps (3 months or less) are filled. Coordinates come from OurAirports.
- **Models:** seasonal naive, exponential smoothing (ETS, Holt-Winters with damped trend on log traffic), Random Forest and
  Gradient Boosting (one global model for all airports that predicts the change compared to the same month last year),
  and an ensemble (average of ETS and seasonal naive).
- **Backtest:** rolling origin with cut dates {origins}, forecasts 12 months ahead. The best model is chosen on WAPE.
- **Intervals:** split conformal prediction from the backtest errors, by model, horizon and airport size.
- **Explanations:** permutation importance and SHAP values of the Random Forest.
- **Anomalies:** robust STL decomposition of each airport.
- **Airport types:** K-Means on 4 features, shown with a PCA.

### Automatic update
A GitHub Action runs every month: it downloads the new data, runs the backtest again, makes new forecasts,
runs the tests and publishes the new files. Last update: {updated}.

### Limits
The data are monthly counts only (no airline, no passengers). Forecasts do not know about future events
(strikes, new routes, fires). The intervals cover about 80% of the cases in the past, not always.
""", "fr": """
### C'est quoi cette application ?
Un projet étudiant pour explorer et prévoir les mouvements d'aéronefs au Canada. Il utilise les données ouvertes de Statistique Canada
(tableau 23-10-0296-01) pour **{airports} aéroports** avec une tour ou une station d'information de vol de NAV CANADA, de **{first}** à **{last}**.

### Méthode
- **Données :** mouvements mensuels totaux, itinérants et locaux. Les petits trous (3 mois ou moins) sont comblés. Les coordonnées viennent d'OurAirports.
- **Modèles :** naïf saisonnier, lissage exponentiel (ETS, Holt-Winters avec tendance amortie sur le log du trafic), Random Forest et
  Gradient Boosting (un modèle global pour tous les aéroports qui prédit la variation par rapport au même mois l'an dernier),
  et un ensemble (moyenne d'ETS et du naïf saisonnier).
- **Backtest :** origine glissante avec les dates de coupure {origins}, prévisions sur 12 mois. Le meilleur modèle est choisi sur le WAPE.
- **Intervalles :** prédiction conforme (split conformal) à partir des erreurs du backtest, par modèle, horizon et taille d'aéroport.
- **Explications :** importance par permutation et valeurs SHAP du Random Forest.
- **Anomalies :** décomposition STL robuste de chaque aéroport.
- **Types d'aéroports :** K-Means sur 4 variables, affiché avec une ACP.

### Mise à jour automatique
Une GitHub Action tourne chaque mois : elle télécharge les nouvelles données, refait le backtest, fait de nouvelles prévisions,
lance les tests et publie les nouveaux fichiers. Dernière mise à jour : {updated}.

### Limites
Les données sont seulement des comptes mensuels (pas de compagnie, pas de passagers). Les prévisions ne connaissent pas les événements
futurs (grèves, nouvelles lignes, feux). Les intervalles couvrent environ 80 % des cas dans le passé, pas toujours.
"""},
}

GROUPS = {
    "commercial": {"en": "Commercial", "fr": "Commercial"},
    "training": {"en": "Flight training", "fr": "Formation au pilotage"},
    "seasonal": {"en": "Seasonal", "fr": "Saisonnier"},
    "northern": {"en": "Remote, winter peak", "fr": "Éloigné, pointe en hiver"},
}

MODELS = {
    "ensemble": {"en": "Ensemble (ETS + seasonal naive)", "fr": "Ensemble (ETS + naïf saisonnier)"},
    "ets": {"en": "Exponential smoothing (ETS)", "fr": "Lissage exponentiel (ETS)"},
    "seasonal_naive": {"en": "Seasonal naive", "fr": "Naïf saisonnier"},
    "random_forest": {"en": "Random Forest", "fr": "Random Forest"},
    "gradient_boosting": {"en": "Gradient Boosting", "fr": "Gradient Boosting"},
}

FEATURES = {
    "d1": {"en": "Change vs last year, last month", "fr": "Variation sur un an, dernier mois"},
    "d2": {"en": "Change vs last year, 2 months ago", "fr": "Variation sur un an, il y a 2 mois"},
    "d3": {"en": "Change vs last year, 3 months ago", "fr": "Variation sur un an, il y a 3 mois"},
    "d_avg3": {"en": "Average change, last 3 months", "fr": "Variation moyenne, 3 derniers mois"},
    "d6": {"en": "Average change, last 6 months", "fr": "Variation moyenne, 6 derniers mois"},
    "level": {"en": "Traffic level (last 12 months)", "fr": "Niveau de trafic (12 derniers mois)"},
    "month": {"en": "Month", "fr": "Mois"},
    "month_sin": {"en": "Season (sine)", "fr": "Saison (sinus)"},
    "month_cos": {"en": "Season (cosine)", "fr": "Saison (cosinus)"},
    "province": {"en": "Province", "fr": "Province"},
}

PROVINCES_FR = {
    "British Columbia": "Colombie-Britannique", "Newfoundland and Labrador": "Terre-Neuve-et-Labrador",
    "Nova Scotia": "Nouvelle-Écosse", "New Brunswick": "Nouveau-Brunswick", "Northwest Territories": "Territoires du Nord-Ouest",
    "Prince Edward Island": "Île-du-Prince-Édouard", "Quebec": "Québec",
}

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "fr": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
}
MONTHS_LONG = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
}


def tr(key, lang="en", **kwargs):
    text = TEXT.get(key, {}).get(lang) or TEXT.get(key, {}).get("en") or key
    return text.format(**kwargs) if kwargs else text


def province_name(province, lang="en"):
    return PROVINCES_FR.get(province, province) if lang == "fr" else province
