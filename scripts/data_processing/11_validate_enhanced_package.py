#!/usr/bin/env python
"""Validate enhanced package structure and key row counts."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "processed" / "TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx"
DATA = ROOT / "data" / "processed" / "paper_ready"

expected = {
    "01_annual_overview": 14,
    "02_monthly_congestion": 336,
    "03_rush_hour_clean": 28,
    "04_heatmap_long": 7056,
    "13_APD_summary": 28,
    "14_PAI_EDP_summary": 14,
    "15_heatmap_signatures": 42,
    "16_regime_classification": 7,
    "17_policy_context": 7,
    "18_tomtom_coverage": 7,
    "19_access_audit_enhanced": 70,
    "20_city_centroids": 7,
}

def count_sheet(sheet):
    return len(pd.read_excel(MASTER, sheet_name=sheet))

def main():
    checks = []
    for sheet, n in expected.items():
        got = count_sheet(sheet)
        checks.append((sheet, got, n, "PASS" if got == n else "FAIL"))

    csvs = [
        "13_APD_summary.csv",
        "14_PAI_EDP_summary.csv",
        "15_heatmap_signatures.csv",
        "16_regime_classification.csv",
        "17_policy_engineering_context.csv",
        "18_tomtom_malaysia_coverage_proof.csv",
        "19_access_audit_enhanced.csv",
        "20_city_centroids_map_labels.csv",
    ]
    for c in csvs:
        checks.append((c, "exists" if (DATA / c).exists() else "missing", "exists", "PASS" if (DATA / c).exists() else "FAIL"))

    report = ["Enhanced package validation", "=" * 32]
    for item, got, exp, status in checks:
        report.append(f"{status}: {item}: got={got}, expected={exp}")
    report.append("")
    report.append("Overall: " + ("PASS" if all(x[-1] == "PASS" for x in checks) else "FAIL"))
    text = "\n".join(report)
    print(text)
    (ROOT / "validation").mkdir(exist_ok=True)
    (ROOT / "validation" / "enhanced_validation_report_auto.txt").write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()
