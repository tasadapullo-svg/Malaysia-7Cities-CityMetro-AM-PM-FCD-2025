"""Fig. 1. Study-area map for the seven paired reporting units.

Data inputs
-----------
1. `20_city_centroids` from the master workbook:
   centroid longitude/latitude and label offsets for each city.
2. `data/raw/osm_boundaries/*.geojson`:
   OSM-derived reporting-unit boundary polygons used for map overlays.

Derivation logic
----------------
- The figure is descriptive, not analytical.
- City centroids are used only for label placement.
- OSM reporting-unit boundaries are displayed as boundary evidence.
- A Malaysia/Southeast Asia base map is drawn with Basemap if available;
  otherwise the script falls back to a boundary-only map so that reproduction
  still works without internet access or external shapefiles.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from figure_config import MASTER, RAW, OUT, CITY_ORDER, set_style, save_figure


def _load_centroids() -> pd.DataFrame:
    df = pd.read_excel(MASTER, sheet_name="20_city_centroids")
    df["city"] = pd.Categorical(df["city"], categories=CITY_ORDER, ordered=True)
    return df.sort_values("city")


def _try_draw_basemap(ax, llcrnrlon: float, llcrnrlat: float, urcrnrlon: float, urcrnrlat: float):
    """Draw a no-internet base map if mpl_toolkits.basemap exists."""
    try:
        from mpl_toolkits.basemap import Basemap
        bm = Basemap(
            projection="merc",
            llcrnrlon=llcrnrlon, llcrnrlat=llcrnrlat,
            urcrnrlon=urcrnrlon, urcrnrlat=urcrnrlat,
            resolution="i", ax=ax,
        )
        bm.drawmapboundary(fill_color="white", linewidth=0)
        bm.fillcontinents(color="#F1F1F1", lake_color="white", zorder=0)
        bm.drawcoastlines(color="#8A8A8A", linewidth=0.45, zorder=1)
        bm.drawcountries(color="#8A8A8A", linewidth=0.45, zorder=1)
        return bm
    except Exception:
        return None


def _plot_boundaries(ax, bm=None):
    """Overlay the seven OSM boundary GeoJSON polygons."""
    try:
        import geopandas as gpd
        boundary_dir = RAW / "osm_boundaries"
        for fp in sorted(boundary_dir.glob("*.geojson")):
            gdf = gpd.read_file(fp).to_crs("EPSG:4326")
            if bm is not None:
                # Transform polygon coordinates to Basemap coordinates manually.
                for geom in gdf.geometry:
                    if geom.geom_type == "Polygon":
                        polygons = [geom]
                    else:
                        polygons = list(geom.geoms)
                    for poly in polygons:
                        xs, ys = poly.exterior.xy
                        x, y = bm(xs, ys)
                        ax.plot(x, y, color="black", linewidth=1.1, zorder=4)
            else:
                gdf.boundary.plot(ax=ax, edgecolor="black", linewidth=1.0, zorder=4)
    except Exception as exc:
        ax.text(0.02, 0.02, f"Boundary overlay unavailable: {exc}", transform=ax.transAxes, fontsize=7)


def _add_scale_bar(ax, bm=None) -> None:
    """Add a simple visual scale bar; the value is approximate for manuscript layout."""
    if bm is not None:
        x0, y0 = bm(99.4, 1.1)
        x1, _ = bm(104.0, 1.1)
        length = x1 - x0
        seg = length / 4
        for i in range(4):
            ax.add_patch(Rectangle((x0 + i * seg, y0), seg, 45000,
                                   facecolor="black" if i % 2 == 0 else "white",
                                   edgecolor="black", linewidth=0.7, zorder=10))
        for i, label in enumerate(["0", "125", "250", "375", "500 km"]):
            ax.text(x0 + i * seg, y0 + 62000, label, ha="center", va="bottom", fontsize=8)
    else:
        ax.plot([99.7, 104.2], [1.05, 1.05], color="black", lw=2)
        ax.text(99.7, 1.15, "0", fontsize=8)
        ax.text(104.2, 1.15, "~500 km", fontsize=8, ha="right")


def main() -> None:
    set_style(10)
    cent = _load_centroids()

    fig = plt.figure(figsize=(16, 8.8))
    ax = fig.add_axes([0.02, 0.08, 0.73, 0.86])
    inset = fig.add_axes([0.76, 0.11, 0.22, 0.28])

    bm = _try_draw_basemap(ax, 99.0, 0.7, 120.5, 7.4)
    _plot_boundaries(ax, bm=bm)

    # Label positions mimic the uploaded manuscript figure: lines point to OSM boundaries.
    label_pos = {
        "George Town": (96.2, 5.45),
        "Seberang Perai": (96.2, 5.15),
        "Ipoh": (97.2, 4.45),
        "Kuala Lumpur": (96.7, 2.95),
        "Kajang": (97.5, 2.55),
        "Kota Bharu": (104.4, 6.25),
        "Johor Bahru": (104.7, 1.60),
    }
    for _, row in cent.iterrows():
        lon, lat = row["centroid_lon"], row["centroid_lat"]
        lab_lon, lab_lat = label_pos[row["city"]]
        if bm is not None:
            x, y = bm(lon, lat)
            lx, ly = bm(lab_lon, lab_lat)
        else:
            x, y, lx, ly = lon, lat, lab_lon, lab_lat
        ax.plot(x, y, marker="o", ms=3.0, color="black", zorder=5)
        ax.annotate(row["label_name"], xy=(x, y), xytext=(lx, ly),
                    textcoords="data", ha="right" if lab_lon < lon else "left", va="center",
                    arrowprops=dict(arrowstyle="-", color="black", lw=0.9, shrinkA=2, shrinkB=2),
                    fontsize=13, zorder=6)

    # North arrow.
    if bm is not None:
        nx, ny = bm(99.35, 6.4)
        ax.text(nx, ny + 80000, "N", ha="center", fontsize=14)
        ax.annotate("", xy=(nx, ny + 65000), xytext=(nx, ny - 90000),
                    arrowprops=dict(arrowstyle="simple", facecolor="black", edgecolor="black"))
    else:
        ax.text(99.3, 6.55, "N", ha="center", fontsize=14)
        ax.annotate("", xy=(99.3, 6.35), xytext=(99.3, 5.85),
                    arrowprops=dict(arrowstyle="simple", facecolor="black", edgecolor="black"))

    _add_scale_bar(ax, bm=bm)
    ax.set_axis_off()

    # Southeast Asia locator inset.
    bm2 = _try_draw_basemap(inset, 65, -45, 150, 45)
    if bm2 is not None:
        x1, y1 = bm2(99, 0.7)
        x2, y2 = bm2(120.5, 7.4)
        inset.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec="black", lw=1.0, zorder=8))
    else:
        inset.set_xlim(65, 150); inset.set_ylim(-45, 45)
        inset.add_patch(Rectangle((99, 0.7), 21.5, 6.7, fill=False, ec="black", lw=1.0))
    inset.set_xticks([]); inset.set_yticks([])
    for spine in inset.spines.values():
        spine.set_visible(True); spine.set_linewidth(0.8)

    fig.savefig(OUT / "Fig1_study_area_map.png", dpi=300)
    save_figure(fig, "Fig1_study_area_map")
    plt.close(fig)
    print("Wrote Fig. 1 study-area map.")


if __name__ == "__main__":
    main()
