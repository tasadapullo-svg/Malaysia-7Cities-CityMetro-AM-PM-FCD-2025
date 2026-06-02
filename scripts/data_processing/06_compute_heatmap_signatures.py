#!/usr/bin/env python
"""Compute 24x7 heatmap temporal signatures."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "processed" / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx"
OUT = ROOT / "data" / "processed" / "paper_ready"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_excel(MASTER, sheet_name="04_heatmap_long")
weekday = {"Mon", "Tue", "Wed", "Thu", "Fri"}
weekend = {"Sat", "Sun"}
am_hours = {7, 8, 9}
pm_hours = {17, 18, 19}

records = []
rid = 1
mean_lookup = df.groupby(["city", "scale", "indicator"])["value_numeric"].mean()
for (city, scale, indicator), g in df.groupby(["city", "scale", "indicator"], sort=False):
    city_mean = mean_lookup.get((city, "City", indicator))
    metro_mean = mean_lookup.get((city, "Metro", indicator))
    diff = city_mean - metro_mean
    wk_peak = g[g.day_of_week.isin(weekday) & g.hour_24h.isin(am_hours | pm_hours)]["value_numeric"].mean()
    we_peak = g[g.day_of_week.isin(weekend) & g.hour_24h.isin(am_hours | pm_hours)]["value_numeric"].mean()
    am_peak = g[g.day_of_week.isin(weekday) & g.hour_24h.isin(am_hours)]["value_numeric"].mean()
    pm_peak = g[g.day_of_week.isin(weekday) & g.hour_24h.isin(pm_hours)]["value_numeric"].mean()
    night = g[g.hour_24h.isin({0,1,2,3,4,5})]["value_numeric"].mean()
    offpeak = g[g.day_of_week.isin(weekday) & g.hour_24h.isin({10,11,12,13,14,15})]["value_numeric"].mean()
    max_row = g.loc[g.value_numeric.idxmax()]
    min_row = g.loc[g.value_numeric.idxmin()]
    pm_minus_am = pm_peak - am_peak
    if indicator in ["travel_time", "congestion"]:
        sig = "PM-dominant weekday burden" if pm_minus_am > 0.08 * am_peak else ("AM-PM balanced weekday burden" if abs(pm_minus_am) <= 0.08 * am_peak else "AM-dominant weekday burden")
        if we_peak / wk_peak >= 0.9:
            sig += " + weekend-sensitive"
    else:
        sig = "PM speed-deficit" if pm_minus_am < -0.08 * am_peak else ("AM-PM balanced speed" if abs(pm_minus_am) <= 0.08 * am_peak else "AM speed-deficit")
        if we_peak / wk_peak <= 1.1:
            sig += " + weekend-sensitive"
    records.append({
        "record_id": rid,
        "city": city,
        "scale": scale,
        "indicator": indicator,
        "unit": g.unit.iloc[0],
        "n_cells": len(g),
        "mean_all_cells": g.value_numeric.mean(),
        "weekday_peak_mean": wk_peak,
        "weekend_peak_mean": we_peak,
        "weekday_am_peak_mean": am_peak,
        "weekday_pm_peak_mean": pm_peak,
        "pm_minus_am_mean": pm_minus_am,
        "night_mean_00_05": night,
        "weekday_offpeak_mean_10_15": offpeak,
        "max_cell_value": max_row.value_numeric,
        "max_cell_day": max_row.day_of_week,
        "max_cell_hour": max_row.hour_24h,
        "min_cell_value": min_row.value_numeric,
        "min_cell_day": min_row.day_of_week,
        "min_cell_hour": min_row.hour_24h,
        "city_minus_metro_mean_difference_same_indicator": diff,
        "dominant_temporal_signature": sig,
        "method_note": "Peak windows: AM 07:00-09:00, PM 17:00-19:00; weekdays Mon-Fri; weekend Sat-Sun."
    })
    rid += 1

pd.DataFrame(records).to_csv(OUT / "15_heatmap_signatures.csv", index=False, encoding="utf-8-sig")
print("Wrote heatmap signatures.")
