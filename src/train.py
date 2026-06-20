"""Pipeline de entrenamiento — baseline XGBoost sobre features distritales.

Uso:
    python src/train.py \\
        --features data/processed/lima_2018_features.parquet \\
        --output results/metrics/xgboost.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.models.baseline_xgboost import spatial_cv_metrics


FEATURE_COLS = [
    "B2_mean", "B3_mean", "B4_mean", "B8_mean", "B11_mean", "B12_mean",
    "B2_std", "B3_std", "B4_std", "B8_std", "B11_std", "B12_std",
    "ndvi_mean", "ndbi_mean",
    "poblacion_2017",
]


def main(features_path: str, output_path: str, k: int = 5) -> None:
    df = pd.read_parquet(features_path)
    df = df.dropna(subset=["pobreza_total_pct"])

    available = [c for c in FEATURE_COLS if c in df.columns]
    if len(available) < 6:
        raise RuntimeError(
            f"Pocos features disponibles ({available}). Verificá que make_tiles.py corrió OK."
        )

    X = df[available].fillna(df[available].median())
    y_continuous = df["pobreza_total_pct"]
    y_binary = (y_continuous > 20).astype(int)
    groups = df["ubigeo"]

    print(f"Entrenando con {len(df)} distritos, {len(available)} features, {k} folds…")
    metrics = spatial_cv_metrics(X, y_continuous, y_binary, groups, k=k)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    metrics["features"] = available
    metrics["n_districts"] = len(df)
    metrics["model"] = "xgboost"
    with open(out, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"\nMétricas (CV espacial k={k}):")
    print(f"  MAE  = {metrics['mae_mean']:.2f} ± {metrics['mae_std']:.2f} pp")
    print(f"  R²   = {metrics['r2_mean']:.3f}")
    print(f"  Acc  = {metrics['accuracy_mean']:.3f}")
    if metrics["auc_mean"]:
        print(f"  AUC  = {metrics['auc_mean']:.3f}")
    print(f"\nGuardado: {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--features", required=True)
    parser.add_argument("--output", default="results/metrics/xgboost.json")
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    main(args.features, args.output, args.k)
