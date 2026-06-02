#!/usr/bin/env python
"""Export compact manuscript tables from enhanced data."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "processed" / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx"
DATA = ROOT / "data" / "processed" / "paper_ready"
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

annual = pd.read_excel(MASTER, sheet_name="01_annual_overview")
apd = pd.read_csv(DATA / "13_APD_summary.csv")
edp = pd.read_csv(DATA / "14_PAI_EDP_summary.csv")
reg = pd.read_csv(DATA / "16_regime_classification.csv")
policy = pd.read_csv(DATA / "17_policy_engineering_context.csv")

annual[["city","scale","avg_congestion_percent","avg_travel_time_10km_seconds","avg_speed_rush_hour_kmh","avg_distance_15min_km"]].to_csv(OUT / "Table_annual_paired_descriptive.csv", index=False, encoding="utf-8-sig")
apd.pivot(index="city", columns="indicator", values="normalized_difference_percent").reset_index().to_csv(OUT / "Table_APD_normalized_differences.csv", index=False, encoding="utf-8-sig")
edp[["city","scale","edp_tt10_seconds_pm_minus_am","pai_tt10_index","edp_congestion_pp_pm_minus_am","edp_speed_kmh_pm_minus_am","edp_severity_class"]].to_csv(OUT / "Table_PAI_EDP.csv", index=False, encoding="utf-8-sig")
reg.to_csv(OUT / "Table_regime_classification.csv", index=False, encoding="utf-8-sig")
policy[["city","public_transport_supply_proxy_0_3","its_signal_proxy_0_3","transit_context_note","its_context_note"]].to_csv(OUT / "Table_policy_engineering_context.csv", index=False, encoding="utf-8-sig")
print(f"Wrote manuscript tables to {OUT}")
