"""Tehsil → agro-climatic zone map used in the Kolhapur case study.

Zones combine Pearson r(OC, N) with land-use context (paper Section II).
Gadhinglaj and Shahuwadi were excluded in the study (no ground-truth samples).
"""

from __future__ import annotations

ZONE_BY_TEHSIL: dict[str, str] = {
    "Bhudargad": "High",
    "Ajra": "High",
    "Radhanagari": "High",
    "Kagal": "Medium",
    "Karveer": "Medium",
    "Panhala": "Medium",
    "Hatkanangale": "Low",
    "Chandgad": "Low",
    "Shirol": "Inverted",
    "Gaganbawda": "Forest",
}

# Indicative tehsil rainfall (mm) used as a climate covariate / zone check.
RAINFALL_BY_TEHSIL: dict[str, float] = {
    "Gaganbawda": 3500,
    "Radhanagari": 3000,
    "Ajra": 2800,
    "Chandgad": 2600,
    "Bhudargad": 2500,
    "Panhala": 1500,
    "Karveer": 1300,
    "Kagal": 1200,
    "Hatkanangale": 900,
    "Shirol": 750,
}


def assign_zone(tehsil: str) -> str:
    """Map a tehsil name to one of High / Medium / Low / Inverted / Forest."""
    if tehsil not in ZONE_BY_TEHSIL:
        raise KeyError(f"Unknown tehsil {tehsil!r}. Known: {sorted(ZONE_BY_TEHSIL)}")
    return ZONE_BY_TEHSIL[tehsil]


def confidence_label(zone: str, zone_r2: float) -> str:
    """Paper confidence flags from zone-level model skill (not per-sample)."""
    if zone in {"High", "Medium"} and zone_r2 > 0.4:
        return "High/Medium"
    if zone == "Low":
        return "Low"
    return "Low (distributional)"
