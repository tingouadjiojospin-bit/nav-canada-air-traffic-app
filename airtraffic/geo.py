"""Find the coordinates of each airport in the OurAirports file (fuzzy name matching)."""
import re
import unicodedata
from difflib import SequenceMatcher

import pandas as pd

REGIONS = {
    "Alberta": "CA-AB", "British Columbia": "CA-BC", "Manitoba": "CA-MB", "New Brunswick": "CA-NB",
    "Newfoundland and Labrador": "CA-NL", "Nova Scotia": "CA-NS", "Northwest Territories": "CA-NT",
    "Nunavut": "CA-NU", "Ontario": "CA-ON", "Prince Edward Island": "CA-PE", "Quebec": "CA-QC",
    "Saskatchewan": "CA-SK", "Yukon": "CA-YT",
}
STOP = {"international", "airport", "aeroport", "aerodrome", "the", "de", "du"}
TYPE_BONUS = {"large_airport": 0.10, "medium_airport": 0.06, "small_airport": 0.02, "seaplane_base": 0.0,
              "heliport": -0.3, "closed": -1.0, "balloonport": -1.0}
# a few names are too different from OurAirports, so I checked them by hand
MANUAL_CODES = {"Kamloops": "CYKA", "St. Catharines": "CYSN", "Vancouver Harbour": "CYHC", "Victoria Harbour": "CYWH",
                "Stephenville": "CYJT", "Fort St. John": "CYXJ"}


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    words = re.sub(r"[^a-z0-9]+", " ", text).split()
    return " ".join(w for w in words if w not in STOP)


def _score(target, name, muni, kind, ident):
    best = 0.0
    for cand in (name, (muni + " " + name).strip()):
        a, b = set(target.split()), set(cand.split())
        jaccard = len(a & b) / len(a | b) if a | b else 0.0
        best = max(best, 0.5 * SequenceMatcher(None, target, cand).ratio() + 0.5 * jaccard)
    bonus = TYPE_BONUS.get(kind, 0.0) + (0.08 if str(ident)[:2] in ("CY", "CZ") else 0.0)
    return best + bonus


def match_airports(airports, ourairports):
    """Return icao code, latitude and longitude for each 'Name, Province' airport."""
    ca = ourairports[ourairports["iso_country"] == "CA"].copy()
    ca["n_name"] = ca["name"].map(normalize)
    ca["n_muni"] = ca["municipality"].fillna("").map(normalize)
    rows = []
    for airport in airports:
        short, province = airport.rsplit(", ", 1)
        code = next((c for k, c in MANUAL_CODES.items() if short.startswith(k)), None)
        if code is not None and (ca["ident"] == code).any():
            best, score = ca[ca["ident"] == code].iloc[0], 1.0
        else:
            cand = ca[ca["iso_region"] == REGIONS.get(province, "")]
            cand = ca if cand.empty else cand
            target = normalize(short)
            scores = pd.Series([_score(target, r.n_name, r.n_muni, r.type, r.ident) for r in cand.itertuples()],
                               index=cand.index)
            best, score = cand.loc[scores.idxmax()], scores.max()
        rows.append({"airport": airport, "icao": best["ident"], "oa_name": best["name"],
                     "lat": float(best["latitude_deg"]), "lon": float(best["longitude_deg"]),
                     "match_score": round(float(score), 3)})
    return pd.DataFrame(rows)
