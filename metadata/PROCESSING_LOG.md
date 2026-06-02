# Processing Log

Generated: 2026-06-02

Input archives:

1. `Malaysia_7Cities_CityMetro_Enhanced_PaperReady_20260531.zip`
2. `Malaysia_7Cities_Figure_Python_Process.zip`

Main restructuring decisions:

- Merged data, scripts, validation reports, tables, and figure-generation code into a single GitHub-ready replication package.
- Removed duplicated `outputs/submission_assets` copies to avoid redundant files.
- Stored OSM road-edge GeoJSON files as `.geojson.gz` in `data/raw/osm_road_edges_compressed/` because two original GeoJSON files exceeded 25 MB after extraction.
- Converted TomTom audit screenshots from PNG to high-quality WebP in `data/raw/tomtom_screenshots_webp/` to keep the package compact for GitHub upload.
- Kept paper figure outputs as 300-dpi PNGs in `outputs/paper_figures_300dpi_png/`; 600-dpi/TIFF versions can be regenerated using `scripts/figure_generation/`.
- Added SHA-256 checksums and file-size audit files under `metadata/`.
