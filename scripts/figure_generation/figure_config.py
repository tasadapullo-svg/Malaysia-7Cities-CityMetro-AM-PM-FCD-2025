"""Common configuration for Malaysia 7-city figure generation.

Run from the project root:
    python scripts/00_run_all_figures.py

All scripts read the master workbook in data/processed and write to outputs/figures.
"""
from __future__ import annotations

from pathlib import Path
import warnings
import matplotlib as mpl
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
MASTER = DATA / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx"
OUT = ROOT / "outputs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

CITY_ORDER = [
    "George Town", "Kota Bharu", "Kuala Lumpur", "Seberang Perai",
    "Johor Bahru", "Ipoh", "Kajang",
]
CITY_ORDER_FIG3 = [
    "Ipoh", "Kota Bharu", "George Town", "Johor Bahru",
    "Kuala Lumpur", "Seberang Perai", "Kajang",
]
DAY_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Core colors used consistently across figures.
CITY_COLOR = "#08306B"      # dark blue
METRO_COLOR = "#0F9D9A"     # teal
AM_COLOR = "#005AB5"        # blue
PM_COLOR = "#DC1F1F"        # red
ORANGE = "#E68613"
TEAL = "#007C77"
GRID = "#D9D9D9"
BLACK = "#000000"
GREY = "#666666"


def set_style(base_font_size: int = 9) -> None:
    """Set journal-style matplotlib defaults.

    Times New Roman is requested for manuscript figures. If the local system
    does not have the font, matplotlib will fall back to a serif font.
    """
    warnings.filterwarnings("ignore", category=UserWarning)
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
        "font.size": base_font_size,
        "axes.titlesize": base_font_size + 1,
        "axes.labelsize": base_font_size,
        "xtick.labelsize": base_font_size - 1,
        "ytick.labelsize": base_font_size - 1,
        "legend.fontsize": base_font_size - 1,
        "figure.dpi": 150,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.05,
        "axes.edgecolor": BLACK,
        "axes.linewidth": 0.8,
        "text.color": BLACK,
        "axes.labelcolor": BLACK,
        "xtick.color": BLACK,
        "ytick.color": BLACK,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def save_figure(fig: plt.Figure, stem: str, dpi_list=(300, 600), tiff_dpi_list=(300,)) -> None:
    """Save journal-ready image files.

    PNG is exported at 300 and 600 dpi. TIFF is exported at 300 dpi by default
    to keep the reproduction package compact and fast. To create 600 dpi TIFF,
    call `save_figure(fig, stem, tiff_dpi_list=(300, 600))` in the script.
    """
    for dpi in dpi_list:
        fig.savefig(OUT / f"{stem}_{dpi}dpi.png", dpi=dpi)
    for dpi in tiff_dpi_list:
        fig.savefig(OUT / f"{stem}_{dpi}dpi.tiff", dpi=dpi, pil_kwargs={"compression": "tiff_lzw"})


def add_panel_label(ax, label: str, x: float = -0.08, y: float = 1.04) -> None:
    ax.text(x, y, label, transform=ax.transAxes, fontsize=16, fontweight="bold", va="bottom", ha="left")
