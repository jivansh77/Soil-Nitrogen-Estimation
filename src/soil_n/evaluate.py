"""5-fold CV (district-wide) and zone-stratified CV as in the paper."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold

from .features import FEATURES, TARGET
from .models import random_forest
from .zones import confidence_label


def _xy(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    missing = [c for c in FEATURES + [TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    X = df[FEATURES].to_numpy(dtype=float)
    y = df[TARGET].to_numpy(dtype=float)
    return X, y


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    return {
        "r2": float(r2_score(y_true, y_pred)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
    }


def five_fold_cv(df: pd.DataFrame, model=None, n_splits: int = 5, seed: int = 42) -> dict:
    """Out-of-fold predictions with training-fold median imputation."""
    if model is None:
        model = random_forest()
    X, y = _xy(df)
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
    oof = np.full(len(y), np.nan)
    fold_scores = []

    for train_idx, test_idx in kf.split(X):
        imputer = SimpleImputer(strategy="median")
        X_train = imputer.fit_transform(X[train_idx])
        X_test = imputer.transform(X[test_idx])
        model.fit(X_train, y[train_idx])
        pred = model.predict(X_test)
        oof[test_idx] = pred
        fold_scores.append(_metrics(y[test_idx], pred))

    overall = _metrics(y, oof)
    overall["fold_scores"] = fold_scores
    overall["oof_pred"] = oof
    return overall


def zone_stratified_cv(df: pd.DataFrame, zone_col: str = "Zone") -> pd.DataFrame:
    """Fit a separate Random Forest inside each zone; report 5-fold R² and a confidence flag."""
    if zone_col not in df.columns:
        raise ValueError(f"{zone_col} column required")

    rows = []
    for zone, part in df.groupby(zone_col):
        if len(part) < 15:
            rows.append(
                {
                    "Zone": zone,
                    "n": len(part),
                    "r2": np.nan,
                    "mae": np.nan,
                    "rmse": np.nan,
                    "confidence": "Low (distributional)",
                }
            )
            continue
        scores = five_fold_cv(part)
        r2 = scores["r2"]
        rows.append(
            {
                "Zone": zone,
                "n": len(part),
                "r2": r2,
                "mae": scores["mae"],
                "rmse": scores["rmse"],
                "confidence": confidence_label(str(zone), r2),
            }
        )
    return pd.DataFrame(rows).sort_values("r2", ascending=False).reset_index(drop=True)
