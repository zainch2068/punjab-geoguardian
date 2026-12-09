# Punjab GeoGuardian — AI-Based Monitoring of Urban Expansion and Farmland Loss

**AIRI Team PITB – AI Internship Task 3 (GeoAI & Satellite Intelligence)** · by **Chaudary Zain Ul Abideen**

A GeoAI prototype that compares Sentinel-2 satellite imagery of a peri-urban belt of Lahore from **2019 and 2025**, computes
**NDVI and NDBI**, classifies land cover, detects where **agricultural / green land appears to have converted to built-up
land**, measures the area, finds hotspots, validates the result with manually checked points, and presents everything in an
interactive **Streamlit dashboard**.

> ⚠️ Learning prototype — not an official government monitoring system. All figures are *estimated / possible* change and
> do not refer to any specific housing society or private development.

![Top hotspot before / after](outputs/maps/12_hotspot_before_after.png)

---

## Key results

| Metric | Value |
|---|---|
| Area of Interest | Lahore – Raiwind Road peri-urban belt (74.22–74.36 °E, 31.30–31.44 °N) |
| Total AOI area | **206.92 km²** |
| Vegetation / agriculture 2019 → 2025 | 89.98 → 79.33 km² (**−10.65 km²**) |
| Built-up 2019 → 2025 | 71.25 → 81.40 km² (**+10.15 km²**, 34.4% → 39.3% of AOI) |
| **Agriculture-to-urban conversion (estimated)** | **12.22 km² — 5.9% of AOI, 13.6% of 2019 vegetation** |
| Other (bare/cleared) → built-up | 12.37 km² |
| Main hotspot | East-central belt (~31.349 N, 74.31–74.35 E), up to 40 ha converted per 1 km² cell |
| Validation (74 blind-checked points) | 2019 map **73.0%** (κ 0.57) · 2025 map **56.8%** (κ 0.31) · conversion precision 33% |

**Takeaway:** the location of the main conversion belt is clearly confirmed by imagery, while the exact converted area is
uncertain — new developments at the graded-plot / construction stage are easily confused with bare land at 10 m.

| Detected change 2019 → 2025 | Conversion hotspots (1 km grid) |
|---|---|
| ![Change map](outputs/maps/10_change_map.png) | ![Hotspots](outputs/maps/11_hotspots.png) |

---

## Data and setup

| Item | Value |
|---|---|
| Satellite | Copernicus Sentinel-2 SR Harmonized (`COPERNICUS/S2_SR_HARMONIZED`), 10 m |
| Years / window | 2019 and 2025, **1 Feb – 31 Mar** (same season for a fair comparison) |
| Cloud handling | Scene cloud < 20% + Google Cloud Score+ pixel mask (`cs_cdf ≥ 0.6`), median composite |
| Scenes used | 11 (2019), 14 (2025) |
| Indices | NDVI = (B8 − B4)/(B8 + B4) · NDBI = (B11 − B8)/(B11 + B8) |
| Classes | 0 Vegetation / Agriculture · 1 Built-up / Urban · 2 Other (bare, water, mixed) |
| Training samples | 176 hand-labelled points × 2 years (154 Veg · 118 Built-up · 80 Other) |
| Methods | NDVI/NDBI rule baseline vs Random Forest (100 trees, 7 features); rule used for final maps (71.2% vs 65.4% on held-out test points) |

## Methodology

```
AOI → Sentinel-2 (date + cloud filter, Cloud Score+) → Feb–Mar median composites → RGB
    → NDVI & NDBI → manual training samples → rule baseline vs Random Forest
    → land-cover maps 2019 / 2025 → change detection (Vegetation → Built-up, 5-pixel noise filter)
    → area statistics & 1 km hotspots → blind validation (74 points) → error analysis → dashboard
```

## Outputs

**Maps (`outputs/maps/`)**: 12 maps plus figures

| # | Map | # | Map |
|---|---|---|---|
| 00 | AOI boundary | 07 | NDVI/NDBI histograms |
| 01–02 | RGB 2019 / 2025 | 08–09 | Land cover 2019 / 2025 |
| 03–04 | NDVI 2019 / 2025 | 10 | Change-detection map |
| 05–06 | NDBI 2019 / 2025 | 11–12 | Hotspots · top-hotspot before/after |

**Tables (`outputs/`)**: `change_stats.csv`, `class_area.csv`, `transition_matrix.csv`, `top_hotspots.csv`,
`index_stats.csv`, `method_comparison.csv`, `validation_table.csv` (74 points), `validation_summary.csv`,
`error_analysis.csv` (20 cases), `error_analysis_all.csv` (37 cases), `hotspots_grid.geojson`, `summary.json`.

**Data (`data/`)**: training candidates and labels (`training_samples.csv`, `.geojson`), validation candidates and checks.

## Validation & error analysis

- 75 random points (20 per mapped class + 15 in detected conversion), ≥ 100 m from training points, checked **blind**.
- Main error sources (37 incorrect points): **construction-stage / graded plots (16)**, **seasonal / fallow fields (10)**,
  **bare soil ↔ built-up confusion (9)**, mixed pixels and tree-covered housing, and a date mismatch between the recent
  high-resolution reference imagery and the Feb–Mar 2025 composite.

**Improvements:** add a bare/construction class with BSI and B12 · multi-season composites · more Other/Built-up samples ·
date-matched high-res validation · larger area-weighted validation · higher-resolution imagery or U-Net segmentation.

---

## Repository structure

```
├── notebooks/GeoGuardian.ipynb   # full Colab notebook (Parts 1–8) with outputs
├── app/streamlit_app.py          # interactive dashboard
├── app/requirements.txt          # dashboard dependencies
├── .streamlit/config.toml        # dashboard theme
├── outputs/                      # maps, layers, CSV tables, GeoJSON, summary.json
├── data/                         # training & validation points
├── report/GeoGuardian_Report.pdf # final report
├── report/linkedin_post.md       # LinkedIn-ready summary
└── requirements.txt              # notebook dependencies
```

## How to run

**Notebook (Google Colab):** open `notebooks/GeoGuardian.ipynb` in Colab, set `PROJECT_ID` to your Earth Engine Cloud
project, and run the parts in order. Outputs are saved to `MyDrive/GeoGuardian/`.

**Dashboard** (no Earth Engine login needed; it reads the exported layers in `outputs/`):

```bash
python -m pip install -r app/requirements.txt
python -m streamlit run app/streamlit_app.py
```

## Tools

Python · Google Colab · Google Earth Engine · Sentinel-2 · geemap · Folium · Pandas · NumPy · Matplotlib · scikit-learn ·
Random Forest · Streamlit · Altair

## Data sources

Copernicus Sentinel-2 (ESA) via Google Earth Engine · Google Cloud Score+ · Esri World Imagery (reference/basemap) ·
OpenStreetMap.
