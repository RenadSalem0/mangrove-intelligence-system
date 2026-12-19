"""Offline numerical verification using the exported rasters, without Streamlit."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import rasterio
ROOT = Path(__file__).resolve().parent
R = ROOT / 'data/rasters/farasan_v1'
O = ROOT / 'outputs/farasan_v1'
with rasterio.open(R / 'baseline_suitability.tif') as src:
    base = src.read(1, masked=True).astype('float32').filled(np.nan)
    grid = (src.crs, src.transform, src.shape)
    pixel_ha = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d) / 10000
valid = np.isfinite(base)
config = json.loads((O / 'simulation_config.json').read_text())
k = config['Sensitivity']
rows = []
for name, p in config['Scenarios'].items():
    factor = np.exp(-(k['Temperature']*p['dSST'] + k['Salinity']*p['dSalinity'] + k['Rainfall']*max(0,-p['Rainfall_pct'])/100 + k['Evaporation']*p['Evaporation_pct']/100))
    result = base * factor
    if name != 'S0_Baseline':
        with rasterio.open(R / ('scenario_'+name.split('_')[1].lower()+'.tif')) as src:
            assert (src.crs, src.transform, src.shape) == grid
            saved = src.read(1, masked=True).astype('float32').filled(np.nan)
        assert np.array_equal(np.isfinite(saved), valid)
        assert np.nanmax(np.abs(saved-result)) < 1e-4
    rows.append({'Scenario':name,'Factor':factor,'High_km2':np.count_nonzero(result>=60)*pixel_ha/100})
df = pd.DataFrame(rows)
df['Change_pct'] = (df.High_km2 / df.High_km2.iloc[0]-1)*100
print(df.to_string(index=False))
print('PASS: scenario grids, masks and numerical values.')
