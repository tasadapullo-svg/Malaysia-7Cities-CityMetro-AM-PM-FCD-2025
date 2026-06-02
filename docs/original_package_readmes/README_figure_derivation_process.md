# Malaysia 7-Cities City–Metropolitan Area Figures: Python Derivation Process

This package contains the Python workflow used to reproduce the six manuscript figures from the enhanced master workbook.

## 1. How to run

```bash
cd Malaysia_7Cities_Figure_Python_Process
pip install -r requirements.txt
python scripts/00_run_all_figures.py
```

Generated figures are written to:

```text
outputs/figures/
```

Each figure is exported as:

- PNG 300 dpi
- PNG 600 dpi
- TIFF 300 dpi
- TIFF 600 dpi

## 2. Data files included

```text
data/processed/TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx
```

This is the master workbook. The scripts mainly use these sheets:

| Sheet | Use |
|---|---|
| `01_annual_overview` | Annual congestion, TT10, speed, 15-min distance by city and scale |
| `03_rush_hour_clean` | AM/PM peak indicators by city and scale |
| `04_heatmap_long` | 24×7 hourly heatmap values |
| `05_osm_context` | Road-network context variables |
| `07_derived_metrics` | Scale sensitivity, rank shift, PAI and ND metrics |
| `08_robustness` | Robustness-check values |
| `17_policy_context` | PT / ITS ordinal proxies |
| `20_city_centroids` | City centroids and label offsets for the map |

Boundary data are also included:

```text
data/raw/osm_boundaries/*.geojson
```

## 3. Figure-by-figure derivation

### Fig. 1 — Study area map

Script:

```text
scripts/01_fig1_study_area_map.py
```

Process:

1. Read city centroids from `20_city_centroids`.
2. Read OSM boundary polygons from `data/raw/osm_boundaries`.
3. Draw Malaysia / Southeast Asia basemap if `basemap` is installed.
4. Overlay seven reporting-unit boundaries.
5. Add leader-line labels, north arrow, approximate scale bar, and locator inset.

Note: if `basemap` is unavailable, the script still produces a boundary-only fallback map.

### Fig. 2 — Four-layer diagnostic framework

Script:

```text
scripts/02_fig2_framework_diagram.py
```

Process:

1. Draw Layer 1 multi-source inputs.
2. Draw Layer 2 paired-scale harmonisation: City scale ↔ Metropolitan Area scale.
3. Draw Layer 3 annual and temporal diagnostic metrics.
4. Add core formulas for ND, PAI, and EDP.
5. Draw Layer 4 engineering outputs: scale sensitivity, evening penalty, regime type, intervention priority.

This figure is created fully from matplotlib patches; no external graphics software is required.

### Fig. 3 — Annual scale-sensitivity diagnostics

Script:

```text
scripts/03_fig3_annual_scale_sensitivity.py
```

Input sheet:

```text
01_annual_overview
```

Core calculations:

```text
ND = 2 × (City − Metropolitan Area) / (City + Metropolitan Area) × 100
```

Direction adjustment:

```text
speed_burden_ND = −speed_ND
15min_distance_burden_ND = −distance_ND
```

Reason: lower speed and lower 15-min distance indicate higher mobility burden.

Panels:

- **Fig. 3a**: paired dumbbell plots for annual congestion, TT10, speed, and 15-min distance.
- **Fig. 3b**: direction-adjusted normalized difference heatmap.
- **Fig. 3c**: Bland–Altman agreement plots for TT10 and speed.

Bland–Altman formulas:

```text
mean_pair = (City + Metropolitan Area) / 2
bias = mean(City − Metropolitan Area)
upper_limit = bias + 1.96 × SD(City − Metropolitan Area)
lower_limit = bias − 1.96 × SD(City − Metropolitan Area)
```

### Fig. 4 — AM/PM peak asymmetry and 24×7 signatures

Script:

```text
scripts/04_fig4_peak_temporal_asymmetry.py
```

Input sheets:

```text
03_rush_hour_clean
04_heatmap_long
```

Core calculations:

```text
EDP_TT10 = PM_TT10 − AM_TT10
PAI_TT10 = (PM_TT10 − AM_TT10) / mean(PM_TT10, AM_TT10)
```

Panels:

- **Fig. 4a**: AM/PM paired peak comparison for TT10, congestion, and speed.
- **Fig. 4b**: EDP and PAI severity by city–scale pair.
- **Fig. 4c**: representative 24×7 TT10 temporal signatures for George Town, Kota Bharu, and Kajang.

Heatmap difference:

```text
Difference = City TT10 − Metropolitan Area TT10
```

### Fig. 5 — Multidimensional diagnostic regimes

Script:

```text
scripts/05_fig5_diagnostic_regimes.py
```

Input sheets:

```text
07_derived_metrics
05_osm_context
17_policy_context
```

Process:

1. Merge annual diagnostic metrics, road-network context, and PT/ITS proxies.
2. Direction-adjust speed and distance variables into burden metrics.
3. Standardize each feature:

```text
z = (x − mean(x)) / std(x)
```

4. Run deterministic K-means with `k = 3` on compact diagnostic features.
5. Label regimes by mean scale sensitivity:

```text
R1 = Scale-stable
R2 = Moderate / mixed
R3 = High sensitivity
```

Panels:

- **Fig. 5a**: standardized diagnostic matrix.
- **Fig. 5b**: K-means diagnostic regime scatter.
- **Fig. 5c**: regime mean profile.

Interpretation constraint: the clustering is exploratory because `n = 7`; it is an engineering diagnostic grouping, not a causal typology.

### Fig. 6 — Robustness and engineering intervention matrix

Script:

```text
scripts/06_fig6_robustness_intervention_matrix.py
```

Input sheets:

```text
08_robustness
07_derived_metrics
03_rush_hour_clean
```

Panel A robustness table:

- Mean `|ND| (%)`
- Spearman rank consistency `ρ`
- Excluding Kuala Lumpur change in `|ND|`

Panel B intervention matrix:

```text
x-axis = mean absolute ND (%)
y-axis = mean PM−AM TT10 penalty (s)
bubble size = mean annual TT10 burden (s)
color = diagnostic regime type
```

Engineering interpretation:

| Matrix region | Interpretation |
|---|---|
| Low scale sensitivity + low evening dominance | Monitoring and maintenance |
| Low scale sensitivity + high evening dominance | Peak-period operations management |
| High scale sensitivity + low evening dominance | Boundary-aware core diagnosis |
| High scale sensitivity + high evening dominance | Integrated core-area and peak-period intervention |

## 4. Reproducibility notes

- The scripts do not modify the source workbook.
- All formulas are computed in Python from the workbook sheets.
- TomTom indicators are treated as platform-reported FCD indicators, not ground-truth detector observations.
- OSM, PT, and ITS variables are contextual descriptors and are not used to make causal claims.
- For SCI submission, keep the exported 600 dpi TIFF files for final journal upload and 300 dpi PNG files for manuscript drafting.
