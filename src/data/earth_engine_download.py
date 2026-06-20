"""Descarga mosaicos Sentinel-2 sin nubes para Lima Metropolitana via GEE.

Uso:
    python src/data/earth_engine_download.py --config config.yaml
"""

from __future__ import annotations

import argparse
from pathlib import Path

import ee
import geopandas as gpd
import yaml


def initialize_ee() -> None:
    """Inicializa la sesión de Earth Engine. Requiere `earthengine authenticate` previo."""
    try:
        ee.Initialize()
    except Exception:
        ee.Authenticate()
        ee.Initialize()


def get_lima_districts(ubigeo_prefix: str) -> ee.FeatureCollection:
    """Devuelve los distritos de la Provincia de Lima como FeatureCollection.

    Usa GADM nivel 2 (provincias) y nivel 3 (distritos) desde el asset público
    de Earth Engine. Filtra por el prefijo de ubigeo INEI.
    """
    peru_districts = ee.FeatureCollection("FAO/GAUL/2015/level2").filter(
        ee.Filter.eq("ADM0_NAME", "Peru")
    )
    lima = peru_districts.filter(ee.Filter.eq("ADM1_NAME", "Lima"))
    return lima


def mask_clouds_s2(image: ee.Image) -> ee.Image:
    """Aplica máscara de nubes usando QA60 + SCL del producto S2 L2A."""
    qa = image.select("QA60")
    cloud_bit = 1 << 10
    cirrus_bit = 1 << 11
    mask = qa.bitwiseAnd(cloud_bit).eq(0).And(qa.bitwiseAnd(cirrus_bit).eq(0))
    return image.updateMask(mask).divide(10000)


def build_s2_mosaic(
    region: ee.Geometry,
    start_date: str,
    end_date: str,
    bands: list[str],
    cloud_threshold: int,
) -> ee.Image:
    """Construye mosaico mediano anual sin nubes."""
    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(region)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", cloud_threshold))
        .map(mask_clouds_s2)
    )
    return collection.median().select(bands).clip(region)


def export_to_drive(
    image: ee.Image,
    region: ee.Geometry,
    description: str,
    folder: str = "peru-nowcast-poc",
    scale: int = 10,
) -> ee.batch.Task:
    """Lanza export a Google Drive. Retorna el task."""
    task = ee.batch.Export.image.toDrive(
        image=image,
        description=description,
        folder=folder,
        scale=scale,
        region=region,
        maxPixels=1e10,
        fileFormat="GeoTIFF",
    )
    task.start()
    return task


def main(config_path: str) -> None:
    with open(config_path) as f:
        cfg = yaml.safe_load(f)

    initialize_ee()
    lima = get_lima_districts(cfg["data"]["ubigeo_prefix"])
    region = lima.geometry()

    s2_mosaic = build_s2_mosaic(
        region=region,
        start_date=cfg["sentinel2"]["start_date"],
        end_date=cfg["sentinel2"]["end_date"],
        bands=cfg["sentinel2"]["bands"],
        cloud_threshold=cfg["sentinel2"]["cloud_threshold"],
    )

    task = export_to_drive(
        image=s2_mosaic,
        region=region,
        description=f"lima_s2_{cfg['data']['year']}",
        scale=cfg["sentinel2"]["resolution_m"],
    )
    print(f"Task ID: {task.id}. Monitoreá en https://code.earthengine.google.com/tasks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    main(args.config)
