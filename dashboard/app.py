
import streamlit as st
import numpy as np
import pandas as pd
import rasterio
import plotly.express as px
import folium
import json

from pathlib import Path
from rasterio.warp import (
    calculate_default_transform,
    reproject,
    Resampling
)
from rasterio.transform import array_bounds
from streamlit_folium import st_folium

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Mangrove Intelligence",
    page_icon="🌿",
    layout="wide"
)

ROOT = Path(__file__).resolve().parent.parent

OUTPUT = ROOT / "outputs" / "farasan_v1"
RASTERS = ROOT / "data" / "rasters" / "farasan_v1"

COLORS = [
    "#c0392b",
    "#f1c40f",
    "#8bc34a",
    "#176b3a"
]

LABELS = [
    "Low",
    "Moderate",
    "High",
    "Very High"
]

# ==========================================
# DATA LOADING
# ==========================================

@st.cache_data
def load_table(filename):
    return pd.read_csv(OUTPUT / filename)

@st.cache_data
def load_config(filename):
    with open(OUTPUT / filename) as f:
        return json.load(f)

@st.cache_data
def load_raster(name):

    with rasterio.open(
        RASTERS / f"{name}.tif"
    ) as src:

        data = src.read(1, masked=True)
        data = data.astype("float32").filled(np.nan)

        return (
            data,
            src.transform,
            str(src.crs)
        )

environment = load_table(
    "integrated_environmental_full.csv"
)

historical = load_table(
    "historical_mangrove_area.csv"
)

scenarios = load_table(
    "environmental_simulation.csv"
)

sensitivity = load_table(
    "sensitivity_analysis.csv"
)

config = load_config(
    "simulation_config.json"
)

base, transform, crs = load_raster(
    "baseline_suitability"
)

valid = np.isfinite(base)

PIXEL_AREA_HA = abs(
    transform.a * transform.e
    - transform.b * transform.d
) / 10000

BASE_HIGH = float(
    np.count_nonzero(valid & (base >= 60))
    * PIXEL_AREA_HA
)

baseline = environment.loc[
    environment["Year"] == 2025
].iloc[0]

# ==========================================
# SIMULATION ENGINE
# ==========================================

def calculate_areas(image):

    mask = np.isfinite(image)

    conditions = [
        mask & (image < 40),
        mask & (image >= 40) & (image < 60),
        mask & (image >= 60) & (image < 80),
        mask & (image >= 80)
    ]

    return pd.DataFrame({
        "Class": LABELS,
        "Area_ha": [
            np.count_nonzero(c) * PIXEL_AREA_HA
            for c in conditions
        ]
    })

def simulate(
    warming,
    salinity,
    rain_reduction,
    evap_increase,
    multiplier
):

    k = config["Sensitivity"]

    stress = multiplier * (
        k["Temperature"] * warming
        + k["Salinity"] * salinity
        + k["Rainfall"] * rain_reduction / 100
        + k["Evaporation"] * evap_increase / 100
    )

    factor = np.exp(-stress)

    result = np.clip(
        base * factor,
        0,
        100
    )

    return result, float(factor)

# ==========================================
# GEOGRAPHIC MAP
# ==========================================

@st.cache_data
def geographic_base():

    height, width = base.shape

    bounds = array_bounds(
        height, width, transform
    )

    dst_transform, w, h = (
        calculate_default_transform(
            crs,
            "EPSG:4326",
            width,
            height,
            *bounds
        )
    )

    dst = np.full(
        (h, w),
        np.nan,
        dtype=np.float32
    )

    reproject(
        source=base,
        destination=dst,
        src_transform=transform,
        src_crs=crs,
        src_nodata=np.nan,
        dst_transform=dst_transform,
        dst_crs="EPSG:4326",
        dst_nodata=np.nan,
        resampling=Resampling.nearest
    )

    west, south, east, north = array_bounds(
        h, w, dst_transform
    )

    return dst, [[south, west], [north, east]]

