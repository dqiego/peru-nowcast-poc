"""Carga el Mapa de Pobreza Monetaria Distrital INEI 2018.

Lee la tabla oficial publicada por INEI (formato distrital, ubigeo a 6 dígitos)
y la guarda como CSV listo para entrenamiento.

Uso:
    python src/data/load_mapa_inei.py --output data/labels/lima_2018.csv

Nota: el INEI publica el Mapa como PDF y como XLSX en su portal:
https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1718/

Este script asume que el XLSX ya fue descargado a data/raw/. Si no está,
descargá manualmente "Cuadro N° 4.1: Indicadores de pobreza monetaria por distrito".
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


PROVINCIA_LIMA_UBIGEO = "1501"


def load_inei_xlsx(path: Path) -> pd.DataFrame:
    """Lee el XLSX oficial del Mapa de Pobreza Distrital 2018.

    Columnas esperadas en la hoja relevante:
        - ubigeo (6 dígitos, código distrital INEI)
        - departamento / provincia / distrito
        - poblacion_2017
        - pobreza_total_pct  (headcount, %)
        - pobreza_extrema_pct
        - brecha_pct
        - severidad_pct
    """
    df = pd.read_excel(path, sheet_name="distrital", dtype={"ubigeo": str})
    df["ubigeo"] = df["ubigeo"].str.zfill(6)
    return df


def filter_lima_metropolitana(df: pd.DataFrame) -> pd.DataFrame:
    """Filtra los 43 distritos de la Provincia de Lima (ubigeo empieza con 1501)."""
    mask = df["ubigeo"].str.startswith(PROVINCIA_LIMA_UBIGEO)
    return df[mask].copy().reset_index(drop=True)


def add_binary_label(df: pd.DataFrame, threshold_pct: float = 20.0) -> pd.DataFrame:
    """Añade etiqueta binaria de 'distrito pobre' (pobreza > umbral)."""
    df["pobre_binario"] = (df["pobreza_total_pct"] > threshold_pct).astype(int)
    return df


def main(output_path: str, raw_xlsx: str | None = None) -> None:
    raw_path = Path(raw_xlsx) if raw_xlsx else Path("data/raw/mapa_pobreza_2018.xlsx")
    if not raw_path.exists():
        raise FileNotFoundError(
            f"No se encontró {raw_path}. Descargá el XLSX oficial del Mapa INEI 2018 "
            "(Lib1718) y colocalo en data/raw/mapa_pobreza_2018.xlsx"
        )

    df = load_inei_xlsx(raw_path)
    lima = filter_lima_metropolitana(df)
    lima = add_binary_label(lima, threshold_pct=20.0)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    lima.to_csv(out, index=False)
    print(f"Guardado {len(lima)} distritos en {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/labels/lima_2018.csv")
    parser.add_argument("--raw-xlsx", default=None)
    args = parser.parse_args()
    main(args.output, args.raw_xlsx)
