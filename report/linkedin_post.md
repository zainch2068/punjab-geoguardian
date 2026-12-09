# Punjab GeoGuardian — Detecting Urban Expansion and Farmland Loss Using Satellite Imagery

## 1. Project overview
I built a GeoAI prototype that uses Sentinel-2 satellite imagery to detect urban expansion and possible farmland loss on
the Raiwind Road peri-urban belt of Lahore. It compares Feb–Mar imagery from 2019 and 2025, computes vegetation (NDVI) and
built-up (NDBI) indices, classifies land cover, and highlights where agricultural or green land appears to have turned
into built-up land. The output includes 12 maps, area statistics, a 1 km hotspot analysis, a validation and error
analysis, and an interactive Streamlit dashboard.

## 2. Tools and technologies
Python, Google Colab, Google Earth Engine, Sentinel-2, geemap, Folium, Pandas, NumPy, Matplotlib, scikit-learn,
Random Forest, Streamlit and Altair.

## 3. Area and data selection
- **AOI:** Lahore – Raiwind Road peri-urban belt (about 207 km²). It covers the transition from the dense city to active farmland, where new development has been expanding.
- **Years:** 2019 vs 2025, 1 Feb – 31 Mar in both years, so the comparison is between the same season.
- **Data:** Sentinel-2 Surface Reflectance (10 m), scenes with under 20% cloud, plus per-pixel Cloud Score+ masking and median composites (11 and 14 scenes).

## 4. Methodology
I selected the AOI and built cloud-free RGB composites for both years, then computed NDVI and NDBI. Next I hand-labelled 176
training points for both years with a small labelling tool I built in Colab. I compared an NDVI/NDBI rule baseline with a
Random Forest and used the rule for the final maps, because it scored slightly better on held-out points. Finally I compared
the two classified maps pixel by pixel, removed small noisy patches, calculated areas and mapped the hotspots on a 1 km grid.

## 5. Results
- **Total AOI:** 206.9 km²
- **Vegetation/agriculture:** 90.0 km² in 2019, 79.3 km² in 2025
- **Built-up:** 71.3 km² in 2019, 81.4 km² in 2025 (34% → 39% of the area)
- **Estimated agriculture-to-urban conversion:** about 12.2 km², or 5.9% of the AOI and 13.6% of 2019 vegetation
- **Main hotspot:** an east-central belt where crop fields have become a planned road and plot layout, with up to 40 ha converted in a single 1 km² cell

## 6. Validation
I checked 74 new random points blind, without seeing the model's prediction:
- **2019 map:** 54 correct, 20 incorrect (73% accuracy, kappa 0.57)
- **2025 map:** 42 correct, 32 incorrect (57% accuracy)
- **Detected conversion:** 5 of 15 checked points were confirmed

The most common confusion was between new built-up land and bare land.

## 7. Error analysis
Most errors came from new developments at the graded-plot or construction stage, which look like bare soil at 10 m. Others
came from fallow fields with low NDVI in Feb–Mar, from bare soil and concrete both having high NDBI, and from mixed pixels.
The high-resolution reference imagery was also newer than the 2025 satellite image, which explains some disagreements. The
location of the main hotspot is clearly correct, but the exact converted area is an estimate with real uncertainty.

## 8. What I learned
- How to use satellite imagery in an AI project, from data collection to validation.
- How to select an Area of Interest and build cloud-free, same-season composites.
- How NDVI identifies vegetation and NDBI identifies built-up areas, and where they fail.
- Land-use classification with rules and with Random Forest, and how much good training labels matter.
- Change detection between two years, and how to measure the converted area.
- How to validate honestly and turn the errors into concrete improvements.
- How to present map-based AI outputs in a dashboard.

## 9. Future improvements
- Add a bare land / construction class, plus features such as BSI and SWIR-2.
- Use multi-season and multi-year (time-series) composites.
- Collect more training samples and validate against date-matched high-resolution imagery.
- Use a larger, area-weighted validation sample with confidence intervals.
- Try higher-resolution imagery or U-Net segmentation, and add district boundaries.
- Extend the workflow to more districts and add automated PDF reports.

---

## 10. LinkedIn post

Today, I completed AIRI Team PITB – AI Internship Task 3, where I built an end-to-end GeoAI project using satellite imagery
and machine learning. 🛰️

For this task, I developed **Punjab GeoGuardian**, a prototype that detects possible urban expansion and farmland loss by
comparing Sentinel-2 imagery of the Raiwind Road belt of Lahore from 2019 and 2025.

The project covered the complete GeoAI workflow:
- Area of Interest selection
- Satellite imagery collection (cloud-masked, same-season composites)
- NDVI and NDBI calculation
- Land-use classification (rule baseline vs Random Forest)
- Change detection
- Area estimation and 1 km hotspot mapping
- Map visualization and a Streamlit dashboard
- Blind validation of 74 points and error analysis
- Final documentation

📊 Key result: about 12 km² of agricultural/green land (around 6% of the study area) appears to have converted to built-up
land, concentrated in one east-central development belt. Validation also showed where the method struggles: new graded
plots look like bare soil at 10 m. Reporting that uncertainty honestly was one of my biggest lessons.

This project helped me understand how AI can be used for real-world public-sector challenges such as urban planning,
agricultural land monitoring and environmental decision support.

Tools used: Python, Google Colab, Google Earth Engine, Sentinel-2, geemap/Folium, scikit-learn and Streamlit.

Key learning: AI becomes more powerful when it is connected with real-world geography, public data, and decision-making
problems.

🔗 GitHub: https://github.com/zainch2068/punjab-geoguardian

#GeoAI #RemoteSensing #SatelliteImagery #MachineLearning #UrbanPlanning #Agriculture #Python #GoogleEarthEngine #AIRI #PITB #AIInternship
