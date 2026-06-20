"""Baseline XGBoost sobre features tabulares por distrito.

Features esperados por distrito:
    - nightlights_mean, nightlights_std (VIIRS)
    - ndvi_mean, ndvi_std
    - ndbi_mean (built-up index)
    - s2_band_means (6 bandas)
    - poblacion_2017, densidad_hab_km2

Target: pobreza_total_pct (continuo) y pobre_binario (binario).
"""

from __future__ import annotations

from typing import Literal

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import (
    mean_absolute_error,
    r2_score,
    roc_auc_score,
    accuracy_score,
    brier_score_loss,
)
from sklearn.model_selection import GroupKFold


def train_xgb_regressor(
    X: pd.DataFrame,
    y: pd.Series,
    n_estimators: int = 500,
    max_depth: int = 6,
    lr: float = 0.05,
) -> xgb.XGBRegressor:
    """Entrena XGBoost para predecir el porcentaje continuo de pobreza."""
    model = xgb.XGBRegressor(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=lr,
        objective="reg:squarederror",
        tree_method="hist",
        random_state=42,
    )
    model.fit(X, y)
    return model


def spatial_cv_metrics(
    X: pd.DataFrame,
    y_continuous: pd.Series,
    y_binary: pd.Series,
    groups: pd.Series,
    k: int = 5,
) -> dict:
    """Validación cruzada espacial: grupos = distrito."""
    gkf = GroupKFold(n_splits=k)
    maes, r2s, accs, aucs, briers = [], [], [], [], []

    for train_idx, test_idx in gkf.split(X, y_continuous, groups):
        X_tr, X_te = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_te = y_continuous.iloc[train_idx], y_continuous.iloc[test_idx]
        yb_te = y_binary.iloc[test_idx]

        model = train_xgb_regressor(X_tr, y_tr)
        pred = model.predict(X_te)

        maes.append(mean_absolute_error(y_te, pred))
        r2s.append(r2_score(y_te, pred))

        # Convertimos predicción continua a binaria con el mismo umbral usado en labels.
        pred_bin = (pred > 20.0).astype(int)
        pred_prob = np.clip(pred / 100, 0, 1)
        accs.append(accuracy_score(yb_te, pred_bin))
        if len(np.unique(yb_te)) > 1:
            aucs.append(roc_auc_score(yb_te, pred_prob))
            briers.append(brier_score_loss(yb_te, pred_prob))

    return {
        "mae_mean": float(np.mean(maes)),
        "mae_std": float(np.std(maes)),
        "r2_mean": float(np.mean(r2s)),
        "accuracy_mean": float(np.mean(accs)),
        "auc_mean": float(np.mean(aucs)) if aucs else None,
        "brier_mean": float(np.mean(briers)) if briers else None,
        "n_folds": k,
    }
