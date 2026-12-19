# Methodology and limitations

## Data sources
- [Sentinel-2 surface reflectance](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED): spectral bands, NDVI and NDMI; historical June–September composites for 2017, 2020, 2023 and 2025 (427 scenes).
- [ESA WorldCover 2021](https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200): land cover and mapped permanent water.
- [Global Mangrove Watch](https://www.globalmangrovewatch.org/): reference comparison, not independent field truth.
- [ERA5-Land monthly aggregates](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR): seasonal air temperature, precipitation and evaporation.
- [Copernicus Marine](https://data.marine.copernicus.eu/): `cmems_mod_glo_phy_my_0.083deg_P1M-m`, surface-layer sea temperature and salinity; regional seasonal averages, not soil salinity.
- [SRTM](https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003): elevation and slope.

## Detection and historical monitoring
20 reviewed samples (12 mangrove, 5 non-mangrove, 3 uncertain). Random Forest: 200 trees, 17 retained samples, 12 training and 5 test samples. Perfect test classification on five samples is not evidence of regional accuracy. The filtered 2023 estimate was 817.10 ha; the historical workflow produced 1658.94 ha for the same year, highlighting preprocessing sensitivity. Do not interpret the historical series as confirmed forest loss. Reference masks and their years also need further review.

## Spatial model
30 m grid, EPSG:32637. Approximate rectangular study extent: 41.3833–42.3667 E, 16.4000–17.1167 N. Eligible land: elevation 0–10 m, slope at most 10 degrees, distance to mapped water at most 1000 m. Scores are clipped to [0,1]: 1-elevation/10, 1-slope/10, 1-distance/1000. Baseline score is 100 times their weighted sum (0.4, 0.2, 0.4). Classes: below 40 low; 40 to below 60 moderate; 60 to below 80 high; 80 and above very high. These are assumed thresholds, not measured ecological tolerances.

## Environmental scenario engine
2025 seasonal baseline: sea temperature 31.985 °C, sea salinity 36.820, rainfall 120.552 mm, evaporation 241.979 mm. Stress = m × (0.06 × warming + 0.04 × salinity increase + 0.20 × rainfall reduction fraction + 0.15 × evaporation increase fraction). Factor = exp(-stress). New score = baseline score × factor. The combined scenario has stress 0.29 at m=1. The eligible mask remains fixed. Stress is uniform across space; this is not a time-dependent growth model. Sensitivity multipliers 0.5–1.5 are assumptions, not confidence intervals.

## Verification
Original Earth Engine and exported raster calculations were compared; nine aligned rasters and four scenario masks passed the original checks. The offline script repeats the numerical comparison without requiring a dashboard. Scientific calibration and independent ecological validation remain future work. No field survey was conducted or required for the educational prototype.