def show_map(factor=1.0):

    geo_base, bounds = geographic_base()

    image = geo_base * factor

    rgba = np.zeros(
        (*image.shape, 4),
        dtype=np.uint8
    )

    palette = [
        (192, 57, 43, 220),
        (241, 196, 15, 220),
        (139, 195, 74, 220),
        (23, 107, 58, 220)
    ]

    mask = np.isfinite(image)

    conditions = [
        mask & (image < 40),
        mask & (image >= 40) & (image < 60),
        mask & (image >= 60) & (image < 80),
        mask & (image >= 80)
    ]

    for condition, color in zip(
        conditions, palette
    ):
        rgba[condition] = color

    m = folium.Map(
        location=[16.76, 41.87],
        zoom_start=10,
        tiles="OpenStreetMap"
    )

    folium.TileLayer(
        tiles=(
            "https://server.arcgisonline.com/"
            "ArcGIS/rest/services/World_Imagery/"
            "MapServer/tile/{z}/{y}/{x}"
        ),
        attr="Esri World Imagery",
        name="Satellite"
    ).add_to(m)

    folium.raster_layers.ImageOverlay(
        image=rgba,
        bounds=bounds,
        name="Suitability",
        opacity=0.85,
        mercator_project=True
    ).add_to(m)

    folium.LayerControl().add_to(m)

    st_folium(
        m,
        height=550,
        use_container_width=True,
        returned_objects=[]
    )

    st.markdown(
        "🔴 Low | 🟡 Moderate | "
        "🟢 High | 🌲 Very High"
    )

def area_chart(df):

    fig = px.bar(
        df,
        x="Class",
        y="Area_ha",
        color="Class",
        color_discrete_sequence=COLORS
    )

    fig.update_layout(
        showlegend=False,
        yaxis_title="Area (ha)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================
# NAVIGATION
# ==========================================

st.sidebar.title("🌿 Mangrove Intelligence")

st.sidebar.caption(
    "Farasan Islands | Saudi Arabia"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Historical Monitoring",
        "Environmental Analysis",
        "Spatial Suitability",
        "Simulation Lab"
    ]
)

st.sidebar.divider()

st.sidebar.warning(
    "Educational prototype. "
    "Not a calibrated ecological forecast."
)

# ==========================================
# OVERVIEW
# ==========================================

if page == "Overview":

    st.title("Mangrove Intelligence System")

    st.caption(
        "Environmental Monitoring & "
        "Spatial Simulation | V1.0"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Eligible area",
        f"{valid.sum()*PIXEL_AREA_HA/100:,.2f} km²"
    )

    c2.metric(
        "High suitability",
        f"{BASE_HIGH/100:,.2f} km²"
    )

    c3.metric("Spatial grid", "30 m")

    c4.metric("Tested scenarios", len(scenarios))

    st.subheader("Environmental baseline — 2025")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Sea temperature",
        f"{baseline.Sea_Temperature_C:.2f} °C"
    )

    c2.metric(
        "Sea salinity",
        f"{baseline.Sea_Salinity:.3f}"
    )

    c3.metric(
        "Seasonal rainfall",
        f"{baseline.Rainfall_mm:.2f} mm"
    )

    st.subheader("Scenario comparison")

    st.plotly_chart(
        px.bar(
            scenarios,
            x="Scenario",
            y="High_Total_ha",
            color="Scenario"
        ),
        use_container_width=True
    )

    st.subheader("Study area suitability")

    show_map()

# ==========================================
# HISTORICAL MONITORING
# ==========================================

elif page == "Historical Monitoring":

    st.title("Historical Mangrove Monitoring")

    st.warning(
        "Experimental classifications. "
        "Historical changes are not independently "
        "validated and may reflect preprocessing "
        "or classification differences."
    )

    st.plotly_chart(
        px.line(
            historical,
            x="Year",
            y="Mangrove_ha",
            markers=True,
            title="Estimated mangrove area"
        ),
        use_container_width=True
    )

    st.dataframe(
        historical,
        use_container_width=True
    )

    st.download_button(
        "Download historical data",
        historical.to_csv(index=False),
        "historical_mangrove.csv",
        "text/csv"
    )

# ==========================================
# ENVIRONMENTAL ANALYSIS
# ==========================================

elif page == "Environmental Analysis":

    st.title("Environmental Analysis")

    variable = st.selectbox(
        "Environmental variable",
        [
            "Temperature_C",
            "Rainfall_mm",
            "Evaporation_mm",
            "Sea_Temperature_C",
            "Sea_Salinity"
        ]
    )

    st.plotly_chart(
        px.line(
            environment,
            x="Year",
            y=variable,
            markers=True
        ),
        use_container_width=True
    )

    st.dataframe(
        environment,
        use_container_width=True
    )

    st.subheader("Terrain statistics")

    st.dataframe(
        load_table("terrain_statistics.csv"),
        use_container_width=True
    )

    st.subheader("Distance to water")

    st.plotly_chart(
        px.bar(
            load_table(
                "distance_to_water_statistics.csv"
            ),
            x="Distance_Range",
            y="Area_ha"
        ),
        use_container_width=True
    )

    st.caption(
        "Climate and marine observations represent "
        "June–September seasonal conditions."
    )

