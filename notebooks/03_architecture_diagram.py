"""Genera diagrama de la arquitectura multimodal de PERÚ-NOWCAST.

Usa matplotlib con patches (sin graphviz dependency) para mantener el stack mínimo.
Output: results/figures/06_architecture.png + .svg
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.patches import Rectangle

FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, text, color="#3498db", text_color="white", fontsize=10, fontweight="normal"):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.05",
        linewidth=1.2,
        edgecolor="black",
        facecolor=color,
        alpha=0.85,
    )
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text,
            ha="center", va="center", color=text_color,
            fontsize=fontsize, fontweight=fontweight, wrap=True)


def arrow(ax, x1, y1, x2, y2, color="black"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                  arrowstyle="-|>", mutation_scale=14,
                                  color=color, linewidth=1.4))


def main() -> None:
    fig, ax = plt.subplots(figsize=(13, 9))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.axis("off")

    # === Title ===
    ax.text(50, 96, "Arquitectura multimodal — PERÚ-NOWCAST", ha="center", fontsize=15, fontweight="bold")
    ax.text(50, 92.5, "Cross-attention sobre 3 torres → cabeza multitarea con incertidumbre conformal",
            ha="center", fontsize=10, style="italic", color="#555")

    # === Capa de datos (inputs) — fila inferior ===
    y_input = 8
    h_input = 8
    inputs = [
        (2, "Sentinel-2\nL2A 10m", "#1abc9c"),
        (14, "Landsat-9\n30m", "#1abc9c"),
        (26, "VIIRS nocturna\n500m", "#1abc9c"),
        (40, "CDR telefonía\n(ε-DP)", "#e67e22"),
        (52, "Antenas\n+ red móvil", "#e67e22"),
        (66, "SISFOH\nMIDIS", "#9b59b6"),
        (78, "SIS\nMINSA", "#9b59b6"),
        (90, "SIAGIE\nMINEDU", "#9b59b6"),
    ]
    for x, label, color in inputs:
        box(ax, x, y_input, 10, h_input, label, color=color, fontsize=8)

    # === Torres pre-procesamiento ===
    y_tower = 28
    h_tower = 11
    towers = [
        (5, 30, "Vision Tower\nSatMAE / Clay v1\nfine-tuned\n(Sentinel-1 SAR fallback)", "#16a085"),
        (40, 24, "Graph Tower\nGNN sobre red\nantenas-distrito", "#d35400"),
        (70, 30, "Tabular Tower\nTabTransformer\nfeatures admin + censales", "#8e44ad"),
    ]
    for x, w, label, color in towers:
        box(ax, x, y_tower, w, h_tower, label, color=color, fontsize=9)

    # Inputs → towers
    for x_in, _, _ in inputs[:3]:
        arrow(ax, x_in + 5, y_input + h_input, 20, y_tower)
    for x_in, _, _ in inputs[3:5]:
        arrow(ax, x_in + 5, y_input + h_input, 52, y_tower)
    for x_in, _, _ in inputs[5:]:
        arrow(ax, x_in + 5, y_input + h_input, 80, y_tower)

    # === Backbone Perceiver IO ===
    y_back = 50
    h_back = 9
    box(ax, 20, y_back, 60, h_back, "Multimodal Backbone — Perceiver IO\n(cross-attention sobre latent array de tamaño fijo)",
        color="#2c3e50", fontsize=11, fontweight="bold")

    for x_t, w_t, _, _ in towers:
        arrow(ax, x_t + w_t / 2, y_tower + h_tower, x_t + w_t / 2, y_back)

    # === Multi-task head ===
    y_head = 67
    h_head = 8
    heads = [
        (4, "FGT0 binario\n(pobre / no pobre)", "#c0392b"),
        (24, "Gasto per cápita\ncontinuo + FGT1/2", "#e74c3c"),
        (44, "IPM Alkire-Foster\nmodular (5 dim, 15 ind)", "#3498db"),
        (66, "Causal head (DML)\n+ Conformal CI 90%", "#2980b9"),
    ]
    for x, label, color in heads:
        box(ax, x, y_head, 20, h_head, label, color=color, fontsize=9)
        arrow(ax, x + 10, y_back + h_back, x + 10, y_head)

    # === Output ===
    y_out = 81
    h_out = 6
    box(ax, 15, y_out, 70, h_out,
        "Mapa mensual de pobreza por manzana\n+ intervalos conformal · Lima → todo Perú",
        color="#27ae60", fontsize=11, fontweight="bold")
    for x, _, _ in heads:
        arrow(ax, x + 10, y_head + h_head, 50, y_out)

    # === Leyenda ===
    legend_y = 1
    legend = [
        ("Visión/RS (Copernicus, NASA)", "#1abc9c"),
        ("Telefonía móvil (CDR)", "#e67e22"),
        ("Registros administrativos", "#9b59b6"),
        ("Foundation models", "#2c3e50"),
        ("Multi-task heads", "#c0392b"),
        ("Output público", "#27ae60"),
    ]
    for i, (label, color) in enumerate(legend):
        x = 2 + i * 16
        ax.add_patch(Rectangle((x, legend_y), 1.5, 1.5, color=color))
        ax.text(x + 2, legend_y + 0.8, label, fontsize=7, va="center")

    plt.tight_layout()
    plt.savefig(FIG_DIR / "06_architecture.png", dpi=200, bbox_inches="tight")
    plt.savefig(FIG_DIR / "06_architecture.svg", bbox_inches="tight")
    plt.close()
    print(f"[OK] {FIG_DIR}/06_architecture.png")
    print(f"[OK] {FIG_DIR}/06_architecture.svg")


if __name__ == "__main__":
    main()
