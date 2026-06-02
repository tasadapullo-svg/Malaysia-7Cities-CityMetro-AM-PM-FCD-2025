"""Fig. 3. Annual City–Metropolitan Area scale-sensitivity diagnostics.

This script derives three components from the master workbook:

A. Paired annual indicators by city and scale
   - Source sheet: 01_annual_overview
   - Variables: congestion, TT10, speed, 15-min distance.
   - Plot type: dumbbell/paired dot plot.

B. Direction-adjusted normalized scale-difference heatmap
   - Core formula:
       ND = 2 * (City - Metropolitan Area) / (City + Metropolitan Area) * 100
   - For speed and distance, direction is inverted because lower values mean
     higher mobility burden:
       speed_burden_ND   = -speed_ND
       distance_burden_ND = -distance_ND

C. Bland–Altman agreement plots
   - Mean axis: (City + Metropolitan Area) / 2
   - Difference axis: City - Metropolitan Area
   - Mean bias and ±1.96 SD limits are computed across the seven paired cities.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

from figure_config import (
    MASTER, OUT, CITY_ORDER_FIG3, CITY_COLOR, METRO_COLOR, GRID,
    set_style, save_figure, add_panel_label,
)


INDICATORS = [
    ("avg_congestion_percent", "Congestion burden (%)", "Percentage (%)", False),
    ("avg_travel_time_10km_seconds", "Travel-time burden, TT10 (s)", "Seconds (s)", False),
    ("avg_speed_rush_hour_kmh", "Speed burden (km/h)\n(lower speed = higher burden)", "Kilometers per hour (km/h)", True),
    ("avg_distance_15min_km", "15-min distance accessibility (km)", "Kilometers (km)", True),
]


def load_annual() -> pd.DataFrame:
    annual = pd.read_excel(MASTER, sheet_name="01_annual_overview")
    annual = annual[annual["year"].eq(2025)].copy()
    annual["scale"] = annual["scale"].replace({"Metropolitan Area": "Metro"})
    annual["city"] = pd.Categorical(annual["city"], categories=CITY_ORDER_FIG3, ordered=True)
    return annual.sort_values("city")


def paired_table(annual: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for city, g in annual.groupby("city", observed=False):
        if g.empty:
            continue
        c = g[g.scale.eq("City")].iloc[0]
        m = g[g.scale.eq("Metro")].iloc[0]
        rec = {"city": str(city)}
        for col, _, _, invert in INDICATORS:
            city_val = float(c[col])
            metro_val = float(m[col])
            nd = 2 * (city_val - metro_val) / (city_val + metro_val) * 100
            if invert:
                nd = -nd
            rec[f"{col}_city"] = city_val
            rec[f"{col}_metro"] = metro_val
            rec[f"{col}_burden_nd"] = nd
            rec[f"{col}_raw_diff"] = city_val - metro_val
        rows.append(rec)
    return pd.DataFrame(rows)


def plot_panel_a(fig, annual: pd.DataFrame) -> None:
    gs = fig.add_gridspec(2, 4, left=0.06, right=0.98, top=0.94, bottom=0.55, wspace=0.12)
    axes = [fig.add_subplot(gs[0, i]) for i in range(4)]
    ylabels = CITY_ORDER_FIG3
    y = np.arange(len(ylabels))

    for ax, (col, title, xlabel, invert) in zip(axes, INDICATORS):
        city_vals = annual[annual.scale.eq("City")].set_index("city").loc[ylabels, col]
        metro_vals = annual[annual.scale.eq("Metro")].set_index("city").loc[ylabels, col]
        for yi, cv, mv in zip(y, city_vals, metro_vals):
            ax.plot([cv, mv], [yi, yi], color="#8C8C8C", lw=0.9, zorder=1)
        ax.scatter(city_vals, y, color=CITY_COLOR, s=25, marker="o", label="City scale", zorder=3)
        ax.scatter(metro_vals, y, color=METRO_COLOR, s=25, marker="s", label="Metropolitan Area scale", zorder=3)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color=GRID, lw=0.45, ls="--")
        ax.set_ylim(-0.5, len(ylabels) - 0.5)
        ax.invert_yaxis()
        if ax is axes[0]:
            ax.set_yticks(y); ax.set_yticklabels(ylabels)
        else:
            ax.set_yticks(y); ax.set_yticklabels([])
        # Red note: maximum original-unit difference in the indicator.
        max_diff = float(np.max(np.abs(city_vals.values - metro_vals.values)))
        unit = "pp" if "%" in title else ("s" if "TT10" in title else ("km/h" if "Speed" in title else "km"))
        ax.text(0.98, 0.02, f"Δ max = {max_diff:.1f} {unit}", color="#E43D30",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=8)

    axes[0].legend(loc="upper center", bbox_to_anchor=(2.0, -0.24), ncol=2, frameon=False)
    add_panel_label(axes[0], "a", x=-0.34, y=1.14)
    fig.text(0.06, 0.965, "Paired annual indicators by city and scale", fontsize=13, fontweight="bold")


def plot_panel_b(fig, paired: pd.DataFrame) -> None:
    ax = fig.add_axes([0.06, 0.07, 0.33, 0.34])
    cols = [
        "avg_congestion_percent_burden_nd",
        "avg_travel_time_10km_seconds_burden_nd",
        "avg_speed_rush_hour_kmh_burden_nd",
        "avg_distance_15min_km_burden_nd",
    ]
    labels = ["Congestion\nburden", "Travel-time\nburden", "Speed\nburden", "Distance-accessibility\nburden"]
    mat = paired.set_index("city").loc[CITY_ORDER_FIG3, cols]
    cmap = LinearSegmentedColormap.from_list("teal_white_red", ["#00868B", "#F7F7F7", "#D7301F"])
    im = ax.imshow(mat.values, cmap=cmap, norm=TwoSlopeNorm(vmin=-35, vcenter=0, vmax=35), aspect="auto")
    ax.set_xticks(np.arange(len(cols))); ax.set_xticklabels(labels)
    ax.set_yticks(np.arange(len(mat.index))); ax.set_yticklabels(mat.index)
    ax.tick_params(axis="x", labeltop=True, top=True, bottom=False, labelbottom=False)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat.iloc[i, j]
            ax.text(j, i, f"{val:.1f}", ha="center", va="center", fontsize=9,
                    color="white" if abs(val) > 22 else "black")
    ax.set_title("Normalized scale-difference heatmap", loc="left", fontsize=13, fontweight="bold", pad=28)
    ax.set_xticks(np.arange(-0.5, len(cols), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(mat.index), 1), minor=True)
    ax.grid(which="minor", color="white", lw=0.8)
    cax = fig.add_axes([0.405, 0.13, 0.012, 0.22])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("Normalized\ndifference (%)", rotation=0, labelpad=24)
    add_panel_label(ax, "b", x=-0.32, y=1.10)


def bland_altman(ax, paired: pd.DataFrame, base_col: str, title: str, ylabel: str) -> None:
    city = paired[f"{base_col}_city"].astype(float)
    metro = paired[f"{base_col}_metro"].astype(float)
    mean = (city + metro) / 2
    diff = city - metro
    bias = diff.mean()
    sd = diff.std(ddof=1)
    upper, lower = bias + 1.96 * sd, bias - 1.96 * sd
    ax.scatter(mean, diff, s=18, color=CITY_COLOR, zorder=3)
    for x, y, label in zip(mean, diff, paired["city"]):
        ax.annotate(label, (x, y), xytext=(3, 3), textcoords="offset points", fontsize=7)
    ax.axhline(bias, color="black", lw=0.8)
    ax.axhline(upper, color="black", lw=0.8, ls="--")
    ax.axhline(lower, color="black", lw=0.8, ls="--")
    ax.text(0.02, 0.88, f"+1.96 SD = {upper:.1f}", transform=ax.transAxes, fontsize=8)
    ax.text(0.02, 0.53, f"Mean bias = {bias:.1f}", transform=ax.transAxes, fontsize=8)
    ax.text(0.02, 0.11, f"−1.96 SD = {lower:.1f}", transform=ax.transAxes, fontsize=8)
    ax.text(0.98, 0.98, "n = 7", transform=ax.transAxes, ha="right", va="top", fontsize=8)
    ax.set_title(title)
    ax.set_xlabel("Mean of City and Metropolitan Area")
    ax.set_ylabel(ylabel)
    ax.grid(color=GRID, lw=0.45, ls="--")


def plot_panel_c(fig, paired: pd.DataFrame) -> None:
    ax1 = fig.add_axes([0.47, 0.07, 0.25, 0.34])
    ax2 = fig.add_axes([0.75, 0.07, 0.23, 0.34])
    bland_altman(ax1, paired, "avg_travel_time_10km_seconds", "TT10 (s)", "City scale − Metropolitan Area scale (s)")
    bland_altman(ax2, paired, "avg_speed_rush_hour_kmh", "Speed (km/h)", "City scale − Metropolitan Area scale (km/h)")
    ax1.text(-0.25, 1.20, "c", transform=ax1.transAxes, fontsize=16, fontweight="bold")
    fig.text(0.50, 0.44, "Bland–Altman agreement plots", fontsize=13, fontweight="bold")


def main() -> None:
    set_style(9)
    annual = load_annual()
    paired = paired_table(annual)

    fig = plt.figure(figsize=(16, 9.2))
    plot_panel_a(fig, annual)
    plot_panel_b(fig, paired)
    plot_panel_c(fig, paired)
    fig.savefig(OUT / "Fig3_annual_scale_sensitivity.png", dpi=300)
    save_figure(fig, "Fig3_annual_scale_sensitivity")
    plt.close(fig)
    print("Wrote Fig. 3 annual scale-sensitivity diagnostics.")


if __name__ == "__main__":
    main()
