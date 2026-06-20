"""Genera features tabulares por distrito a partir del GeoTIFF Sentinel-2 + shapefile distrital.

Estrategia:
    1. Recorta el mosaico Sentinel-2 por la geometría de cada distrito.
    2. Computa estadísticas zonales: medias y desviaciones estándar por banda + NDVI + NDBI.
    3. Adjunta población y densidad del Censo 2017 (vienen en el CSV de labels).

Output: Parquet con un registro por distrito.

Uso:
    python src/data/make_tiles.py \\
        --geotiff data/raw/lima_s2_2018.tif \\
        --shapefile data/raw/peru_distritos.gpkg \\
        --labels data/labels/peru_distrital_2018.csv \\
        --output data/processed/lima_2018_features.parquet
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask as rio_mask
from shapely.geometry import mapping


BANDS = ["B2", "B3", "B4", "B8", "B11", "B12"]  # Sentinel-2 RGB+NIR+SWIR1+SWIR2


def compute_zonal_stats(
    geotiff_path: Path,
    districts: gpd.GeoDataFrame,
) -> pd.DataFrame:
    """Computa estadísticas zonales por distrito sobre el GeoTIFF multibanda."""
    rows = []
    with rasterio.open(geotiff_path) as src:
        for _, row in districts.iterrows():
            geom = [mapping(row.geometry)]
            try:
                out_img, _ = rio_mask(src, geom, crop=True, filled=True, nodata=0)
            except ValueError:
                continue

            stats: dict = {"ubigeo": row["ubigeo"]}
            for i, band_name in enumerate(BANDS):
                arr = out_img[i].astype(np.float32)
                arr = arr[arr > 0]  # Quita pixels enmascarados
                if arr.size == 0:
                    stats[f"{band_name}_mean"] = np.nan
                    stats[f"{band_name}_std"] = np.nan
                else:
                    stats[f"{band_name}_mean"] = float(np.mean(arr))
                    stats[f"{band_name}_std"] = float(np.std(arr))

            # Índices derivados
            nir = stats.get("B8_mean", np.nan)
            red = stats.get("B4_mean", np.nan)
            swir1 = stats.get("B11_mean", np.nan)
            if not (np.isnan(nir) or np.isnan(red)):
                stats["ndvi_mean"] = (nir - red) / (nir + red + 1e-9)
            if not (np.isnan(swir1) or np.isnan(nir)):
                stats["ndbi_mean"] = (swir1 - nir) / (swir1 + nir + 1e-9)

            rows.append(stats)

    return pd.DataFrame(rows)


def main(
    geotiff_path: str,
    shapefile_path: str,
    labels_path: str,
    output_path: str,
) -> None:
    districts = gpd.read_file(shapefile_path)
    if "ubigeo" not in districts.columns:
        raise ValueError("El shapefile debe tener una columna 'ubigeo'.")

    labels = pd.read_csv(labels_path, dtype={"ubigeo": str})
    districts = districts.merge(labels, on="ubigeo", how="inner")

    print(f"Procesando {len(districts)} distritos…")
    feats = compute_zonal_stats(Path(geotiff_path), districts)

    df = labels.merge(feats, on="ubigeo", how="inner")
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    print(f"Features guardados: {len(df)} distritos × {len(df.columns)} columnas en {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--geotiff", required=True)
    parser.add_argument("--shapefile", required=True)
    parser.add_argument("--labels", default="data/labels/peru_distrital_2018.csv")
    parser.add_argument("--output", default="data/processed/features.parquet")
    args = parser.parse_args()
    main(args.geotiff, args.shapefile, args.labels, args.output)
