"""Regression models compared in the paper.

Random Forest hyperparameters match the paper (n=400, max_depth=10,
min_samples_leaf=3). XGBoost / LightGBM / CatBoost are included when the
optional packages are installed; otherwise the demo still runs the sklearn set.
"""

from __future__ import annotations

from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR


def random_forest() -> RandomForestRegressor:
    return RandomForestRegressor(
        n_estimators=400,
        max_depth=10,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1,
    )


def paper_models() -> dict:
    models = {
        "LinearRegression": LinearRegression(),
        "Ridge": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", Ridge(alpha=10.0)),
            ]
        ),
        "SVR": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", SVR(C=100.0, kernel="rbf", gamma="scale")),
            ]
        ),
        "GradientBoosting": GradientBoostingRegressor(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            random_state=42,
        ),
        "RandomForest": random_forest(),
    }

    try:
        from xgboost import XGBRegressor

        models["XGBoost"] = XGBRegressor(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            random_state=42,
            n_jobs=-1,
            verbosity=0,
        )
    except ImportError:
        pass

    try:
        from lightgbm import LGBMRegressor

        models["LightGBM"] = LGBMRegressor(random_state=42, verbose=-1)
    except ImportError:
        pass

    try:
        from catboost import CatBoostRegressor

        models["CatBoost"] = CatBoostRegressor(verbose=0, random_state=42)
    except ImportError:
        pass

    return models
