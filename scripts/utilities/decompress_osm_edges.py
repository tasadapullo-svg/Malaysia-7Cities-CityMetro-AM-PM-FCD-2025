"""Decompress OSM road-edge files stored as .geojson.gz.

Usage:
    python scripts/utilities/decompress_osm_edges.py

Output:
    data/raw/osm_road_edges_uncompressed/*.geojson
"""
from pathlib import Path
import gzip, shutil

root = Path(__file__).resolve().parents[2]
src = root / "data" / "raw" / "osm_road_edges_compressed"
dst = root / "data" / "raw" / "osm_road_edges_uncompressed"
dst.mkdir(parents=True, exist_ok=True)

for gz_path in sorted(src.glob("*.geojson.gz")):
    out_path = dst / gz_path.name.replace(".geojson.gz", ".geojson")
    with gzip.open(gz_path, "rb") as f_in, open(out_path, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    print(f"Decompressed: {gz_path.name} -> {out_path.relative_to(root)}")
