# Mangrove Intelligence System

**Environmental monitoring and spatial scenario simulation | Farasan Islands, Saudi Arabia | V1.0**

Mangroves are salt-tolerant coastal trees that support marine habitats and shoreline protection. This educational project explores where mangroves may occur, where terrain is potentially suitable, and how assumed environmental stress changes spatial suitability.

## From computation to interactive simulation

The simulation was built and tested in Google Colab **before** the Streamlit dashboard. Python and Google Earth Engine produced numerical results, tables, spatial rasters and sensitivity experiments. The dashboard subsequently made the same mathematical model interactive: changing inputs recalculates pixel scores, areas and maps, rather than merely displaying saved results. Historical monitoring and preset comparison charts use saved tables.

```mermaid
flowchart TD
 A[Satellite and environmental data] --> B[Preprocessing and experimental Random Forest]
 A --> C[Terrain suitability grid]
 C --> D[Computational scenario engine]
 D --> E[Tables, maps and sensitivity tests]
 E --> F[Raster verification]
 F --> G[Interactive Streamlit dashboard]
```

## Results before the dashboard

![Original Colab scenario chart](images/colab_scenarios.png)

| Scenario | High + very high suitability (km², Earth Engine) | Change |
|---|---:|---:|
| Baseline | 141.96 | 0% |
| Sea warming +2 °C | 104.21 | -26.59% |
| Sea salinity +2 | 117.13 | -17.49% |
| Rainfall -30%, evaporation +20% | 113.95 | -19.73% |
| Combined | 47.29 | -66.69% |

The combined scenario multiplies every eligible pixel's score by 0.7483. Pixels crossing below 60 leave the high-suitability category. This is not a prediction of tree mortality or loss of existing forest.

![Original Colab sensitivity chart](images/colab_sensitivity.png)

The local raster baseline is 142.23 km²; the combined scenario yields about 47.38 km², and a 1.5 stress multiplier yields about 9.09 km². The baseline area differs from Earth Engine by 0.1902% due to area calculation methods. Exported scenario scores agree with the numerical model within 0.000008.

## Run locally

From the repository root, using Python 3.11 or 3.12:

```bash
python -m pip install -r requirements.txt
python verify_simulation.py
streamlit run dashboard/app.py
```

No Earth Engine or Copernicus credentials are required to run the exported-data dashboard. Online basemap tiles require internet access.

## Deploy

After reviewing data redistribution permissions, upload the extracted repository files to GitHub. In [Streamlit Community Cloud](https://share.streamlit.io/), select the repository, its default branch, and `dashboard/app.py` as the entry point. A hosted URL can be added here after successful deployment.

## Repository guide

- `notebooks/development_archive.ipynb`: original exploratory code, with outputs and personal cloud identifiers removed; not a clean Run All pipeline. Requires original external data, credentials and Colab state for full reproduction.
- `dashboard/`: interactive application and dependencies.
- `data/rasters/farasan_v1/`: nine exported spatial layers.
- `outputs/farasan_v1/`: original numerical tables and configuration.
- `models/farasan_v1/`: experimental classifier and metadata; not required by dashboard.
- `verify_simulation.py`: independent offline numerical check of the exported scenarios.
- `docs/`: methodology, Arabic summary, verification and publication notes.

## Scientific scope

Real satellite and environmental products are used, but suitability weights and stress coefficients are assumed, not ecologically calibrated. The study extent is approximate; historical classifications are not reliable estimates of actual forest change. Suitability is not confirmed presence or restoration availability. Fieldwork is outside this educational project's scope. See [methodology](docs/methodology.md) and [publication notes](docs/publication.md).

[الشرح بالعربية](docs/README_AR.md)
