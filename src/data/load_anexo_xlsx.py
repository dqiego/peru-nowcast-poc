"""Lee el Anexo Estadístico del Mapa de Pobreza INEI 2018 (XLSX).

Fuente: repositorio GitHub que mirroreó el XLSX oficial INEI 2020.
https://github.com/AlejandroPerezPortocarrero/mapadepobreza2018_peru

El XLSX tiene cabecera en fila 3 y datos desde fila 6. El INEI publica
solamente intervalos de confianza al 95% (inferior y superior); el punto
estimado de pobreza monetaria se calcula como el promedio (midpoint del IC).

Uso:
    python src/data/load_anexo_xlsx.py \\
        --input data/raw/inei_anexo_estadistico_2018.xlsx \\
        --output data/labels/peru_distrital_2018.csv \\
        --lima-only
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


PROVINCIA_LIMA_UBIGEO = "1501"

# Columnas del XLSX según inspección:
# 0=Ubigeo · 1=Departamento · 2=Provincia · 3=Distrito · 4=Población2020
# 5=IC_inferior · 6=IC_superior · 7=Grupos_robustos · 8=Ubicación_ranking
COL_NAMES = [
    "ubigeo",
    "departamento",
    "provincia",
    "distrito",
    "poblacion_2020",
    "ic95_inf",
    "ic95_sup",
    "grupos_robustos",
    "ubicacion_ranking",
]


def load(input_path: Path) -> pd.DataFrame:
    """Lee la tabla saltando las 6 primeras filas y asignando nombres canónicos."""
    df = pd.read_excel(
        input_path,
        header=None,
        skiprows=6,
        names=COL_NAMES,
        dtype={"ubigeo": str},
    )
    df = df.dropna(subset=["ubigeo", "ic95_inf", "ic95_sup"])
    df["ubigeo"] = df["ubigeo"].astype(str).str.zfill(6)
    df["ic95_inf"] = pd.to_numeric(df["ic95_inf"], errors="coerce")
    df["ic95_sup"] = pd.to_numeric(df["ic95_sup"], errors="coerce")
    df = df.dropna(subset=["ic95_inf", "ic95_sup"])

    # Punto estimado = midpoint del IC 95%
    df["pobreza_total_pct"] = (df["ic95_inf"] + df["ic95_sup"]) / 2.0
    df["ic95_width"] = df["ic95_sup"] - df["ic95_inf"]

    df["poblacion_2020"] = pd.to_numeric(df["poblacion_2020"], errors="coerce")
    return df


def filter_lima(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["ubigeo"].str.startswith(PROVINCIA_LIMA_UBIGEO)].copy().reset_index(drop=True)


def add_binary_label(df: pd.DataFrame, threshold: float = 20.0) -> pd.DataFrame:
    df["pobre_binario"] = (df["pobreza_total_pct"] > threshold).astype(int)
    return df


def main(input_path: str, output_path: str, lima_only: bool) -> None:
    inp = Path(input_path)
    if not inp.exists():
        raise FileNotFoundError(inp)

    df = load(inp)
    print(f"XLSX cargado: {len(df)} distritos del Peru")

    if lima_only:
        df = filter_lima(df)
        print(f"Filtrado Lima Metropolitana: {len(df)} distritos")

    df = add_binary_label(df, threshold=20.0)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)

    print("\nResumen pobreza monetaria distrital (punto medio IC95):")
    print(df["pobreza_total_pct"].describe().round(2).to_string())
    print(f"\nDistritos pobres (>20%): {df['pobre_binario'].sum()} de {len(df)}")
    print(f"Ancho promedio del IC95: {df['ic95_width'].mean():.2f} pp")
    print(f"\nGuardado: {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw/inei_anexo_estadistico_2018.xlsx")
    parser.add_argument("--output", default="data/labels/peru_distrital_2018.csv")
    parser.add_argument("--lima-only", action="store_true")
    args = parser.parse_args()
    main(args.input, args.output, args.lima_only)
