# Data

Ground-truth soil records used in the paper are **not public** (private research / field-campaign data, including GPS locations).

| Path | What it is |
|---|---|
| `sample/sample_soil_n.csv` | **Synthetic** table with the same columns as the paper pipeline. Safe to share. Numbers will **not** match Table results in the IEEE paper. |

## Columns (paper feature set)

**Target:** `N_kg_ha` — available nitrogen (kg ha⁻¹), Subbiah–Asija analogue in the real study.

**15 soil + climate inputs:** `pH`, `EC_dSm`, `CaCO3_pct`, `OC_pct`, `S_mg_kg`, `Zn_mg_kg`, `Fe_mg_kg`, `Mn_mg_kg`, `Cu_mg_kg`, `Ca_cmol_kg`, `Mg_cmol_kg`, `Na_cmol_kg`, `P_mg_kg`, `K_mg_kg`, `Rainfall_mm`

**2 terrain inputs (SRTM in the paper):** `Elevation_m`, `Slope_deg`

**Spatial helpers for the demo only:** `Tehsil`, `lat`, `lon`  
Coordinates in the sample file are **random points inside the district bounding box**, not farm locations.

To run on your own table, match these column names and keep GPS/PII out of git (`data/private/` is gitignored).
