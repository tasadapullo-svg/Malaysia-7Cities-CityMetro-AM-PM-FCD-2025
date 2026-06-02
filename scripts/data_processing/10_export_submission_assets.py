#!/usr/bin/env python
"""Collect enhanced workbook, CSV tables, figures and validation report into submission_assets."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "submission_assets"
OUT.mkdir(parents=True, exist_ok=True)

files = [
    ROOT / "data" / "processed" / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx",
    ROOT / "validation" / "enhanced_validation_report.txt",
    ROOT / "data" / "processed" / "paper_ready" / "README_paper_ready.md",
]
for f in files:
    if f.exists():
        shutil.copy2(f, OUT / f.name)

for sub in ["data/processed/paper_ready", "outputs/figures", "outputs/tables"]:
    src = ROOT / sub
    dst = OUT / src.name
    dst.mkdir(exist_ok=True)
    if src.exists():
        for f in src.glob("*"):
            if f.is_file():
                shutil.copy2(f, dst / f.name)
print(f"Submission assets exported to {OUT}")
