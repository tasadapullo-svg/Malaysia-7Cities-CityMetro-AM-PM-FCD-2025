"""Run all figure scripts sequentially.

Usage from project root:
    python scripts/00_run_all_figures.py

Generated PNG/TIFF outputs will be saved to:
    outputs/figures/
"""
from __future__ import annotations

from pathlib import Path
import runpy
import time

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIGURE_FILES = [
    "01_fig1_study_area_map.py",
    "02_fig2_framework_diagram.py",
    "03_fig3_annual_scale_sensitivity.py",
    "04_fig4_peak_temporal_asymmetry.py",
    "05_fig5_diagnostic_regimes.py",
    "06_fig6_robustness_intervention_matrix.py",
]


def main() -> None:
    t0 = time.time()
    for filename in FIGURE_FILES:
        print(f"[RUN] {filename}")
        ns = runpy.run_path(str(SCRIPTS / filename))
        ns["main"]()
    print(f"[DONE] All figures generated in {time.time() - t0:.1f} seconds.")


if __name__ == "__main__":
    main()
