"""Smoke test del pipeline con datos sintéticos.

Valida que `baseline_xgboost.spatial_cv_metrics` corre y produce métricas
razonables. No requiere Earth Engine ni datos INEI. Pensado para CI y para
verificar la instalación inmediatamente después del setup.

Uso:
    python scripts/smoke_test.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Permitir importar desde src/
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.baseline_xgboost import spatial_cv_metrics


def synthesize_district_features(n_districts: int = 100, seed: int = 42) -> pd.DataFrame:
    """Crea datos sintéticos plausibles para 100 distritos.

    Generador: pobreza ~ función de nightlights + NDBI + ruido.
    Esto debería darle al XGBoost un R² > 0.5 si todo funciona.
    """
    rng = np.random.default_rng(seed)
    n = n_districts

    nightlights = rng.uniform(0, 50, n)        # Lima centro alto, periferia bajo
    ndvi = rng.uniform(-0.1, 0.8, n)
    ndbi = rng.uniform(-0.3, 0.5, n)
    pop = rng.integers(5_000, 500_000, n)

    # Pobreza inversa a nightlights y NDBI, ruido razonable
    true_poverty = (
        45.0
        - 0.6 * nightlights
        - 25.0 * ndbi
        + rng.normal(0, 5, n)
    )
    true_poverty = np.clip(true_poverty, 1.0, 80.0)

    df = pd.DataFrame({
        "ubigeo": [f"{1501}{str(i).zfill(2)}" for i in range(n)],
        "B2_mean": rng.uniform(0.05, 0.15, n),
        "B3_mean": rng.uniform(0.07, 0.18, n),
        "B4_mean": rng.uniform(0.06, 0.20, n),
        "B8_mean": rng.uniform(0.15, 0.45, n),
        "B11_mean": rng.uniform(0.10, 0.30, n),
        "B12_mean": rng.uniform(0.08, 0.25, n),
        "B2_std": rng.uniform(0.01, 0.05, n),
        "B3_std": rng.uniform(0.01, 0.05, n),
        "B4_std": rng.uniform(0.01, 0.06, n),
        "B8_std": rng.uniform(0.02, 0.10, n),
        "B11_std": rng.uniform(0.02, 0.08, n),
        "B12_std": rng.uniform(0.02, 0.08, n),
        "ndvi_mean": ndvi,
        "ndbi_mean": ndbi,
        "nightlights_mean": nightlights,
        "poblacion_2017": pop,
        "pobreza_total_pct": true_poverty,
    })
    return df


def main() -> int:
    print("=== Smoke test del pipeline PERÚ-NOWCAST PoC ===\n")
    df = synthesize_district_features(n_districts=100)
    print(f"Datos sintéticos: {len(df)} distritos × {len(df.columns)} columnas")

    feature_cols = [c for c in df.columns if c not in {"ubigeo", "pobreza_total_pct"}]
    X = df[feature_cols]
    y = df["pobreza_total_pct"]
    y_bin = (y > 20).astype(int)
    groups = df["ubigeo"]

    print(f"Entrenando XGBoost con CV espacial (k=5)...\n")
    metrics = spatial_cv_metrics(X, y, y_bin, groups, k=5)

    print("Resultados:")
    print(f"  MAE       = {metrics['mae_mean']:.2f} ± {metrics['mae_std']:.2f} pp")
    print(f"  R²        = {metrics['r2_mean']:.3f}")
    print(f"  Accuracy  = {metrics['accuracy_mean']:.3f}")
    if metrics["auc_mean"]:
        print(f"  AUC       = {metrics['auc_mean']:.3f}")

    # Validación: el modelo debería capturar la señal sintética
    assert metrics["r2_mean"] > 0.4, f"R² ({metrics['r2_mean']:.3f}) menor al esperado — algo está mal en el pipeline"
    assert metrics["mae_mean"] < 12, f"MAE ({metrics['mae_mean']:.2f}) mayor al esperado"

    print("\n[OK] Smoke test PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