# ==========================================
# SPATIAL SUITABILITY
# ==========================================

elif page == "Spatial Suitability":

    st.title("Spatial Suitability")

    st.caption(
        "Elevation 40% | Slope 20% | "
        "Distance to water 40%"
    )

    show_map()

    df = calculate_areas(base)

    area_chart(df)

    st.dataframe(
        df,
        use_container_width=True
    )

    st.info(
        "Suitability is an experimental index, "
        "not confirmed mangrove presence or "
        "available restoration land."
    )

# ==========================================
# SIMULATION LAB
# ==========================================

elif page == "Simulation Lab":

    st.title("Environmental Simulation Lab")

    preset = st.selectbox(
        "Scenario preset",
        [
            "Custom",
            "Baseline",
            "Warming",
            "Salinity",
            "Climate",
            "Combined"
        ]
    )

    presets = {
        "Custom": (0., 0., 0, 0),
        "Baseline": (0., 0., 0, 0),
        "Warming": (2., 0., 0, 0),
        "Salinity": (0., 2., 0, 0),
        "Climate": (0., 0., 30, 20),
        "Combined": (2., 2., 30, 20)
    }

    p = presets[preset]

    left, right = st.columns([1, 2])

    with left:

        st.subheader("Scenario parameters")

        warming = st.slider(
            "Sea warming (°C)",
            0., 5., p[0], 0.5,
            key=f"warming_{preset}"
        )

        salinity = st.slider(
            "Salinity increase",
            0., 5., p[1], 0.5,
            key=f"salinity_{preset}"
        )

        rain = st.slider(
            "Rainfall reduction (%)",
            0, 80, p[2], 5,
            key=f"rain_{preset}"
        )

        evap = st.slider(
            "Evaporation increase (%)",
            0, 100, p[3], 5,
            key=f"evap_{preset}"
        )

        multiplier = st.slider(
            "Sensitivity multiplier",
            0.5, 1.5, 1.0, 0.05
        )

        st.caption(
            "Sensitivity coefficients are "
            "experimental assumptions."
        )

    result, factor = simulate(
        warming,
        salinity,
        rain,
        evap,
        multiplier
    )

    df = calculate_areas(result)

    high = float(
        df.loc[
            df["Class"].isin(
                ["High", "Very High"]
            ),
            "Area_ha"
        ].sum()
    )

    change = (
        (high - BASE_HIGH)
        / BASE_HIGH * 100
    )

    with right:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "High suitability",
            f"{high/100:,.2f} km²"
        )

        c2.metric(
            "Area change",
            f"{change:.2f}%"
        )

        c3.metric(
            "Environmental factor",
            f"{factor:.4f}"
        )

        show_map(factor)

    st.subheader("Simulated environmental conditions")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Sea temperature",
        f"{baseline.Sea_Temperature_C+warming:.2f} °C"
    )

    c2.metric(
        "Sea salinity",
        f"{baseline.Sea_Salinity+salinity:.2f}"
    )

    c3.metric(
        "Rainfall",
        f"{baseline.Rainfall_mm*(1-rain/100):.2f} mm"
    )

    c4.metric(
        "Evaporation",
        f"{baseline.Evaporation_mm*(1+evap/100):.2f} mm"
    )

    area_chart(df)

    st.subheader("Sensitivity analysis")

    st.plotly_chart(
        px.line(
            sensitivity,
            x="Multiplier",
            y="High_Total_ha",
            markers=True,
            title="Combined stress sensitivity"
        ),
        use_container_width=True
    )

    st.caption(
        "The sensitivity chart shows the "
        "previously tested combined scenario."
    )

    report = df.copy()

    report["Warming_C"] = warming
    report["Salinity_Increase"] = salinity
    report["Rainfall_Reduction_pct"] = rain
    report["Evaporation_Increase_pct"] = evap
    report["Sensitivity"] = multiplier
    report["Environmental_Factor"] = factor

    st.download_button(
        "Download simulation results",
        report.to_csv(index=False),
        "custom_simulation.csv",
        "text/csv"
    )

    st.warning(
        "Changes in suitability do not represent "
        "predicted tree mortality or forest loss."
    )
