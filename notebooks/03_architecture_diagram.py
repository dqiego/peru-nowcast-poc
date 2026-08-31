"""Diagrama de flujo de PERÚ-NOWCAST, en estilo académico sobrio.

Tres fuentes de datos -> modelo de integración -> estimaciones con incertidumbre.
Paleta gris + un acento azul, cajas rectangulares limpias, flechas rectas.

Output: results/figures/06_architecture.png + .svg
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Paleta sobria
INK = "#1a1a1a"
GRAY_FILL = "#f2f2f2"
GRAY_EDGE = "#666666"
ACCENT = "#2c5f8a"
ACCENT_FILL = "#e8f0f7"


def box(ax, x, y, w, h, lines, fill=GRAY_FILL, edge=GRAY_EDGE, bold_first=True, fontsize=9):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, linewidth=1.1))
    cx = x + w / 2
    n = len(lines)
    for i, ln in enumerate(lines):
        yy = y + h - (h / (n + 1)) * (i + 1)
        weight = "bold" if (i == 0 and bold_first) else "normal"
        size = fontsize + 0.5 if (i == 0 and bold_first) else fontsize - 0.5
        ax.text(cx, yy, ln, ha="center", va="center", color=INK,
                fontsize=size, fontweight=weight)


def arrow(ax, x1, y1, x2, y2, color=GRAY_EDGE):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=13, color=color, linewidth=1.3,
                                 shrinkA=2, shrinkB=2))


def main() -> None:
    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # --- Nivel 1: fuentes de datos (tres cajas) ---
    y_src, h_src = 74, 16
    sources = [
        (3, ["Imágenes satelitales", "Sentinel-2, Landsat,", "luces nocturnas"]),
        (37, ["Datos de movilidad", "agregados", "(telefonía / mapas)"]),
        (71, ["Registros administrativos", "SISFOH, salud, educación,", "Censo y ENAHO"]),
    ]
    for x, lines in sources:
        box(ax, x, y_src, 26, h_src, lines)

    # --- Nivel 2: integración ---
    y_mid, h_mid = 48, 14
    box(ax, 20, y_mid, 60, h_mid,
        ["Modelo de integración multimodal",
         "aprende una representación común de cada área",
         "a partir de las tres fuentes de datos"],
        fill=ACCENT_FILL, edge=ACCENT)

    src_targets = [30, 50, 70]  # puntos de entrada al bloque central
    for (x, _), tx in zip(sources, src_targets):
        arrow(ax, x + 13, y_src, tx, y_mid + h_mid, color=GRAY_EDGE)

    # --- Nivel 3: salidas (tres cajas) ---
    y_out, h_out = 22, 15
    outputs = [
        (3, ["Pobreza monetaria", "(% de población pobre", "y brecha de pobreza)"]),
        (37, ["Pobreza multidimensional", "por dimensión: salud,", "educación, vivienda"]),
        (71, ["Rango de incertidumbre", "por cada área", "(nivel de confianza)"]),
    ]
    for x, lines in outputs:
        box(ax, x, y_out, 26, h_out, lines, edge=ACCENT)
        arrow(ax, 50, y_mid, x + 13, y_out + h_out, color=ACCENT)

    # --- Producto final ---
    box(ax, 22, 2, 56, 12,
        ["Mapa de pobreza de alta resolución",
         "manzana en zonas urbanas · centro poblado en zonas rurales",
         "actualización anual, con pilotos de mayor frecuencia"],
        fill="#eef6ee", edge="#3a7d44")
    for x, _ in outputs:
        arrow(ax, x + 13, y_out, 50, 14, color="#3a7d44")

    ax.text(50, 96, "PERÚ-NOWCAST: flujo del sistema", ha="center",
            fontsize=13, fontweight="bold", color=INK)

    plt.tight_layout()
    plt.savefig(FIG_DIR / "06_architecture.png", dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.savefig(FIG_DIR / "06_architecture.svg", bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[OK] {FIG_DIR}/06_architecture.png")


if __name__ == "__main__":
    main()
