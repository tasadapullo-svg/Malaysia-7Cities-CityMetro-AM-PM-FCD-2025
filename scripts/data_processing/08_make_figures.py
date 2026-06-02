#!/usr/bin/env python
"""Generate manuscript-ready diagnostic figures from enhanced tables."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "paper_ready"
OUT = ROOT / "outputs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["font.size"] = 9

# Fig APD: normalized difference by city/indicator
apd = pd.read_csv(DATA / "13_APD_summary.csv")
pivot = apd.pivot(index="city", columns="indicator", values="normalized_difference_percent")
fig, ax = plt.subplots(figsize=(10, 5.6))
pivot[["congestion","tt10","speed","distance_15min"]].plot(kind="bar", ax=ax)
ax.axhline(0, linewidth=0.8)
ax.set_ylabel("Normalized difference, City minus Metro (%)")
ax.set_xlabel("")
ax.set_title("Annual paired scale differences")
ax.legend(loc="best", frameon=False)
fig.tight_layout()
fig.savefig(OUT / "Fig_APD_normalized_difference.png", dpi=300)
fig.savefig(OUT / "Fig_APD_normalized_difference.tiff", dpi=300)
plt.close(fig)

# Fig EDP: PM-AM TT10
edp = pd.read_csv(DATA / "14_PAI_EDP_summary.csv")
pivot = edp.pivot(index="city", columns="scale", values="edp_tt10_seconds_pm_minus_am")
fig, ax = plt.subplots(figsize=(10, 5.6))
pivot[["City","Metro"]].plot(kind="bar", ax=ax)
ax.set_ylabel("Evening dominance penalty: PM-AM TT10 (s)")
ax.set_xlabel("")
ax.set_title("Evening peak penalty by scale")
ax.legend(loc="best", frameon=False)
fig.tight_layout()
fig.savefig(OUT / "Fig_EDP_PM_AM_TT10.png", dpi=300)
fig.savefig(OUT / "Fig_EDP_PM_AM_TT10.tiff", dpi=300)
plt.close(fig)

# Fig heatmap signatures: PM-AM travel time signature
hs = pd.read_csv(DATA / "15_heatmap_signatures.csv")
tt = hs[hs.indicator == "travel_time"].pivot(index="city", columns="scale", values="pm_minus_am_mean")
fig, ax = plt.subplots(figsize=(10, 5.6))
tt[["City","Metro"]].plot(kind="bar", ax=ax)
ax.axhline(0, linewidth=0.8)
ax.set_ylabel("PM-AM mean travel time from heatmap (s)")
ax.set_xlabel("")
ax.set_title("Heatmap-derived PM dominance signature")
ax.legend(loc="best", frameon=False)
fig.tight_layout()
fig.savefig(OUT / "Fig_heatmap_PM_dominance.png", dpi=300)
fig.savefig(OUT / "Fig_heatmap_PM_dominance.tiff", dpi=300)
plt.close(fig)

# Fig regimes
reg = pd.read_csv(DATA / "16_regime_classification.csv")
fig, ax = plt.subplots(figsize=(8, 5.6))
for label, g in reg.groupby("regime_label"):
    ax.scatter(g["mean_abs_nd_core"], g["mean_abs_rank_shift"], label=label)
    for _, row in g.iterrows():
        ax.annotate(row["city"], (row["mean_abs_nd_core"], row["mean_abs_rank_shift"]), xytext=(3,3), textcoords="offset points", fontsize=8)
ax.set_xlabel("Mean absolute normalized difference (%)")
ax.set_ylabel("Mean absolute rank shift")
ax.set_title("Exploratory diagnostic regimes")
ax.legend(loc="best", frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "Fig_regime_classification.png", dpi=300)
fig.savefig(OUT / "Fig_regime_classification.tiff", dpi=300)
plt.close(fig)

print(f"Wrote figures to {OUT}")
