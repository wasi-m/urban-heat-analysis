# 🌡️ Mumbai Land Surface Temperature (LST) Hotspot Analysis

This project identifies and visualizes urban heat islands across **Mumbai** using 10-meter Land Surface Temperature data derived from Sentinel-2, SRTM, and Landsat fusion (via Google Earth Engine).

---

## 📌 Objective
- Detect high-temperature clusters (top 10% pixels)
- Visualize hotspots with overlay and histogram
- Export results as GeoJSON polygons and GeoTIFF masks

---

## 🧠 Methodology
1. Load the 10-m LST raster.
2. Compute the 90th percentile threshold.
3. Mark and vectorize all areas hotter than that threshold.
4. Export:
   - `lst_hot_mask_90.tif` → Hot area mask  
   - `hot_zones_90.geojson` → Polygon features  
   - `lst_overlay.png` → Colored temperature visualization  
   - `lst_histogram.png` → Temperature distribution  
   - `summary.json` → Metadata summary  

---

## ⚙️ Installation
```bash
git clone https://github.com/wasi-m/urban-heat-analysis.git

cd mumbai-lst-analysis

python -m venv venv

source venv/bin/activate    # or venv\Scripts\activate on Windows

pip install -r requirements.txt
```