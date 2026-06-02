"""Fig. 6. Robustness assessment and engineering intervention matrix.

Panel A uses `08_robustness` to summarize whether the core diagnostic results
are robust to metric choice, rank consistency, and large-city exclusion.

Panel B maps each city onto an engineering intervention matrix:
    x-axis = scale sensitivity, measured by mean absolute ND (%).
    y-axis = evening dominance, measured by mean PM-AM TT10 penalty (s).
    bubble size = mean annual TT10 burden (s).
    color = diagnostic regime derived by deterministic K-means.

The matrix converts the analytical results into engineering interpretation,
without making causal claims.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from sklearn.cluster import KMeans

from figure_config import MASTER, OUT, GRID, TEAL, ORANGE, CITY_COLOR, set_style, save_figure


def load_core_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    derived = pd.read_excel(MASTER, sheet_name="07_derived_metrics")
    rush = pd.read_excel(MASTER, sheet_name="03_rush_hour_clean")
    robustness = pd.read_excel(MASTER, sheet_name="08_robustness")
    return derived, rush, robustness


def robustness_table(rob: pd.DataFrame) -> pd.DataFrame:
    indicators = [
        ("congestion", "Congestion"),
        ("tt10_seconds", "TT10"),
        ("speed_kmh", "Speed"),
        ("distance_15min_km", "Distance"),
    ]
    row1, row2, row3 = {}, {}, {}
    for ind, label in indicators:
        nd = rob[(rob.indicator.eq(ind)) & (rob.metric.eq("indicator_sensitivity_index_mean_abs_ND_percent"))]
        row1[label] = float(nd.all_cities_value.iloc[0]) if not nd.empty else np.nan
        rho = rob[(rob.indicator.eq(ind)) & (rob.metric.eq("Spearman_rank_consistency"))]
        row2[label] = float(rho.all_cities_value.iloc[0]) if not rho.empty else np.nan
        excl = rob[(rob.indicator.eq(ind)) & (rob.metric.eq("ISI_mean_abs_ND_percent"))]
        row3[label] = float(excl.difference.iloc[0]) if not excl.empty else np.nan
    table = pd.DataFrame([
        {"Robustness check": "Mean |ND| (%)", **row1, "Interpretation": "Scale effect"},
        {"Robustness check": "Rank consistency (ρ)", **row2, "Interpretation": "Mostly stable"},
        {"Robustness check": "Excl. KL Δ|ND| (pp)", **row3, "Interpretation": "Low influence"},
    ])
    return table


def intervention_data(derived: pd.DataFrame, rush: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, d in derived.iterrows():
        city = d.city
        g = rush[(rush.city.eq(city)) & (rush.year.eq(2025))]
        edps = []
        for scale in ["City", "Metro"]:
            gs = g[g.scale.eq(scale)]
            if gs.empty:
                continue
            am = gs[gs.period.eq("AM")].tt10_seconds.iloc[0]
            pm = gs[gs.period.eq("PM")].tt10_seconds.iloc[0]
            edps.append(float(pm - am))
        mean_edp = float(np.mean(edps))
        mean_annual_tt10 = float(np.mean([d.city_tt10_seconds, d.metro_tt10_seconds]))
        rows.append({
            "city": city,
            "scale_sensitivity": float(d.mean_abs_nd_core),
            "evening_dominance": mean_edp,
            "mean_annual_tt10": mean_annual_tt10,
        })
    df = pd.DataFrame(rows)
    # Deterministic K-means on figure axes plus bubble-size variable.
    X = df[["scale_sensitivity", "evening_dominance", "mean_annual_tt10"]]
    Z = (X - X.mean()) / X.std(ddof=0).replace(0, 1)
    km = KMeans(n_clusters=3, random_state=9, n_init=30)
    df["cluster_raw"] = km.fit_predict(Z)
    order = df.groupby("cluster_raw")["scale_sensitivity"].mean().sort_values().index.tolist()
    label_map = {
        order[0]: "Scale-stable /\nlower sensitivity",
        order[1]: "Moderate scale-\nsensitivity /\nmixed burden",
        order[2]: "High scale-\nsensitivity /\ncore burden",
    }
    df["regime_type"] = df["cluster_raw"].map(label_map)
    return df


def draw_table_panel(ax, table: pd.DataFrame) -> None:
    ax.axis("off")
    ax.text(0.00, 1.07, "a", transform=ax.transAxes, fontsize=16, fontweight="bold")
    ax.text(0.32, 1.05, "Robustness assessment", transform=ax.transAxes,
            ha="center", fontsize=16, fontweight="bold")
    columns = ["Robustness\ncheck", "Congestion", "TT10", "Speed", "Distance", "Interpretation"]
    cell_text = []
    for _, r in table.iterrows():
        vals = [r["Robustness check"]]
        for c in ["Congestion", "TT10", "Speed", "Distance"]:
            val = r[c]
            vals.append("–" if pd.isna(val) else f"{val:.2f}" if abs(val) < 1 else f"{val:.1f}")
        vals.append(r["Interpretation"])
        cell_text.append(vals)
    tbl = ax.table(cellText=cell_text, colLabels=columns, loc="center", cellLoc="center", colLoc="center",
                   colWidths=[0.21, 0.16, 0.14, 0.14, 0.14, 0.21])
    tbl.auto_set_font_size(False); tbl.set_fontsize(9)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("black"); cell.set_linewidth(0.6)
        cell.set_height(0.19 if r == 0 else 0.22)
        if r == 0:
            cell.set_text_props(fontweight="bold")
            cell.set_facecolor("#F5F5F5")
        elif r == 1:
            cell.set_facecolor("#EAF3F8")
        elif r == 2:
            cell.set_facecolor("#E8F4EF")
        elif r == 3:
            cell.set_facecolor("#FCEBDD")
    note = "ND = Normalized Difference; KL = Kuala Lumpur; OSM = OpenStreetMap; TT10 = 10th percentile travel time."
    ax.text(0.0, 0.02, note, transform=ax.transAxes, fontsize=9, va="bottom")


def draw_intervention_panel(ax, df: pd.DataFrame) -> None:
    colors = {
        "Scale-stable /\nlower sensitivity": TEAL,
        "Moderate scale-\nsensitivity /\nmixed burden": ORANGE,
        "High scale-\nsensitivity /\ncore burden": CITY_COLOR,
    }
    # Quadrant thresholds: medians, shown as dashed engineering decision guides.
    x_thr = df["scale_sensitivity"].median()
    y_thr = df["evening_dominance"].median()
    ax.axvline(x_thr, color="#777777", lw=0.8, ls=(0, (5, 4)))
    ax.axhline(y_thr, color="#777777", lw=0.8, ls=(0, (5, 4)))
    ax.grid(color=GRID, lw=0.5, ls="--")

    size = (df["mean_annual_tt10"] - 650) / (1500 - 650) * 600 + 120
    for _, r in df.iterrows():
        ax.scatter(r.scale_sensitivity, r.evening_dominance, s=size.loc[r.name],
                   color=colors[r.regime_type], edgecolor="black", linewidth=0.4, alpha=0.95)
        ax.annotate(r.city, (r.scale_sensitivity, r.evening_dominance),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=9)

    ax.set_xlim(0, max(35, df.scale_sensitivity.max() + 4))
    ax.set_ylim(90, max(350, df.evening_dominance.max() + 30))
    ax.set_xlabel("Scale sensitivity (mean absolute ND, %)")
    ax.set_ylabel("Evening dominance / temporal asymmetry\n(mean PM–AM TT10, s)")
    ax.set_title("Engineering intervention matrix", fontsize=16, fontweight="bold")
    ax.text(-0.13, 1.07, "b", transform=ax.transAxes, fontsize=16, fontweight="bold")

    # Quadrant annotations.
    ax.text(2, ax.get_ylim()[1] - 12, "Peak-period\noperations\nmanagement", fontsize=9, fontstyle="italic", va="top")
    ax.text(x_thr + 12, ax.get_ylim()[1] - 12, "Integrated core-area\nand peak-period\nintervention", fontsize=9, fontstyle="italic", va="top", ha="center")
    ax.text(1, ax.get_ylim()[0] + 8, "Monitoring and\nmaintenance", fontsize=9, fontstyle="italic", va="bottom")
    ax.text(x_thr + 12, ax.get_ylim()[0] + 8, "Boundary-aware\ncore diagnosis", fontsize=9, fontstyle="italic", va="bottom", ha="center")

    # Regime legend.
    handles = [plt.Line2D([0], [0], marker="o", linestyle="", markersize=8,
                          markerfacecolor=colors[k], markeredgecolor="black", label=k) for k in colors]
    leg1 = ax.legend(handles=handles, title="Regime type", frameon=False, loc="center left",
                     bbox_to_anchor=(1.02, 0.72), borderaxespad=0, handletextpad=0.6)
    ax.add_artist(leg1)
    # Bubble-size legend.
    size_vals = [800, 1000, 1200, 1400]
    size_markers = [(v - 650) / (1500 - 650) * 600 + 120 for v in size_vals]
    handles2 = [plt.scatter([], [], s=s, color="#777777", alpha=0.7, edgecolor="black", linewidth=0.3) for s in size_markers]
    ax.legend(handles2, [str(v) for v in size_vals], title="Mean annual\nTT10 burden (s)",
              frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.26), borderaxespad=0, labelspacing=1.4)


def main() -> None:
    set_style(10)
    derived, rush, rob = load_core_data()
    table = robustness_table(rob)
    intervention = intervention_data(derived, rush)

    fig = plt.figure(figsize=(16, 8.5))
    ax_table = fig.add_axes([0.03, 0.08, 0.43, 0.82])
    ax_scatter = fig.add_axes([0.54, 0.15, 0.35, 0.70])
    draw_table_panel(ax_table, table)
    draw_intervention_panel(ax_scatter, intervention)
    fig.savefig(OUT / "Fig6_robustness_intervention_matrix.png", dpi=300)
    save_figure(fig, "Fig6_robustness_intervention_matrix")
    plt.close(fig)
    print("Wrote Fig. 6 robustness and intervention matrix.")


if __name__ == "__main__":
    main()
