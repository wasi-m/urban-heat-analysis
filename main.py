"""
Mumbai 10m Land Surface Temperature (LST) Hotspot Analysis
-----------------------------------------------------------
This script processes a 10m-resolution LST raster (e.g. Sentinel-2, SRTM, Landsat fusion)
to identify and visualize urban heat islands in Mumbai.

Steps:
1. Load and analyze LST raster
2. Identify top 10% hottest zones
3. Vectorize and save GeoJSON polygons
4. Generate visualization (overlay + histogram)
"""

import os
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio import features
from shapely.geometry import shape, mapping
import matplotlib.pyplot as plt
import imageio.v2 as imageio

# ---------------------- CONFIG ----------------------
DATA_DIR = Path("data")
LST_PATH = DATA_DIR / "LST_10m_prediction.tif"
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------- STEP 1: LOAD ----------------------
with rasterio.open(LST_PATH) as src:
    lst = src.read(1).astype(np.float32)
    transform = src.transform
    crs = src.crs
    meta = src.meta.copy()

valid_mask = np.isfinite(lst)
valid_vals = lst[valid_mask]
p90 = float(np.percentile(valid_vals, 90))
print(f"90th percentile (Hot Threshold): {p90:.2f}")

# ---------------------- STEP 2: HOT ZONE EXTRACTION ----------------------
hot_mask = np.zeros_like(lst, dtype=np.uint8)
hot_mask[valid_mask & (lst > p90)] = 1

hot_meta = meta.copy()
hot_meta.update({"dtype": "uint8", "count": 1, "nodata": 0})
hot_raster_path = RESULTS_DIR / "lst_hot_mask_90.tif"
with rasterio.open(hot_raster_path, "w", **hot_meta) as dst:
    dst.write(hot_mask, 1)

# ---------------------- STEP 3: VECTORIZE HOT ZONES ----------------------
shapes_gen = features.shapes(hot_mask, mask=hot_mask.astype(bool), transform=transform)
features_list = [
    {"type": "Feature", "geometry": mapping(shape(geom)), "properties": {}}
    for geom, value in shapes_gen if value == 1
]

hot_geojson_path = RESULTS_DIR / "hot_zones_90.geojson"
with open(hot_geojson_path, "w") as f:
    json.dump({"type": "FeatureCollection", "features": features_list}, f)
print(f"Extracted {len(features_list)} hot zone polygons")

# ---------------------- STEP 4: VISUALIZATION ----------------------
cmap = plt.get_cmap("inferno")
normed = (lst - np.nanmin(valid_vals)) / (np.nanmax(valid_vals) - np.nanmin(valid_vals) + 1e-9)
normed = np.clip(normed, 0, 1)
rgba = cmap(normed)
overlay_png = RESULTS_DIR / "lst_overlay.png"
imageio.imwrite(overlay_png, (rgba * 255).astype(np.uint8))
print(f"Overlay image saved: {overlay_png}")

plt.figure(figsize=(6, 4))
plt.hist(valid_vals.flatten(), bins=80)
plt.title("LST Value Distribution")
plt.xlabel("LST (°C or scaled units)")
plt.ylabel("Pixel Count")
plt.tight_layout()
hist_path = RESULTS_DIR / "lst_histogram.png"
plt.savefig(hist_path, dpi=150)
plt.close()

# ---------------------- STEP 5: SUMMARY ----------------------
summary = {
    "input_raster": str(LST_PATH),
    "p90_threshold": p90,
    "hot_mask": str(hot_raster_path),
    "hot_zones_geojson": str(hot_geojson_path),
    "overlay_image": str(overlay_png),
    "histogram": str(hist_path),
    "hot_zone_count": len(features_list),
}
with open(RESULTS_DIR / "summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("\nAnalysis complete. Outputs saved in ./results/")
