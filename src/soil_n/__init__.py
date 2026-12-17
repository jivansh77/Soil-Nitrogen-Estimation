"""Zone-stratified soil available-N estimation (code companion to InGARSS 2026)."""

from .zones import ZONE_BY_TEHSIL, assign_zone, confidence_label
from .features import FEATURES, TARGET
from .models import paper_models, random_forest
from .evaluate import five_fold_cv, zone_stratified_cv
from .spatial import morans_i

__all__ = [
    "ZONE_BY_TEHSIL",
    "assign_zone",
    "confidence_label",
    "FEATURES",
    "TARGET",
    "paper_models",
    "random_forest",
    "five_fold_cv",
    "zone_stratified_cv",
    "morans_i",
]
