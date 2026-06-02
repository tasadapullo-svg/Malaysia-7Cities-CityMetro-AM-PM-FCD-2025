#!/usr/bin/env python
"""Classify exploratory diagnostic regimes without requiring scikit-learn."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "processed" / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx"
OUT = ROOT / "data" / "processed" / "paper_ready"
OUT.mkdir(parents=True, exist_ok=True)

derived = pd.read_excel(MASTER, sheet_name="07_derived_metrics")
osm = pd.read_excel(MASTER, sheet_name="05_osm_context")
bg = pd.read_excel(MASTER, sheet_name="06_background")
df = derived.merge(osm[["city","road_density_km_per_km2","high_capacity_road_share_calibrated"]], on="city").merge(bg[["city","vehicle_reg_per_1000_pop_2025"]], on="city")

feature_cols = ["mean_abs_nd_core","mean_abs_rank_shift","delta_pai","road_density_km_per_km2","high_capacity_road_share_calibrated"]
X = df[feature_cols].copy()
X["delta_pai"] = X["delta_pai"].abs()
Z = (X - X.mean()) / X.std(ddof=0).replace(0, 1)

# deterministic k-means, k=3
order = X["mean_abs_nd_core"].argsort().to_numpy()
centroids = Z.iloc[[order[0], order[len(order)//2], order[-1]]].to_numpy()
assign = np.full(len(df), -1)
for _ in range(100):
    dist = ((Z.to_numpy()[:,None,:] - centroids[None,:,:]) ** 2).sum(axis=2)
    new_assign = dist.argmin(axis=1)
    if np.array_equal(new_assign, assign):
        break
    assign = new_assign
    for k in range(3):
        if np.any(assign == k):
            centroids[k] = Z.to_numpy()[assign == k].mean(axis=0)

df["regime_id"] = assign + 1
cluster_mean = df.groupby("regime_id")["mean_abs_nd_core"].mean().sort_values()
labels = {
    cluster_mean.index[0]: "Scale-stable / lower sensitivity",
    cluster_mean.index[1]: "Moderate scale-sensitivity / mixed burden",
    cluster_mean.index[2]: "High scale-sensitivity / core burden",
}
df["regime_label"] = df.regime_id.map(labels)
df["classification_method"] = "Deterministic z-score k-means, k=3, exploratory because n=7."
df["limitation"] = "Exploratory diagnostic grouping only; not a causal or generalizable typology."
df.rename(columns={"vehicle_reg_per_1000_pop_2025":"vehicle_reg_per_1000_pop_2025_state_proxy"}, inplace=True)
cols = ["city","regime_id","regime_label","mean_abs_nd_core","mean_abs_rank_shift","delta_pai","road_density_km_per_km2","high_capacity_road_share_calibrated","vehicle_reg_per_1000_pop_2025_state_proxy","classification_method","limitation"]
df[cols].to_csv(OUT / "16_regime_classification.csv", index=False, encoding="utf-8-sig")
print("Wrote regime classification.")
