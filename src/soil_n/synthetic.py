"""Synthetic soil table with paper-like columns and zone-dependent OC–N coupling.

This is *not* an anonymised slice of the private dataset. Coordinates are random
draws inside the Kolhapur district bounding box.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .features import FEATURES, TARGET
from .zones import RAINFALL_BY_TEHSIL, ZONE_BY_TEHSIL

# District bounding box from the paper (not sample GPS).
LAT_RANGE = (15.72, 17.17)
LON_RANGE = (73.67, 74.70)

# Approximate OC–N Pearson r by zone, matching the paper's qualitative pattern.
ZONE_R = {
    "High": 0.90,
    "Medium": 0.55,
    "Low": 0.25,
    "Inverted": -0.15,
    "Forest": 0.02,
}

TEHSIL_N = {
    "Bhudargad": 50,
    "Ajra": 40,
    "Radhanagari": 45,
    "Kagal": 40,
    "Karveer": 40,
    "Panhala": 35,
    "Hatkanangale": 40,
    "Chandgad": 35,
    "Shirol": 50,
    "Gaganbawda": 25,
}


def generate_sample(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for tehsil, n in TEHSIL_N.items():
        zone = ZONE_BY_TEHSIL[tehsil]
        r = ZONE_R[zone]
        oc = rng.normal(0.85 if zone != "Inverted" else 0.70, 0.22, n).clip(0.2, 1.8)
        # Build N with prescribed correlation to OC, then scale to kg/ha-like range.
        noise = rng.normal(0, 1, n)
        z_oc = (oc - oc.mean()) / (oc.std() + 1e-6)
        n_latent = r * z_oc + np.sqrt(max(1e-6, 1 - r**2)) * noise
        n_kg = 277 + 55 * n_latent
        n_kg = n_kg + (20 if zone == "High" else 0)
        n_kg = np.clip(n_kg, 111, 580)

        elev = rng.normal(650 if zone in {"High", "Forest"} else 540, 80, n).clip(450, 900)
        slope = rng.exponential(4.0, n).clip(0.2, 25)
        ph = rng.normal(7.2 if zone == "Inverted" else 6.6, 0.45, n).clip(5.0, 8.5)

        part = pd.DataFrame(
            {
                "Tehsil": tehsil,
                "Zone": zone,
                "lat": rng.uniform(*LAT_RANGE, n),
                "lon": rng.uniform(*LON_RANGE, n),
                "pH": ph,
                "EC_dSm": rng.lognormal(-1.6, 0.5, n).clip(0.05, 2.0),
                "CaCO3_pct": rng.exponential(2.5, n).clip(0.1, 12),
                "OC_pct": oc,
                "S_mg_kg": rng.lognormal(2.4, 0.5, n).clip(2, 80),
                "Zn_mg_kg": rng.lognormal(0.1, 0.4, n).clip(0.2, 4),
                "Fe_mg_kg": rng.lognormal(2.0, 0.4, n).clip(2, 40),
                "Mn_mg_kg": rng.lognormal(2.1, 0.4, n).clip(2, 40),
                "Cu_mg_kg": rng.lognormal(0.3, 0.4, n).clip(0.2, 6),
                "Ca_cmol_kg": rng.normal(18, 5, n).clip(4, 40),
                "Mg_cmol_kg": rng.normal(6, 2, n).clip(1, 15),
                "Na_cmol_kg": rng.exponential(0.6, n).clip(0.1, 5),
                "P_mg_kg": rng.lognormal(2.8, 0.45, n).clip(3, 80),
                "K_mg_kg": rng.lognormal(5.3, 0.35, n).clip(50, 800),
                "Rainfall_mm": RAINFALL_BY_TEHSIL[tehsil] + rng.normal(0, 40, n),
                "Elevation_m": elev,
                "Slope_deg": slope,
                TARGET: n_kg,
            }
        )
        rows.append(part)

    df = pd.concat(rows, ignore_index=True)
    # Tiny missingness so the imputer path is exercised.
    for col in ["S_mg_kg", "Zn_mg_kg"]:
        mask = rng.random(len(df)) < 0.03
        df.loc[mask, col] = np.nan
    return df[ ["Tehsil", "Zone", "lat", "lon", *FEATURES, TARGET] ]


def write_sample(path: str | Path, seed: int = 42) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    generate_sample(seed=seed).to_csv(path, index=False)
    return path
