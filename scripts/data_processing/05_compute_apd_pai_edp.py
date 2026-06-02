#!/usr/bin/env python
"""Compute APD, PAI and EDP tables for the 7-city City-Metropolitan Area paper."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "processed" / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx"
OUT = ROOT / "data" / "processed" / "paper_ready"
OUT.mkdir(parents=True, exist_ok=True)

annual = pd.read_excel(MASTER, sheet_name="01_annual_overview")
rush = pd.read_excel(MASTER, sheet_name="03_rush_hour_clean")
cities = annual["city"].drop_duplicates().tolist()

records = []
indicator_defs = [
    ("congestion", "avg_congestion_percent", "%", "Higher congestion indicates higher burden"),
    ("tt10", "avg_travel_time_10km_seconds", "seconds", "Higher 10-km travel time indicates higher burden"),
    ("speed", "avg_speed_rush_hour_kmh", "km/h", "Lower speed indicates higher burden"),
    ("distance_15min", "avg_distance_15min_km", "km", "Lower distance in 15 min indicates higher burden"),
]
rid = 1
for city in cities:
    ca = annual[(annual.city == city) & (annual.scale == "City")].iloc[0]
    ma = annual[(annual.city == city) & (annual.scale == "Metro")].iloc[0]
    for indicator, col, unit, meaning in indicator_defs:
        city_value = ca[col]
        metro_value = ma[col]
        gap = city_value - metro_value
        nd = gap / ((city_value + metro_value) / 2) * 100 if (city_value + metro_value) else None
        records.append({
            "record_id": rid,
            "city": city,
            "indicator": indicator,
            "unit": unit,
            "city_value": city_value,
            "metro_value": metro_value,
            "absolute_paired_difference_city_minus_metro": gap,
            "absolute_difference_magnitude": abs(gap),
            "normalized_difference_percent": nd,
            "direction": "City > Metro" if gap > 0 else ("City < Metro" if gap < 0 else "City = Metro"),
            "indicator_interpretation": meaning,
            "scale_sensitivity_class": "High" if abs(nd) >= 15 else ("Moderate" if abs(nd) >= 5 else "Low")
        })
        rid += 1
pd.DataFrame(records).to_csv(OUT / "13_APD_summary.csv", index=False, encoding="utf-8-sig")

records = []
rid = 1
for city in cities:
    for scale in ["City", "Metro"]:
        am = rush[(rush.city == city) & (rush.scale == scale) & (rush.period == "AM")].iloc[0]
        pm = rush[(rush.city == city) & (rush.scale == scale) & (rush.period == "PM")].iloc[0]
        edp_tt = pm.tt10_seconds - am.tt10_seconds
        edp_con = pm.congestion_percent - am.congestion_percent
        edp_speed = pm.speed_kmh - am.speed_kmh
        pai = edp_tt / ((pm.tt10_seconds + am.tt10_seconds) / 2)
        severity = "Severe evening penalty" if edp_tt >= 240 else ("Moderate evening penalty" if edp_tt >= 120 else ("Mild evening penalty" if edp_tt > 0 else "No evening penalty"))
        records.append({
            "record_id": rid,
            "city": city,
            "scale": scale,
            "am_tt10_seconds": am.tt10_seconds,
            "pm_tt10_seconds": pm.tt10_seconds,
            "edp_tt10_seconds_pm_minus_am": edp_tt,
            "pai_tt10_index": pai,
            "am_congestion_percent": am.congestion_percent,
            "pm_congestion_percent": pm.congestion_percent,
            "edp_congestion_pp_pm_minus_am": edp_con,
            "am_speed_kmh": am.speed_kmh,
            "pm_speed_kmh": pm.speed_kmh,
            "edp_speed_kmh_pm_minus_am": edp_speed,
            "edp_severity_class": severity,
            "source_url": am.source_url,
        })
        rid += 1
pd.DataFrame(records).to_csv(OUT / "14_PAI_EDP_summary.csv", index=False, encoding="utf-8-sig")
print("Wrote APD and PAI/EDP tables.")
