"""Feature list matching the camera-ready paper (15 soil/climate + 2 terrain)."""

FEATURES: list[str] = [
    "pH",
    "EC_dSm",
    "CaCO3_pct",
    "OC_pct",
    "S_mg_kg",
    "Zn_mg_kg",
    "Fe_mg_kg",
    "Mn_mg_kg",
    "Cu_mg_kg",
    "Ca_cmol_kg",
    "Mg_cmol_kg",
    "Na_cmol_kg",
    "P_mg_kg",
    "K_mg_kg",
    "Rainfall_mm",
    "Elevation_m",
    "Slope_deg",
]

TARGET = "N_kg_ha"
