"""Fig. 4. AM–PM peak asymmetry and 24×7 temporal signatures.

Panel A derives AM/PM paired comparisons from `03_rush_hour_clean`.
Panel B derives EDP and PAI from the same peak-period data.
Panel C derives representative 24×7 TT10 heatmaps from `04_heatmap_long`.

Core formulas
-------------
EDP_TT10 = PM_TT10 - AM_TT10
PAI_TT10 = (PM_TT10 - AM_TT10) / mean(PM_TT10, AM_TT10)

For speed, PM-AM speed is expected to be negative when PM is worse.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

from figure_config import (
    MASTER, OUT, CITY_ORDER, DAY_ORDER, AM_COLOR, PM_COLOR, CITY_COLOR, METRO_COLOR,
    GRID, set_style, save_figure, add_panel_label,
)


def load_rush() -> pd.DataFrame:
    df = pd.read_excel(MASTER, sheet_name="03_rush_hour_clean")
    df = df[df["year"].eq(2025)].copy()
    df["scale"] = df["scale"].replace({"Metropolitan Area": "Metro"})
    df["city"] = pd.Categorical(df["city"], categories=CITY_ORDER, ordered=True)
    return df.sort_values(["city", "scale", "period"])


def load_heatmap() -> pd.DataFrame:
    df = pd.read_excel(MASTER, sheet_name="04_heatmap_long")
    df = df[(df["year"].eq(2025)) & (df["indicator"].eq("travel_time"))].copy()
    df["scale"] = df["scale"].replace({"Metropolitan Area": "Metro"})
    return df


def peak_metric_table(rush: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (city, scale), g in rush.groupby(["city", "scale"], observed=True):
        am = g[g.period.eq("AM")].iloc[0]
        pm = g[g.period.eq("PM")].iloc[0]
        edp = float(pm.tt10_seconds - am.tt10_seconds)
        pai = edp / np.mean([pm.tt10_seconds, am.tt10_seconds])
        rows.append({
            "city": str(city), "scale": scale,
            "am_tt10": float(am.tt10_seconds), "pm_tt10": float(pm.tt10_seconds),
            "edp_tt10": edp, "pai_tt10": pai,
            "am_congestion": float(am.congestion_percent), "pm_congestion": float(pm.congestion_percent),
            "am_speed": float(am.speed_kmh), "pm_speed": float(pm.speed_kmh),
        })
    return pd.DataFrame(rows)


def paired_peak_subaxis(ax, metric: pd.DataFrame, value_am: str, value_pm: str, scale: str, title: str, xlabel: str, xlim=None):
    sub = metric[metric.scale.eq(scale)].set_index("city").loc[CITY_ORDER]
    y = np.arange(len(sub.index))
    for yi, row in enumerate(sub.itertuples()):
        ax.plot([getattr(row, value_am), getattr(row, value_pm)], [yi, yi], color="#9A9A9A", lw=0.8)
    ax.scatter(sub[value_am], y, color=AM_COLOR, s=15, zorder=3)
    ax.scatter(sub[value_pm], y, color=PM_COLOR, s=15, zorder=3)
    for yi, (a, p) in enumerate(zip(sub[value_am], sub[value_pm])):
        ax.text(a, yi - 0.22, f"{a:.0f}", ha="center", va="top", fontsize=6)
        ax.text(p, yi - 0.22, f"{p:.0f}", ha="center", va="top", fontsize=6)
    ax.set_title(title, fontsize=8)
    ax.set_xlabel(xlabel, fontsize=8)
    ax.grid(axis="x", color=GRID, lw=0.4, ls="--")
    ax.set_ylim(-0.5, len(CITY_ORDER) - 0.5)
    ax.invert_yaxis()
    if xlim:
        ax.set_xlim(*xlim)
    return ax


def plot_panel_a(fig, metric: pd.DataFrame) -> None:
    # 3 metric blocks × 2 scale blocks.
    left, bottom, width, height = 0.055, 0.14, 0.30, 0.78
    gs = fig.add_gridspec(3, 2, left=left, right=left + width, bottom=bottom, top=bottom + height,
                          hspace=0.42, wspace=0.15)
    blocks = [
        ("am_tt10", "pm_tt10", "TT10 travel time", "TT10 (s)", (700, 2050)),
        ("am_congestion", "pm_congestion", "Congestion burden", "Congestion (%)", (25, 108)),
        ("am_speed", "pm_speed", "Speed burden (lower speed = worse)", "Speed (km/h)", (18, 46)),
    ]
    first_ax = None
    for r, (am_col, pm_col, group_title, xlabel, xlim) in enumerate(blocks):
        ax_c = fig.add_subplot(gs[r, 0])
        ax_m = fig.add_subplot(gs[r, 1])
        paired_peak_subaxis(ax_c, metric, am_col, pm_col, "City", "City scale", xlabel, xlim)
        paired_peak_subaxis(ax_m, metric, am_col, pm_col, "Metro", "Metropolitan Area scale", xlabel, xlim)
        if r == 0:
            first_ax = ax_c
        if r > 0:
            ax_c.set_yticklabels([]); ax_m.set_yticklabels([])
        else:
            ax_c.set_yticks(np.arange(len(CITY_ORDER))); ax_c.set_yticklabels(CITY_ORDER)
            ax_m.set_yticks(np.arange(len(CITY_ORDER))); ax_m.set_yticklabels([])
        # Row-level metric name is intentionally not repeated above the axes;
        # the x-axis label and y values keep the panel compact.
    add_panel_label(first_ax, "a", x=-0.30, y=1.45)
    fig.text(left + 0.055, bottom + height + 0.045, "AM–PM paired peak comparison", fontsize=13, fontweight="bold")
    # Legend.
    fig.text(left + 0.09, 0.04, "●", color=AM_COLOR, fontsize=14); fig.text(left + 0.115, 0.043, "AM peak", fontsize=9)
    fig.text(left + 0.19, 0.04, "●", color=PM_COLOR, fontsize=14); fig.text(left + 0.215, 0.043, "PM peak", fontsize=9)


def plot_panel_b(fig, metric: pd.DataFrame) -> None:
    x0, y0, w, h = 0.40, 0.14, 0.25, 0.78
    # EDP top: city and metro columns.
    ax1 = fig.add_axes([x0, y0 + 0.48, w * 0.47, h * 0.36])
    ax2 = fig.add_axes([x0 + w * 0.53, y0 + 0.48, w * 0.47, h * 0.36])
    # PAI bottom.
    ax3 = fig.add_axes([x0, y0 + 0.06, w * 0.47, h * 0.31])
    ax4 = fig.add_axes([x0 + w * 0.53, y0 + 0.06, w * 0.47, h * 0.31])

    edp_order = metric[metric.scale.eq("City")].sort_values("edp_tt10", ascending=False)["city"].tolist()
    y = np.arange(len(edp_order))
    for ax, scale, color in [(ax1, "City", PM_COLOR), (ax2, "Metro", PM_COLOR)]:
        sub = metric[metric.scale.eq(scale)].set_index("city").loc[edp_order]
        ax.hlines(y, 0, sub["edp_tt10"], color="#B0B0B0", lw=0.8)
        ax.scatter(sub["edp_tt10"], y, color=color, s=16)
        for yi, v in enumerate(sub["edp_tt10"]):
            ax.text(v + 8, yi, f"{v:.0f}", va="center", fontsize=7)
        ax.set_xlim(0, max(metric["edp_tt10"]) * 1.20)
        ax.set_ylim(-0.5, len(edp_order) - 0.5); ax.invert_yaxis()
        ax.grid(axis="x", color=GRID, lw=0.4, ls="--")
        ax.set_title(f"{scale} scale", fontsize=8)
        ax.set_xlabel("EDP TT10 PM − AM (s)", fontsize=8)
        ax.set_yticks(y)
        ax.set_yticklabels(edp_order if scale == "City" else [])

    for ax, scale, color in [(ax3, "City", CITY_COLOR), (ax4, "Metro", CITY_COLOR)]:
        sub = metric[metric.scale.eq(scale)].set_index("city").loc[edp_order]
        ax.hlines(y, 0, sub["pai_tt10"], color="#B0B0B0", lw=0.8)
        ax.scatter(sub["pai_tt10"], y, color=color, s=16)
        for yi, v in enumerate(sub["pai_tt10"]):
            ax.text(v + 0.006, yi, f"{v:.2f}", va="center", fontsize=7)
        ax.set_xlim(0, max(metric["pai_tt10"]) * 1.25)
        ax.set_ylim(-0.5, len(edp_order) - 0.5); ax.invert_yaxis()
        ax.grid(axis="x", color=GRID, lw=0.4, ls="--")
        ax.set_title(f"{scale} scale", fontsize=8)
        ax.set_xlabel("PAI TT10 index", fontsize=8)
        ax.set_yticks(y)
        ax.set_yticklabels(edp_order if scale == "City" else [])

    fig.text(x0, y0 + h + 0.045, "b", fontsize=16, fontweight="bold")
    fig.text(x0 + 0.03, y0 + h + 0.045, "EDP and PAI severity by city–scale pair", fontsize=13, fontweight="bold")
    fig.text(x0 + w / 2, y0 + 0.80, "Evening delay penalty (EDP TT10: PM − AM, s)", ha="center", fontsize=9)
    fig.text(x0 + w / 2, y0 + 0.405, "Peak asymmetry index (PAI TT10)", ha="center", fontsize=9, fontweight="bold")


def heatmap_array(hm: pd.DataFrame, city: str, scale: str) -> np.ndarray:
    sub = hm[(hm.city.eq(city)) & (hm.scale.eq(scale))]
    pivot = sub.pivot(index="day_of_week", columns="hour_24h", values="value_numeric")
    pivot = pivot.reindex(index=DAY_ORDER, columns=list(range(24)))
    return pivot.values.astype(float)


def plot_panel_c(fig, hm: pd.DataFrame) -> None:
    cities = ["George Town", "Kota Bharu", "Kajang"]
    x0, y0, w, h = 0.70, 0.18, 0.27, 0.67
    nrows, ncols = len(cities), 3
    gap_x, gap_y = 0.010, 0.085
    cell_w = (w - gap_x * (ncols - 1)) / ncols
    cell_h = (h - gap_y * (nrows - 1)) / nrows
    vmax_tt = hm["value_numeric"].max()
    vmin_tt = hm["value_numeric"].min()
    diff_abs = 600
    axes = []
    for i, city in enumerate(cities):
        city_arr = heatmap_array(hm, city, "City")
        metro_arr = heatmap_array(hm, city, "Metro")
        diff_arr = city_arr - metro_arr
        arrays = [city_arr, metro_arr, diff_arr]
        titles = ["City TT10 (s)", "Metropolitan Area TT10 (s)", "Difference:\nCity − Metropolitan Area (s)"]
        cmaps = ["GnBu", "GnBu", "RdBu_r"]
        norms = [None, None, TwoSlopeNorm(vmin=-diff_abs, vcenter=0, vmax=diff_abs)]
        for j in range(ncols):
            ax = fig.add_axes([x0 + j * (cell_w + gap_x), y0 + (nrows - 1 - i) * (cell_h + gap_y), cell_w, cell_h])
            im = ax.imshow(arrays[j], aspect="auto", cmap=cmaps[j], norm=norms[j], vmin=None if j == 2 else vmin_tt, vmax=None if j == 2 else vmax_tt)
            ax.set_xticks([0, 6, 12, 18, 23]); ax.set_xticklabels(["0", "6", "12", "18", "23"] if i == nrows - 1 else [])
            ax.set_yticks(np.arange(7)); ax.set_yticklabels(DAY_ORDER if j == 0 else [])
            ax.tick_params(length=0)
            if i == 0:
                ax.set_title(titles[j], fontsize=7)
            if j == 0:
                ax.set_ylabel(city, fontsize=9)
            axes.append((ax, im, j))
    # Colorbars.
    cax1 = fig.add_axes([x0, 0.065, cell_w * 1.4, 0.025])
    cbar1 = fig.colorbar(axes[0][1], cax=cax1, orientation="horizontal")
    cbar1.set_label("TT10 travel time (s)")
    cax2 = fig.add_axes([x0 + cell_w * 1.7, 0.065, cell_w * 1.4, 0.025])
    # Use one of the diff images for colorbar.
    diff_im = [im for _, im, j in axes if j == 2][0]
    cbar2 = fig.colorbar(diff_im, cax=cax2, orientation="horizontal")
    cbar2.set_label("City − Metropolitan Area TT10 (s)")
    fig.text(x0 - 0.02, y0 + h + 0.08, "c", fontsize=16, fontweight="bold")
    fig.text(x0 + 0.02, y0 + h + 0.08, "Representative 24×7 TT10 temporal signatures", fontsize=13, fontweight="bold")
    fig.text(x0 + w / 2, 0.035, "Hour of day", ha="center", fontsize=9)


def main() -> None:
    set_style(8)
    rush = load_rush()
    metric = peak_metric_table(rush)
    hm = load_heatmap()

    fig = plt.figure(figsize=(16, 8.6))
    plot_panel_a(fig, metric)
    plot_panel_b(fig, metric)
    plot_panel_c(fig, hm)
    # Vertical separators.
    fig.lines.extend([
        plt.Line2D([0.375, 0.375], [0.08, 0.94], transform=fig.transFigure, color="#BFBFBF", lw=0.8),
        plt.Line2D([0.675, 0.675], [0.08, 0.94], transform=fig.transFigure, color="#BFBFBF", lw=0.8),
    ])
    fig.savefig(OUT / "Fig4_peak_temporal_asymmetry.png", dpi=300)
    save_figure(fig, "Fig4_peak_temporal_asymmetry")
    plt.close(fig)
    print("Wrote Fig. 4 peak temporal asymmetry.")


if __name__ == "__main__":
    main()
