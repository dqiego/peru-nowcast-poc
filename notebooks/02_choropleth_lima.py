"""Choropleth interactivo de pobreza monetaria distrital en Lima Metropolitana.

Usa el GeoJSON nacional de juaneladio/peru-geojson (propiedad IDDIST = ubigeo).
Produce un mapa interactivo HTML + un PNG estático (matplotlib via folium).

Uso:
    python notebooks/02_choropleth_lima.py
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import branca.colormap as cm
import folium
import pandas as pd


GEOJSON_URL = "https://raw.githubusercontent.com/juaneladio/peru-geojson/master/peru_distrital_simple.geojson"
LIMA_UBIGEO_PREFIX = "1501"

FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)


def load_lima_geojson() -> dict:
    """Descarga el GeoJSON nacional y filtra solo distritos de Lima Provincia."""
    print(f"Descargando {GEOJSON_URL}...")
    with urllib.request.urlopen(GEOJSON_URL) as resp:
        gj = json.load(resp)
    gj["features"] = [f for f in gj["features"] if f["properties"]["IDDIST"].startswith(LIMA_UBIGEO_PREFIX)]
    print(f"Filtrado: {len(gj['features'])} distritos Lima Metropolitana")
    return gj


def main() -> None:
    lima = pd.read_csv("data/labels/lima_2018.csv", dtype={"ubigeo": str})
    lima["distrito"] = lima["distrito"].str.strip()
    pov_map = dict(zip(lima["ubigeo"], lima["pobreza_total_pct"]))

    gj = load_lima_geojson()

    # === Choropleth Folium ===
    centro = [-12.05, -76.95]  # aproximado centro Lima
    m = folium.Map(location=centro, zoom_start=10, tiles="cartodbpositron")

    colormap = cm.linear.YlOrRd_09.scale(0, 25)
    colormap.caption = "Pobreza monetaria (%, midpoint IC95) — INEI 2018"

    for feat in gj["features"]:
        ub = feat["properties"]["IDDIST"]
        nombre = feat["properties"]["NOMBDIST"]
        pov = pov_map.get(ub)
        feat["properties"]["pobreza"] = pov
        feat["properties"]["popup"] = (
            f"<b>{nombre}</b><br>Ubigeo: {ub}<br>Pobreza: "
            + (f"{pov:.1f}%" if pov is not None else "n/d")
        )

    def style_fn(feature):
        pov = feature["properties"]["pobreza"]
        color = colormap(pov) if pov is not None else "#cccccc"
        return {"fillColor": color, "color": "black", "weight": 0.6, "fillOpacity": 0.75}

    folium.GeoJson(
        gj,
        style_function=style_fn,
        tooltip=folium.GeoJsonTooltip(fields=["NOMBDIST", "pobreza"], aliases=["Distrito", "Pobreza %"], localize=True),
        popup=folium.GeoJsonPopup(fields=["popup"], labels=False),
    ).add_to(m)

    m.add_child(colormap)

    title_html = """
    <div style="position: fixed; top: 12px; left: 50px; z-index: 9999;
                background: white; padding: 10px 14px; border: 1px solid #888;
                border-radius: 4px; font-family: Arial; box-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
      <b>Pobreza monetaria distrital — Lima Metropolitana 2018</b><br>
      <small>Fuente: INEI, Mapa de Pobreza Provincial y Distrital · PERÚ-NOWCAST PoC</small>
    </div>
    """
    m.get_root().html.add_child(folium.Element(title_html))

    html_path = FIG_DIR / "05_choropleth_lima.html"
    m.save(str(html_path))
    print(f"[OK] {html_path}")

    # === GeoJSON local con pobreza embebida (útil para downstream) ===
    geojson_out = Path("data/processed/lima_distritos_con_pobreza.geojson")
    geojson_out.parent.mkdir(parents=True, exist_ok=True)
    with open(geojson_out, "w", encoding="utf-8") as f:
        json.dump(gj, f, ensure_ascii=False)
    print(f"[OK] {geojson_out}")


if __name__ == "__main__":
    main()
