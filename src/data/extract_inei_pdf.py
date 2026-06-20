"""Extrae la tabla distrital de pobreza monetaria del PDF oficial INEI 2020.

El documento oficial 'Mapa de Pobreza Monetaria Provincial y Distrital 2018'
(INEI Lib1718) publica la tabla distrital en un anexo. Este script la extrae
con pdfplumber y produce un CSV limpio.

Uso:
    python src/data/extract_inei_pdf.py \\
        --pdf data/raw/inei_mapa_pobreza_2018.pdf \\
        --output data/labels/peru_distrital_2018.csv
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd
import pdfplumber


COLUMN_PATTERNS = {
    "ubigeo": re.compile(r"^\d{6}$"),
    "pct": re.compile(r"^\d{1,2}[.,]\d$"),
    "int": re.compile(r"^\d+$"),
}


def find_district_table_pages(pdf_path: Path) -> list[int]:
    """Localiza las páginas del anexo distrital buscando encabezados característicos."""
    pages_with_table = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            txt = (page.extract_text() or "").lower()
            if (
                "ubigeo" in txt
                and ("distrito" in txt or "distrital" in txt)
                and ("pobreza" in txt or "incidencia" in txt)
            ):
                pages_with_table.append(i)
    return pages_with_table


def extract_table_rows(pdf_path: Path, pages: list[int]) -> list[list[str]]:
    """Saca filas crudas de las páginas detectadas."""
    rows: list[list[str]] = []
    with pdfplumber.open(pdf_path) as pdf:
        for p in pages:
            page = pdf.pages[p]
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row:
                        continue
                    clean = [(c or "").strip() for c in row]
                    if any(COLUMN_PATTERNS["ubigeo"].match(c) for c in clean):
                        rows.append(clean)
    return rows


def coerce_dataframe(rows: list[list[str]]) -> pd.DataFrame:
    """Heurística para mapear las filas crudas a un dataframe interpretable.

    El esquema del Mapa INEI 2018 (anexo distrital) tiene columnas tipo:
        Ubigeo | Departamento | Provincia | Distrito | Población 2017 |
        Pobreza total (%) | LI IC (%) | LS IC (%) | Grupo robusto
    """
    parsed = []
    for r in rows:
        ubigeo = next((c for c in r if COLUMN_PATTERNS["ubigeo"].match(c)), None)
        if not ubigeo:
            continue
        pcts = [c.replace(",", ".") for c in r if COLUMN_PATTERNS["pct"].match(c)]
        ints = [c.replace(",", "") for c in r if COLUMN_PATTERNS["int"].match(c) and c != ubigeo]
        nombres = [c for c in r if c and not c[0].isdigit()]
        parsed.append(
            {
                "ubigeo": ubigeo,
                "nombres_raw": " | ".join(nombres),
                "poblacion_2017": int(ints[0]) if ints else None,
                "pobreza_total_pct": float(pcts[0]) if pcts else None,
                "li_ic_pct": float(pcts[1]) if len(pcts) > 1 else None,
                "ls_ic_pct": float(pcts[2]) if len(pcts) > 2 else None,
            }
        )
    return pd.DataFrame(parsed)


def main(pdf_path: str, output_path: str) -> None:
    pdf = Path(pdf_path)
    if not pdf.exists():
        raise FileNotFoundError(pdf)

    print(f"Buscando páginas con tabla distrital en {pdf}…")
    pages = find_district_table_pages(pdf)
    print(f"Detectadas {len(pages)} páginas candidatas.")

    print("Extrayendo filas…")
    rows = extract_table_rows(pdf, pages)
    print(f"Capturadas {len(rows)} filas crudas.")

    df = coerce_dataframe(rows)
    df = df.dropna(subset=["pobreza_total_pct"]).drop_duplicates(subset=["ubigeo"])
    print(f"Resultado: {len(df)} distritos con métrica de pobreza.")

    if len(df) < 1500:
        print(
            "⚠ Menos de 1500 distritos extraídos — la heurística puede haber fallado. "
            "Verificá el CSV manualmente o descargá el XLSX oficial si está disponible."
        )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Guardado en {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", default="data/raw/inei_mapa_pobreza_2018.pdf")
    parser.add_argument("--output", default="data/labels/peru_distrital_2018.csv")
    args = parser.parse_args()
    main(args.pdf, args.output)
