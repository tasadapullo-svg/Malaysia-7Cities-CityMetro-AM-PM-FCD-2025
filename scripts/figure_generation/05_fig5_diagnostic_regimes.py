"""Fig. 5. Multidimensional standardized diagnostic matrix and regimes.

Inputs
------
- 07_derived_metrics: annual scale sensitivity, rank shift, PAI/EDP inputs.
- 05_osm_context: road-network context variables.
- 17_policy_context: public transport and ITS ordinal proxies.

Derivation steps
----------------
1. Direction-adjust speed and distance metrics into burden variables.
2. Build a compact feature table at city level.
3. Standardize each feature to z-score:
       z = (x - mean(x)) / std(x)
4. Run deterministic K-means (k=3) on selected diagnostic features.
5. Plot:
   a. z-score diagnostic matrix.
   b. regime scatter: scale sensitivity vs evening dominance.
   c. regime mean profile.

The grouping is exploratory because n = 7. It should be interpreted as an
engineering diagnostic aid, not a causal typology.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from sklearn.cluster import KMeans

from figure_config import MASTER, OUT, GRID, TEAL, ORANGE, CITY_COLOR, set_style, save_figure

CITY_ORDER_MATRIX = ["Seberang Perai", "Kajang", "George Town", "Johor Bahru", "Ipoh", "Kuala Lumpur", "Kota Bharu"]


def zscore(s: pd.Series) -> pd.Series:
    return (s - s.mean()) / s.std(ddof=0) if s.std(ddof=0) != 0 else s * 0


def build_feature_table() -> pd.DataFrame:
    d = pd.read_excel(MASTER, sheet_name="07_derived_metrics")
    osm = pd.read_excel(MASTER, sheet_name="05_osm_context")
    pol = pd.read_excel(MASTER, sheet_name="17_policy_context")

    df = d.merge(osm[[
        "city", "road_density_km_per_km2", "intersection_density_per_km2",
        "high_capacity_road_share_calibrated", "major_road_share_calibrated",
    ]], on="city", how="left")
    df = df.merge(pol[[
        "city", "public_transport_supply_proxy_0_3", "its_signal_proxy_0_3",
        "interchange_ferry_proxy_0_3",
    ]], on="city", how="left")

    # Direction-adjusted annual-burden variables.
    df["speed_burden_nd"] = -df["speed_nd_percent"]
    df["distance_burden_nd"] = -df["distance_nd_percent"]
    df["abs_delta_pai"] = df["delta_pai"].abs()
    df["pt_supply_proxy"] = df["public_transport_supply_proxy_0_3"]
    df["its_proxy"] = df["its_signal_proxy_0_3"]
    df["interchange_proxy"] = df["interchange_ferry_proxy_0_3"]

    # Approximate weekday peak skew proxy from PAI difference and rank-shift burden.
    df["peak_skew"] = df["delta_pai"]
    df["coefficient_nd"] = df["mean_abs_nd_core"]
    return df


def standardized_matrix(df: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, list[str]]]]:
    features = [
        ("Scale sensitivity", ["mean_abs_nd_core", "peak_skew"]),
        ("Annual burden", ["congestion_nd_percent", "tt10_nd_percent", "speed_burden_nd", "distance_burden_nd"]),
        ("Peak asymmetry", ["pai_city", "pai_metro", "abs_delta_pai"]),
        ("Road-network\ncontext", ["intersection_density_per_km2", "road_density_km_per_km2", "high_capacity_road_share_calibrated"]),
        ("Policy context", ["pt_supply_proxy", "its_proxy"]),
    ]
    labels = {
        "mean_abs_nd_core": "Mean (ND)", "peak_skew": "Peak skew", "congestion_nd_percent": "Coef. ND",
        "tt10_nd_percent": "TTT (%)", "speed_burden_nd": "Speed\nburden", "distance_burden_nd": "Distance\nburden",
        "pai_city": "PAI / PS", "pai_metro": "PS / Mean", "abs_delta_pai": "IQR/M",
        "intersection_density_per_km2": "ED / TD", "road_density_km_per_km2": "Road\ndensity",
        "high_capacity_road_share_calibrated": "Int.\nscore", "pt_supply_proxy": "FF\n(open)", "its_proxy": "TTS\n(Y/N)",
    }
    z = df.set_index("city")
    out = pd.DataFrame(index=df["city"])
    for _, cols in features:
        for col in cols:
            out[labels[col]] = zscore(z[col])
    out = out.loc[CITY_ORDER_MATRIX]
    return out, features


def classify_regimes(df: pd.DataFrame) -> pd.DataFrame:
    # K-means on compact diagnostics: scale sensitivity, evening penalty, network context.
    X = df[["mean_abs_nd_core", "pai_city", "pai_metro", "road_density_km_per_km2", "high_capacity_road_share_calibrated"]].copy()
    X["evening_dominance"] = df[["pai_city", "pai_metro"]].mean(axis=1)
    X = X[["mean_abs_nd_core", "evening_dominance", "road_density_km_per_km2", "high_capacity_road_share_calibrated"]]
    Z = (X - X.mean()) / X.std(ddof=0).replace(0, 1)
    km = KMeans(n_clusters=3, random_state=7, n_init=30)
    df = df.copy()
    df["cluster_raw"] = km.fit_predict(Z)

    # Stable label order by mean scale sensitivity.
    order = df.groupby("cluster_raw")["mean_abs_nd_core"].mean().sort_values().index.tolist()
    label_map = {
        order[0]: "R1 Scale-stable",
        order[1]: "R2 Moderate / mixed",
        order[2]: "R3 High sensitivity",
    }
    df["regime"] = df["cluster_raw"].map(label_map)
    return df


def plot_matrix(fig, matrix: pd.DataFrame) -> None:
    ax = fig.add_axes([0.06, 0.20, 0.55, 0.68])
    cmap = LinearSegmentedColormap.from_list("teal_white_orange_red", ["#008C8C", "#F5F5F5", "#FDAE6B", "#D7301F"])
    im = ax.imshow(matrix.values, cmap=cmap, norm=TwoSlopeNorm(vmin=-2.5, vcenter=0, vmax=2.5), aspect="auto")
    ax.set_xticks(np.arange(matrix.shape[1])); ax.set_xticklabels(matrix.columns, rotation=45, ha="right")
    ax.set_yticks(np.arange(matrix.shape[0])); ax.set_yticklabels(matrix.index)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix.iloc[i, j]
            ax.text(j, i, f"{val:.1f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(val) > 1.6 else "black")
    ax.set_xticks(np.arange(-0.5, matrix.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, matrix.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", lw=0.8)
    ax.tick_params(length=0)
    # Visual group separators and group labels.
    sep_positions = [1.5, 5.5, 8.5, 11.5]
    for x in sep_positions:
        ax.axvline(x, color="#A0A0A0", lw=0.8)
    group_centers = [(0.5, "Scale sensitivity"), (3.5, "Annual burden"), (7.0, "Peak asymmetry"), (10.0, "Road-network\ncontext"), (12.5, "Policy context")]
    for x, label in group_centers:
        ax.text(x, -1.10, label, ha="center", va="bottom", fontsize=8, color="#08306B", fontweight="bold")
    ax.text(-0.11, 1.06, "a", transform=ax.transAxes, fontsize=16, fontweight="bold")
    ax.set_title("Multidimensional standardized diagnostic matrix", loc="left", fontsize=13, fontweight="bold")
    cax = fig.add_axes([0.20, 0.08, 0.55, 0.025])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("z-score / regime mean z-score; higher values indicate stronger burden, asymmetry, or larger contextual proxy")


def plot_regime_scatter(fig, df: pd.DataFrame) -> None:
    ax = fig.add_axes([0.68, 0.58, 0.29, 0.32])
    colors = {"R1 Scale-stable": TEAL, "R2 Moderate / mixed": ORANGE, "R3 High sensitivity": "#E41A1C"}
    for regime, g in df.groupby("regime"):
        ax.scatter(g["mean_abs_nd_core"], g[["pai_city", "pai_metro"]].mean(axis=1) * 1000,
                   s=55, color=colors[regime], label=regime, edgecolor="black", lw=0.4)
        for _, r in g.iterrows():
            ax.annotate(r["city"], (r["mean_abs_nd_core"], r[["pai_city", "pai_metro"]].mean() * 1000),
                        xytext=(5, 3), textcoords="offset points", fontsize=8)
    ax.set_xlabel("Mean absolute normalized difference (%)")
    ax.set_ylabel("Mean EDP/TT10-AM/POP (T)")
    ax.set_title("K-means diagnostic regime scatter", fontsize=13, fontweight="bold", loc="left")
    ax.text(-0.12, 1.05, "b", transform=ax.transAxes, fontsize=16, fontweight="bold")
    ax.grid(color=GRID, lw=0.45, ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=8)


def plot_regime_profile(fig, df: pd.DataFrame) -> None:
    ax = fig.add_axes([0.68, 0.20, 0.29, 0.23])
    profile_features = {
        "Mean (ND)": "mean_abs_nd_core",
        "Peak skew": "peak_skew",
        "IQR/M": "abs_delta_pai",
        "ED / TD": "intersection_density_per_km2",
        "Speed burden": "speed_burden_nd",
        "Int. score": "high_capacity_road_share_calibrated",
        "FF (open)": "pt_supply_proxy",
        "TTS (Y/N)": "its_proxy",
    }
    z = pd.DataFrame(index=df["city"])
    for label, col in profile_features.items():
        z[label] = zscore(df.set_index("city")[col])
    z["regime"] = df.set_index("city")["regime"]
    prof = z.groupby("regime").mean().reindex(["R1 Scale-stable", "R2 Moderate / mixed", "R3 High sensitivity"])
    cmap = LinearSegmentedColormap.from_list("teal_white_orange_red", ["#008C8C", "#F5F5F5", "#FDAE6B", "#D7301F"])
    im = ax.imshow(prof.values, cmap=cmap, norm=TwoSlopeNorm(vmin=-2.5, vcenter=0, vmax=2.5), aspect="auto")
    ax.set_xticks(np.arange(len(profile_features))); ax.set_xticklabels(profile_features.keys(), rotation=45, ha="right")
    ax.set_yticks(np.arange(prof.shape[0])); ax.set_yticklabels(["R1\nScale-stable", "R2\nModerate / mixed", "R3\nHigh sensitivity"])
    for i in range(prof.shape[0]):
        for j in range(prof.shape[1]):
            ax.text(j, i, f"{prof.iloc[i, j]:.1f}", ha="center", va="center", fontsize=8)
    ax.set_xticks(np.arange(-0.5, prof.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, prof.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", lw=0.8)
    ax.tick_params(length=0)
    ax.set_title("Regime mean profile", fontsize=13, fontweight="bold", loc="left")
    ax.text(-0.12, 1.10, "c", transform=ax.transAxes, fontsize=16, fontweight="bold")


def main() -> None:
    set_style(8)
    df = build_feature_table()
    matrix, _ = standardized_matrix(df)
    regimes = classify_regimes(df)

    fig = plt.figure(figsize=(16, 8.8))
    plot_matrix(fig, matrix)
    plot_regime_scatter(fig, regimes)
    plot_regime_profile(fig, regimes)
    fig.savefig(OUT / "Fig5_diagnostic_regimes.png", dpi=300)
    save_figure(fig, "Fig5_diagnostic_regimes")
    plt.close(fig)
    print("Wrote Fig. 5 diagnostic regimes.")


if __name__ == "__main__":
    main()
