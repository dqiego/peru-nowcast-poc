"""Experimento cero: validar el Relative Wealth Index de Meta (Chi et al. 2022)
contra el Mapa de Pobreza Monetaria Distrital del INEI 2018.

Este es el primer resultado del proyecto PERÚ-NOWCAST: barato, rápido, publicable,
y fija un piso de desempeño conocido ANTES de invertir en la arquitectura pesada.

Lógica:
    1. Cargar el RWI de Meta (34.423 celdas de ~2.4km con lat/lon/rwi para Perú).
    2. Cargar el GeoJSON distrital + las etiquetas de pobreza INEI 2018 (Lima).
    3. Asignar cada celda RWI al distrito que la contiene (spatial join).
    4. Agregar el rwi promedio (ponderado) por distrito.
    5. Correlacionar rwi_distrital vs. pobreza_monetaria_INEI.
       Hipótesis: correlación NEGATIVA fuerte (más riqueza -> menos pobreza).

Uso:
    python notebooks/06_experimento_cero_rwi.py
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from shapely.geometry import Point

FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

GEOJSON_URL = "https://raw.githubusercontent.com/juaneladio/peru-geojson/master/peru_distrital_simple.geojson"
LIMA_PREFIX = "1501"


def load_lima_districts() -> gpd.GeoDataFrame:
    """Descarga el GeoJSON nacional y filtra los distritos de Lima Provincia."""
    with urllib.request.urlopen(GEOJSON_URL) as resp:
        gj = json.load(resp)
    gj["features"] = [f for f in gj["features"] if f["properties"]["IDDIST"].startswith(LIMA_PREFIX)]
    gdf = gpd.GeoDataFrame.from_features(gj["features"], crs="EPSG:4326")
    gdf["ubigeo"] = gdf["IDDIST"]
    return gdf[["ubigeo", "NOMBDIST", "geometry"]]


def load_rwi() -> gpd.GeoDataFrame:
    """Carga las celdas RWI de Meta como puntos georreferenciados."""
    df = pd.read_csv("data/external/per_relative_wealth_index.csv")
    geom = [Point(lon, lat) for lon, lat in zip(df["longitude"], df["latitude"])]
    return gpd.GeoDataFrame(df, geometry=geom, crs="EPSG:4326")


def load_labels() -> pd.DataFrame:
    return pd.read_csv("data/labels/lima_2018.csv", dtype={"ubigeo": str})


def main() -> None:
    print("=== Experimento cero: RWI de Meta vs. Mapa de Pobreza INEI 2018 (Lima) ===\n")

    districts = load_lima_districts()
    rwi = load_rwi()
    labels = load_labels()
    print(f"Distritos Lima: {len(districts)} · Celdas RWI Perú: {len(rwi)}")

    # Spatial join: cada celda RWI al distrito que la contiene
    joined = gpd.sjoin(rwi, districts, how="inner", predicate="within")
    print(f"Celdas RWI dentro de Lima Metropolitana: {len(joined)}")

    # Agregar rwi promedio por distrito (ponderado por inverso del error)
    joined["w"] = 1.0 / (joined["error"] ** 2 + 1e-6)
    agg = (
        joined.groupby("ubigeo")
        .apply(lambda g: pd.Series({
            "rwi_mean": np.average(g["rwi"], weights=g["w"]),
            "rwi_simple": g["rwi"].mean(),
            "n_celdas": len(g),
        }), include_groups=False)
        .reset_index()
    )

    # Unir con etiquetas de pobreza
    df = agg.merge(labels[["ubigeo", "distrito", "pobreza_total_pct"]], on="ubigeo", how="inner")
    print(f"Distritos con RWI + etiqueta INEI: {len(df)}\n")

    # Correlaciones
    r_p, p_p = pearsonr(df["rwi_mean"], df["pobreza_total_pct"])
    r_s, p_s = spearmanr(df["rwi_mean"], df["pobreza_total_pct"])
    print(f"Correlación Pearson  (rwi vs pobreza): r = {r_p:.3f}  (p = {p_p:.2e})")
    print(f"Correlación Spearman (rwi vs pobreza): rho = {r_s:.3f}  (p = {p_s:.2e})")
    print("\nHipótesis: correlación NEGATIVA (más riqueza relativa -> menos pobreza).")
    print("Un |r| alto valida que el RWI de Meta ya captura señal de pobreza distrital en Perú,")
    print("fijando el piso de desempeño que la arquitectura de PERU-NOWCAST debe superar.\n")

    # Guardar resultado
    out = Path("results/metrics")
    out.mkdir(parents=True, exist_ok=True)
    result = {
        "experiment": "zero_rwi_vs_inei2018_lima",
        "n_districts": int(len(df)),
        "n_rwi_cells_lima": int(len(joined)),
        "pearson_r": float(r_p),
        "pearson_p": float(p_p),
        "spearman_rho": float(r_s),
        "spearman_p": float(p_s),
        "interpretation": "RWI de Meta como piso de desempeno para poverty mapping en Peru",
    }
    with open(out / "experimento_cero_rwi.json", "w") as f:
        json.dump(result, f, indent=2)
    df.to_csv(out / "rwi_vs_pobreza_lima.csv", index=False)
    print(f"[OK] results/metrics/experimento_cero_rwi.json")
    print(f"[OK] results/metrics/rwi_vs_pobreza_lima.csv")

    # Figura scatter
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
        sns.set_theme(style="whitegrid", context="notebook")
        fig, ax = plt.subplots(figsize=(9, 6))
        ax.scatter(df["rwi_mean"], df["pobreza_total_pct"], s=90, alpha=0.7,
                   color="#8e44ad", edgecolor="black")
        for _, r in df.iterrows():
            if r["pobreza_total_pct"] > 18 or r["pobreza_total_pct"] < 2:
                ax.annotate(r["distrito"].strip(), (r["rwi_mean"], r["pobreza_total_pct"]),
                            fontsize=7, alpha=0.8)
        # línea de tendencia
        z = np.polyfit(df["rwi_mean"], df["pobreza_total_pct"], 1)
        xs = np.linspace(df["rwi_mean"].min(), df["rwi_mean"].max(), 50)
        ax.plot(xs, np.polyval(z, xs), "--", color="red", alpha=0.6,
                label=f"Pearson r = {r_p:.3f}")
        ax.set_xlabel("RWI de Meta (promedio distrital, ponderado)")
        ax.set_ylabel("Pobreza monetaria INEI 2018 (%)")
        ax.set_title("Experimento cero — RWI de Meta vs. Mapa de Pobreza INEI 2018\nLima Metropolitana, 43 distritos")
        ax.legend()
        plt.tight_layout()
        plt.savefig(FIG_DIR / "08_experimento_cero_rwi.png", dpi=200, bbox_inches="tight")
        plt.close()
        print(f"[OK] {FIG_DIR}/08_experimento_cero_rwi.png")
    except Exception as e:
        print(f"(figura omitida: {e})")


if __name__ == "__main__":
    main()
