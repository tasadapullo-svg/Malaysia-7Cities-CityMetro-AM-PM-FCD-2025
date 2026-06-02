# Malaysia 7 Cities City–Metropolitan Area Traffic Dataset Package

This repository package supports a data-paper / reproducibility submission on paired City scale and Metropolitan Area scale traffic indicators for seven Malaysian reporting units. It combines the paper-ready dataset package and the Python figure-derivation package into one GitHub-ready structure.

## Folder structure

```text
data/
  processed/                       Paper-ready CSV/XLSX tables and derived metrics
  raw/
    tomtom_city_workbooks/          Extracted TomTom city workbooks
    tomtom_screenshots_webp/        Visual source-audit screenshots, converted from PNG
    osm_boundaries/                 City boundary GeoJSON files
    osm_road_edges_compressed/      OSM road-edge GeoJSON stored as .geojson.gz
    population_vehicle/             Population and vehicle-background proxy files
outputs/
  tables/                           Manuscript-ready result tables
  dataset_figures/                  Dataset-package figures
  paper_figures_300dpi_png/         Six paper figures exported as 300-dpi PNG
scripts/
  data_processing/                  Dataset-building and validation scripts
  figure_generation/                Python scripts used to generate manuscript figures
  utilities/                        Decompression helper for OSM edge files
validation/                         Validation reports
docs/                               Research-design notes and original package readmes
metadata/                           Manifest, checksums, and size-control logs
```

## Size-control note

All files in this reorganized package are kept below 25 MB. OSM road-edge files are compressed as `.geojson.gz`; run the utility below to restore them as GeoJSON if needed:

```bash
python scripts/utilities/decompress_osm_edges.py
```

TomTom screenshots were converted to high-quality WebP for GitHub size control. See `metadata/screenshot_conversion_log.csv` for the original-to-repository filename mapping.

## Reproducibility entry points

- Data processing scripts: `scripts/data_processing/`
- Figure-generation scripts: `scripts/figure_generation/`
- Main paper-ready dataset: `data/processed/TomTom_Malaysia_7Cities_City_Metro_2025_Master_ENHANCED.xlsx`
- Paper-ready derived CSV files: `data/processed/paper_ready/`
- File manifest and hashes: `metadata/package_manifest.csv` and `metadata/CHECKSUMS_SHA256.txt`

## Suggested citation placeholder

Please replace the author, title, DOI, and repository URL fields after the GitHub/Zenodo record is created.
