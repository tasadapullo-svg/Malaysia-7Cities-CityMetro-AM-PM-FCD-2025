# Malaysia 7 Cities City-Metropolitan Area Dataset Package - Enhanced Version

This enhanced package is organized for the AJSE/Q1-style manuscript on City vs Metropolitan Area scale sensitivity using TomTom Traffic Index and contextual transport data.

## Key enhanced outputs

- `data/processed/TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx`
- `data/processed/paper_ready/`
- `scripts/05_compute_apd_pai_edp.py`
- `scripts/06_compute_heatmap_signatures.py`
- `scripts/07_cluster_regimes.py`
- `scripts/08_make_figures.py`
- `scripts/09_make_tables.py`
- `scripts/10_export_submission_assets.py`
- `scripts/11_validate_enhanced_package.py`
- `validation/enhanced_validation_report.txt`
- `outputs/figures/`
- `outputs/tables/`

## Analytical scope

The package supports:
- APD: annual paired scale differences.
- PAI: peak asymmetry index.
- EDP: evening dominance penalty.
- Heatmap signatures from 24x7 TomTom grids.
- Exploratory traffic-performance regimes.
- Engineering intervention context matrix.

## Caution

This is a non-causal diagnostic dataset. TomTom reporting boundaries are proprietary. PT/ITS variables are ordinal context descriptors and should be presented as engineering interpretation support, not causal regressors.
