import pandas as pd

from airtraffic.geo import match_airports, normalize


def test_normalize():
    assert normalize("Montréal/Pierre Elliott Trudeau International Airport") == "montreal pierre elliott trudeau"


def test_match_airports_prefers_the_right_airport():
    oa = pd.DataFrame([
        {"ident": "CYOW", "name": "Ottawa Macdonald-Cartier International Airport", "municipality": "Ottawa",
         "iso_country": "CA", "iso_region": "CA-ON", "type": "large_airport", "latitude_deg": 45.3, "longitude_deg": -75.7},
        {"ident": "CNX1", "name": "Ottawa River Airstrip", "municipality": "Ottawa",
         "iso_country": "CA", "iso_region": "CA-ON", "type": "small_airport", "latitude_deg": 45.0, "longitude_deg": -75.0},
    ])
    out = match_airports(["Ottawa/Macdonald-Cartier International, Ontario"], oa)
    assert out["icao"].iloc[0] == "CYOW"
