"""Punjab GeoGuardian — interactive dashboard.

Run from the project root:
    python -m pip install -r app/requirements.txt
    python -m streamlit run app/streamlit_app.py
"""
import base64
import io
import json
from pathlib import Path

import altair as alt
import folium
import pandas as pd
import streamlit as st
from PIL import Image
from streamlit_folium import st_folium

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
LAYERS = OUT / "layers"
MAPS = OUT / "maps"

st.set_page_config(page_title="Punjab GeoGuardian", page_icon="🛰️", layout="wide",
                   initial_sidebar_state="collapsed")

# ---------------------------------------------------------------- style
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stDataFrame, button, input, select { font-family: 'Inter', sans-serif; }
#MainMenu, footer, [data-testid="stSidebarCollapsedControl"], [data-testid="stDecoration"] { display: none; }
.block-container { max-width: 1280px; padding-top: 2.2rem; padding-bottom: 3rem; }
h1, h2, h3 { letter-spacing: -0.02em; }

.gg-eyebrow { font-size: 12px; font-weight: 600; letter-spacing: .12em; text-transform: uppercase; color: #0f766e; }
.gg-title { font-size: 40px; font-weight: 700; color: #0f172a; margin: 4px 0 6px; letter-spacing: -0.03em; }
.gg-sub { font-size: 16px; color: #475569; margin-bottom: 14px; }
.gg-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.gg-chip { font-size: 12.5px; color: #334155; background: #f1f5f9; border: 1px solid #e2e8f0;
           border-radius: 999px; padding: 4px 12px; }
.gg-note { font-size: 12.5px; color: #94a3b8; margin-top: 6px; }

.gg-kpis { display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin: 26px 0 28px; }
.gg-kpi { border: 1px solid #e5e7eb; border-radius: 14px; padding: 16px 18px; background: #fff; }
.gg-kpi .l { font-size: 11.5px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: #64748b; }
.gg-kpi .v { font-size: 28px; font-weight: 700; color: #0f172a; margin-top: 6px; letter-spacing: -0.02em; }
.gg-kpi .s { font-size: 12.5px; margin-top: 2px; color: #64748b; }
.gg-kpi .s.red { color: #dc2626; }
.gg-kpi.accent { background: #fef2f2; border-color: #fecaca; }

.gg-section { font-size: 13px; font-weight: 600; letter-spacing: .1em; text-transform: uppercase;
              color: #64748b; margin: 8px 0 10px; }
.gg-card { border: 1px solid #e5e7eb; border-radius: 14px; padding: 16px 18px; background: #fff; margin-bottom: 14px; }
.gg-card h4 { font-size: 14px; font-weight: 600; color: #0f172a; margin: 0 0 10px; padding: 0; }
.gg-leg-row { display: flex; align-items: center; gap: 8px; font-size: 13px; color: #334155; margin: 5px 0; }
.gg-sw { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
.gg-grad { height: 10px; border-radius: 5px; margin: 6px 0 4px; }
.gg-grad-lab { display: flex; justify-content: space-between; font-size: 11.5px; color: #64748b; }
.gg-obs { font-size: 13.5px; color: #334155; line-height: 1.55; padding-left: 16px; margin: 0; }
.gg-obs li { margin-bottom: 6px; font-size: 13.5px; line-height: 1.5; }
.gg-foot { font-size: 12px; color: #94a3b8; border-top: 1px solid #e5e7eb; padding-top: 14px; margin-top: 28px; }

iframe { border-radius: 14px; }
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #e5e7eb; }
.stTabs [data-baseweb="tab"] { font-size: 14px; padding: 8px 14px; }
@media (max-width: 1000px) { .gg-kpis { grid-template-columns: repeat(2, 1fr); } }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- data
@st.cache_data
def load_summary():
    return json.loads((OUT / "summary.json").read_text(encoding="utf-8"))


@st.cache_data
def load_csv(name, **kw):
    path = OUT / name
    return pd.read_csv(path, **kw) if path.exists() else None


@st.cache_data
def layer_data_url(name):
    """Encode a layer PNG as a data URL. Full-coverage layers go to JPEG to keep the page light."""
    img = Image.open(LAYERS / f"{name}.png")
    buf = io.BytesIO()
    if name.split("_")[0] in ("rgb", "ndvi", "ndbi"):
        bg = Image.new("RGB", img.size, (0, 0, 0))
        bg.paste(img, mask=img.convert("RGBA").split()[-1])
        bg.save(buf, format="JPEG", quality=85)
        mime = "image/jpeg"
    else:
        img.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


@st.cache_data
def load_geojson(name):
    path = OUT / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


S = load_summary()
Y0, Y1 = S["year_old"], S["year_new"]
minx, miny, maxx, maxy = S["aoi_bounds"]
BOUNDS = [[miny, minx], [maxy, maxx]]
CENTER = [(miny + maxy) / 2, (minx + maxx) / 2]
LEG = S["legends"]
area = pd.DataFrame(S["class_area"]).set_index("Class")
val = {v["Map"]: v for v in S["validation"]}
TH = S["top_hotspot"]

BASE_LAYERS = {"Satellite": "rgb", "NDVI": "ndvi", "NDBI": "ndbi", "Land cover": "class"}


# ---------------------------------------------------------------- helpers
def legend_gradient(title, leg, low, high):
    return (f"<div style='margin-bottom:12px'><div style='font-size:13px;font-weight:600;color:#0f172a'>{title}</div>"
            f"<div class='gg-grad' style='background:linear-gradient(to right,{', '.join(leg['palette'])})'></div>"
            f"<div class='gg-grad-lab'><span>{low}</span><span>{high}</span></div></div>")


def legend_swatches(title, items):
    rows = "".join(f"<div class='gg-leg-row'><span class='gg-sw' style='background:{c}'></span>{n}</div>"
                   for n, c in items.items())
    return f"<div style='margin-bottom:12px'><div style='font-size:13px;font-weight:600;color:#0f172a'>{title}</div>{rows}</div>"


def hotspot_color(v, vmax):
    pal = LEG["hotspots"]["palette"]
    return pal[min(int(v / max(vmax, 1e-9) * (len(pal) - 1) + 0.5), len(pal) - 1)] if v else "#ffffff"


def build_map(year, base_key, show_change, show_hot, opacity, key, height=560):
    m = folium.Map(location=CENTER, zoom_start=12, tiles=None, control_scale=True)
    folium.TileLayer("OpenStreetMap", name="Street map", show=False).add_to(m)
    folium.TileLayer("Esri.WorldImagery", name="Satellite basemap").add_to(m)
    m.get_root().header.add_child(folium.Element(
        "<style>.leaflet-control-attribution{font-size:9px!important;line-height:1.3}</style>"))

    folium.raster_layers.ImageOverlay(image=layer_data_url(f"{base_key}_{year}"), bounds=BOUNDS,
                                      opacity=opacity, name=f"Layer {year}").add_to(m)
    if show_change:
        folium.raster_layers.ImageOverlay(image=layer_data_url("change"), bounds=BOUNDS, opacity=1.0,
                                          name="Detected change").add_to(m)
    if show_hot:
        gj = load_geojson("hotspots_grid.geojson")
        if gj:
            vmax = max(f["properties"]["conv_ha"] for f in gj["features"])
            folium.GeoJson(gj, name="Hotspot grid",
                           style_function=lambda f: {"fillColor": hotspot_color(f["properties"]["conv_ha"], vmax),
                                                     "color": "#ffffff", "weight": 0.4, "fillOpacity": 0.7},
                           tooltip=folium.GeoJsonTooltip(fields=["conv_ha"], aliases=["Converted (ha)"])).add_to(m)
        top = load_csv("top_hotspots.csv", index_col=0)
        if top is not None:
            for rank, r in top.iterrows():
                folium.CircleMarker([r.lat, r.lon], radius=7, color="#ffffff", weight=2, fill=True,
                                    fill_color="#0f172a", fill_opacity=1,
                                    tooltip=f"Hotspot #{rank} · {r.conv_ha:.1f} ha").add_to(m)

    folium.Rectangle(BOUNDS, color="#facc15", weight=2, fill=False, tooltip=S["aoi_name"]).add_to(m)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=height, use_container_width=True, returned_objects=[], key=key)


def show_img(name, caption=None):
    p = MAPS / name
    if p.exists():
        st.image(str(p), caption=caption, width="stretch")


def section(title):
    st.markdown(f"<div class='gg-section'>{title}</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------- header
st.markdown(f"""
<div class='gg-eyebrow'>AIRI · PITB · GeoAI prototype</div>
<div class='gg-title'>Punjab GeoGuardian</div>
<div class='gg-sub'>Monitoring urban expansion and farmland loss with Sentinel-2 satellite imagery.</div>
<div class='gg-chips'>
  <span class='gg-chip'>📍 {S['aoi_name']}</span>
  <span class='gg-chip'>{Y0} → {Y1} · {S['season']}</span>
  <span class='gg-chip'>Sentinel-2 · 10 m</span>
  <span class='gg-chip'>Method: {S['method']}</span>
</div>
<div class='gg-note'>Learning prototype — not an official monitoring system. All figures are estimated / possible change.</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- KPIs
veg_chg = area.loc["Vegetation", "Change (sq. km)"]
blt_chg = area.loc["Built-up", "Change (sq. km)"]
acc0, acc1 = val[f"Land cover {Y0}"]["Accuracy (%)"], val[f"Land cover {Y1}"]["Accuracy (%)"]
st.markdown(f"""
<div class='gg-kpis'>
  <div class='gg-kpi'><div class='l'>Area of interest</div><div class='v'>{S['aoi_km2']:.0f} km²</div>
      <div class='s'>Raiwind Road belt, Lahore</div></div>
  <div class='gg-kpi accent'><div class='l'>Farmland → built-up</div><div class='v'>{S['conv_km2']:.1f} km²</div>
      <div class='s red'>{S['conv_pct_aoi']}% of AOI · {S['conv_pct_veg']}% of {Y0} vegetation</div></div>
  <div class='gg-kpi'><div class='l'>Vegetation {Y1}</div><div class='v'>{area.loc['Vegetation', f'{Y1} (sq. km)']:.1f} km²</div>
      <div class='s red'>{veg_chg:+.1f} km² since {Y0}</div></div>
  <div class='gg-kpi'><div class='l'>Built-up {Y1}</div><div class='v'>{area.loc['Built-up', f'{Y1} (sq. km)']:.1f} km²</div>
      <div class='s red'>{blt_chg:+.1f} km² since {Y0}</div></div>
  <div class='gg-kpi'><div class='l'>Validation accuracy</div><div class='v'>{acc0:.0f}% · {acc1:.0f}%</div>
      <div class='s'>{Y0} · {Y1} · {val[f'Land cover {Y1}']['Points checked']} checked points</div></div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- map controls
section("Explore the map")
c1, c2, c3, c4, c5 = st.columns([1.1, 2.2, 1.1, 1.3, 1.3])
with c1:
    year = st.segmented_control("Year", [Y0, Y1], default=Y1, key="year") or Y1
with c2:
    base_label = st.segmented_control("Layer", list(BASE_LAYERS), default="Satellite", key="layer") or "Satellite"
with c3:
    show_change = st.toggle("Change", value=True)
    show_hot = st.toggle("Hotspots", value=False)
with c4:
    compare = st.toggle(f"Compare {Y0} / {Y1}", value=False)
with c5:
    opacity = st.slider("Opacity", 0.2, 1.0, 0.85, 0.05)

base_key = BASE_LAYERS[base_label]
legend_html = {
    "rgb": legend_swatches("Base layer", {"True-colour Sentinel-2": "#64748b"}),
    "ndvi": legend_gradient("NDVI · vegetation", LEG["ndvi"], f"{LEG['ndvi']['min']} bare", f"{LEG['ndvi']['max']} dense"),
    "ndbi": legend_gradient("NDBI · built-up", LEG["ndbi"], f"{LEG['ndbi']['min']} green/water", f"{LEG['ndbi']['max']} built"),
    "class": legend_swatches("Land cover", LEG["class"]),
}[base_key]
if show_change:
    legend_html += legend_swatches("Detected change", LEG["change"])
if show_hot:
    legend_html += legend_gradient("Hotspots · ha per km²", LEG["hotspots"], "0", f"{LEG['hotspots']['max']:.0f}")

if compare:
    a, b = st.columns(2)
    with a:
        st.caption(f"**{Y0}**")
        build_map(Y0, base_key, show_change, show_hot, opacity, "map_a", height=480)
    with b:
        st.caption(f"**{Y1}**")
        build_map(Y1, base_key, show_change, show_hot, opacity, "map_b", height=480)
    st.markdown(f"<div class='gg-card'>{legend_html}</div>", unsafe_allow_html=True)
else:
    mcol, rcol = st.columns([3, 1.05], gap="medium")
    with mcol:
        build_map(year, base_key, show_change, show_hot, opacity, "map_single")
    with rcol:
        st.markdown(f"<div class='gg-card'><h4>Legend</h4>{legend_html}</div>", unsafe_allow_html=True)
        conv_acc = val["Veg → Built-up conversion"]["Accuracy (%)"]
        st.markdown(f"""
<div class='gg-card'><h4>Key findings</h4><ul class='gg-obs'>
<li><b>{S['conv_km2']:.1f} km²</b> of farmland appears converted to built-up.</li>
<li><b>{S['o2b_km2']:.1f} km²</b> of bare land was also developed.</li>
<li>Main hotspot: east-central belt, <b>{TH['conv_ha']:.0f} ha</b> in one 1 km cell.</li>
<li>Southern farmland is largely stable.</li>
<li>Estimate is uncertain: {conv_acc:.0f}% of checked conversion points confirmed.</li>
</ul></div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- tabs
st.write("")
t1, t2, t3, t4, t5, t6 = st.tabs(["Statistics", "Change & hotspots", "Indices", "Validation", "Errors", "Method"])

with t1:
    a, b = st.columns([1.15, 1], gap="large")
    with a:
        section("Change statistics")
        st.dataframe(load_csv("change_stats.csv"), hide_index=True, width="stretch", height=458)
    with b:
        section("Land cover area (km²)")
        chart_df = area[[f"{Y0} (sq. km)", f"{Y1} (sq. km)"]].reset_index().melt(
            id_vars="Class", var_name="Year", value_name="km²")
        chart_df["Year"] = chart_df["Year"].str[:4]
        chart = (alt.Chart(chart_df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                 .encode(x=alt.X("Class:N", title=None, sort=["Vegetation", "Built-up", "Other"],
                                 axis=alt.Axis(labelAngle=0)),
                         xOffset="Year:N",
                         y=alt.Y("km²:Q", title="km²"),
                         color=alt.Color("Year:N", scale=alt.Scale(range=["#cbd5e1", "#0f766e"]),
                                         legend=alt.Legend(orient="top", title=None)),
                         tooltip=["Class", "Year", "km²"])
                 .properties(height=300))
        st.altair_chart(chart, width="stretch")
        st.dataframe(area.reset_index(), hide_index=True, width="stretch")

with t2:
    a, b = st.columns([1, 1.2], gap="large")
    with a:
        section(f"From–to matrix (km², rows = {Y0})")
        st.dataframe(load_csv("transition_matrix.csv", index_col=0), width="stretch")
        section("Top-5 hotspots (1 km cells)")
        top = load_csv("top_hotspots.csv", index_col=0)
        if top is not None:
            st.dataframe(top.rename(columns={"conv_ha": "Converted (ha)", "share_of_cell_%": "% of cell"}),
                         width="stretch")
    with b:
        show_img("10_change_map.png")
    section("Top hotspot · before / after")
    show_img("12_hotspot_before_after.png")

with t3:
    a, b = st.columns([1, 1.4], gap="large")
    with a:
        section("Index statistics")
        st.dataframe(load_csv("index_stats.csv"), hide_index=True, width="stretch")
        st.markdown("<div class='gg-card'><b>NDVI</b> = (NIR − Red) / (NIR + Red)<br>"
                    "<span style='color:#64748b;font-size:13px'>High for crops and trees.</span><br><br>"
                    "<b>NDBI</b> = (SWIR − NIR) / (SWIR + NIR)<br>"
                    "<span style='color:#64748b;font-size:13px'>High for built-up surfaces (and dry bare soil).</span></div>",
                    unsafe_allow_html=True)
    with b:
        show_img("07_index_histograms.png")

with t4:
    a, b = st.columns([1, 1.3], gap="large")
    with a:
        section("Validation summary")
        st.dataframe(load_csv("validation_summary.csv"), hide_index=True, width="stretch")
        section("Method comparison (held-out test points)")
        st.dataframe(load_csv("method_comparison.csv"), hide_index=True, width="stretch")
    with b:
        show_img("fig_validation_confusion.png")
    section("Validation table · manually checked points")
    st.dataframe(load_csv("validation_table.csv"), hide_index=True, width="stretch", height=320)

with t5:
    section("Error-analysis cases")
    st.dataframe(load_csv("error_analysis.csv"), hide_index=True, width="stretch", height=380)
    show_img("fig_error_causes.png")
    with st.expander("Image gallery of error cases"):
        for i in (1, 2, 3):
            show_img(f"fig_error_cases_{i}.png")

with t6:
    st.markdown(f"""
<div class='gg-card'><h4>Workflow</h4>
<span style='font-size:14px;color:#334155;line-height:1.7'>
AOI selection → Sentinel-2 Feb–Mar median composites ({Y0}, {Y1}) with Cloud Score+ masking → NDVI &amp; NDBI →
manually labelled training samples → rule baseline vs Random Forest → land-cover maps →
change detection (Vegetation → Built-up) → area statistics &amp; 1 km hotspots →
blind validation ({val[f'Land cover {Y1}']['Points checked']} points) → error analysis.</span></div>
<div class='gg-card'><h4>Classes</h4>
<span style='font-size:14px;color:#334155'>0 Vegetation / Agriculture · 1 Built-up / Urban · 2 Other (bare land, water, mixed)</span></div>
<div class='gg-card'><h4>Limitations</h4>
<span style='font-size:14px;color:#334155;line-height:1.7'>10 m pixels mix buildings, roads and fields; graded plots and dry soil
are confused with built-up; fallow fields lower NDVI; the high-resolution reference imagery is newer than the {Y1}
composite. Results are estimates and do not refer to any specific development.</span></div>
""", unsafe_allow_html=True)

st.markdown("<div class='gg-foot'>Data: Copernicus Sentinel-2 SR Harmonized · Google Cloud Score+ · Esri World Imagery · "
            "OpenStreetMap. Built for AIRI Team PITB — AI Internship Task 3.</div>", unsafe_allow_html=True)
