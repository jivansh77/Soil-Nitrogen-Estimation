#!/usr/bin/env python3
"""Run the zone-stratified pipeline on the public synthetic sample.

Paper metrics (R² = 0.65 High zone, 0.43 district-wide) were computed on the
private 1,702-sample ground-truth set and will not be reproduced here.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "sample" / "sample_soil_n.csv"
sys.path.insert(0, str(ROOT / "src"))

from soil_n.evaluate import five_fold_cv, zone_stratified_cv  # noqa: E402
from soil_n.features import FEATURES, TARGET  # noqa: E402
from soil_n.models import paper_models  # noqa: E402
from soil_n.spatial import morans_i  # noqa: E402
from soil_n.synthetic import write_sample  # noqa: E402
from soil_n.zones import assign_zone  # noqa: E402


def load_table(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "Zone" not in df.columns:
        df["Zone"] = df["Tehsil"].map(assign_zone)
    return df


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        help="CSV with paper feature columns. Default: synthetic sample.",
    )
    parser.add_argument("--compare-models", action="store_true")
    args = parser.parse_args()

    input_path = args.input
    if input_path is None:
        input_path = DEFAULT_INPUT
        if not input_path.exists():
            write_sample(input_path)
            print(f"Wrote synthetic sample → {input_path}")
    elif not input_path.is_file():
        parser.error(f"--input must point to an existing CSV file: {input_path}")

    is_bundled_sample = input_path.resolve() == DEFAULT_INPUT.resolve()
    df = load_table(input_path)
    print(f"Samples: {len(df)}  tehsils: {df['Tehsil'].nunique()}  zones: {sorted(df['Zone'].unique())}")
    print(f"Features ({len(FEATURES)}): {', '.join(FEATURES)}")
    print(f"Target: {TARGET}")

    print("\nOC–N Pearson r by tehsil")
    for tehsil, part in df.groupby("Tehsil"):
        r = part["OC_pct"].corr(part[TARGET])
        print(f"  {tehsil:<14}  zone={part['Zone'].iloc[0]:<10}  r={r:6.3f}  n={len(part)}")

    district = five_fold_cv(df)
    print("\nDistrict-wide Random Forest (5-fold CV)")
    print(f"  R²={district['r2']:.3f}  MAE={district['mae']:.1f}  RMSE={district['rmse']:.1f}")

    zone_tbl = zone_stratified_cv(df)
    print("\nZone-stratified Random Forest (5-fold CV)")
    print(zone_tbl.to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    if {"lat", "lon"}.issubset(df.columns):
        coords = df[["lat", "lon"]].to_numpy()
        I_meas = morans_i(coords, df[TARGET].to_numpy())
        I_pred = morans_i(coords, district["oof_pred"])
        print("\nMoran's I (k=8 neighbours)")
        print(f"  measured N:   I={I_meas['I']:.3f}  p={I_meas['p']:.4f}")
        print(f"  OOF predicted: I={I_pred['I']:.3f}  p={I_pred['p']:.4f}")

    if args.compare_models:
        print("\nDistrict-wide 5-fold CV — installed models")
        print(f"  {'model':<18} {'R²':>7} {'MAE':>8}")
        for name, model in paper_models().items():
            s = five_fold_cv(df, model=model)
            print(f"  {name:<18} {s['r2']:7.3f} {s['mae']:8.1f}")

    print(
        "\nNote: cite the IEEE InGARSS 2026 paper if you use this method. "
        "Private ground-truth is not in the repo."
    )
    if is_bundled_sample:
        print("The bundled demo table is synthetic.")


if __name__ == "__main__":
    main()
