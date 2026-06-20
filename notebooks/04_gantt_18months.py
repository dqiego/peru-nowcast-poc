"""Genera diagrama de Gantt del cronograma 18 meses de PERÚ-NOWCAST.

Output: results/figures/07_gantt.png + .svg
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# (fase, start_month, duration, color, deliverable)
TASKS = [
    ("Convenios institucionales (INEI, MIDIS, telecom)", 1, 2, "#34495e", ""),
    ("Pipeline de datos automatizado", 1, 3, "#34495e", ""),
    ("Fine-tuning backbone visual (Clay/Prithvi)", 3, 2, "#16a085", "Peru-Sat-Foundation v0.1"),
    ("Entrenamiento multitarea + baseline ELL", 5, 3, "#16a085", ""),
    ("Validación vs Mapa INEI 2018 + Conformal", 8, 2, "#3498db", "Paper 1 submit"),
    ("Validación causal — Bono Universal 2020", 10, 2, "#9b59b6", ""),
    ("Auditoría de equidad", 10, 2, "#9b59b6", "Reporte equidad"),
    ("Plataforma pública peru-nowcast.pe", 12, 2, "#e67e22", "Plataforma online"),
    ("Validación causal — Juntos roll-out", 14, 2, "#9b59b6", "Paper 2 submit"),
    ("Trabajo de campo Loreto + Puno", 16, 2, "#e74c3c", ""),
    ("Co-diseño con gobiernos regionales", 16, 2, "#e74c3c", ""),
    ("Seminario de cierre + paper final", 18, 1, "#27ae60", "Paper 3 + Memoria final"),
]


def main() -> None:
    fig, ax = plt.subplots(figsize=(13, 7))

    y_positions = list(range(len(TASKS), 0, -1))

    for y, (label, start, dur, color, deliverable) in zip(y_positions, TASKS):
        ax.barh(y, dur, left=start - 0.4, color=color, edgecolor="black",
                linewidth=0.6, alpha=0.88, height=0.65)
        if deliverable:
            ax.text(start + dur - 0.3, y, f"▼ {deliverable}",
                    va="center", ha="left", fontsize=7, fontstyle="italic", color="black")

    # Etiquetas verticales
    ax.set_yticks(y_positions)
    ax.set_yticklabels([t[0] for t in TASKS], fontsize=9)

    # Eje x: meses
    ax.set_xticks(range(1, 19))
    ax.set_xticklabels([f"M{i}" for i in range(1, 19)], fontsize=8)
    ax.set_xlim(0.5, 21.5)
    ax.set_xlabel("Meses desde inicio del proyecto", fontsize=10)
    ax.set_title("Cronograma — PERÚ-NOWCAST (18 meses)", fontsize=14, fontweight="bold", pad=12)

    # Líneas verticales referencia trimestres
    for q in [3, 6, 9, 12, 15, 18]:
        ax.axvline(q + 0.5, color="gray", linestyle=":", alpha=0.3)

    # Hitos de papers como marcadores grandes
    ax.scatter([10, 16, 19], [8, 4, 1], marker="*", s=180, color="gold",
               edgecolor="black", linewidth=1.0, zorder=10)

    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)

    # Leyenda
    legend_patches = [
        mpatches.Patch(color="#34495e", label="Setup institucional + datos"),
        mpatches.Patch(color="#16a085", label="Entrenamiento de modelo"),
        mpatches.Patch(color="#3498db", label="Validación estadística"),
        mpatches.Patch(color="#9b59b6", label="Validación causal + equidad"),
        mpatches.Patch(color="#e67e22", label="Plataforma pública"),
        mpatches.Patch(color="#e74c3c", label="Campo + transferencia institucional"),
        mpatches.Patch(color="#27ae60", label="Cierre + publicaciones"),
    ]
    ax.legend(handles=legend_patches, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=9, frameon=True)

    plt.tight_layout()
    plt.savefig(FIG_DIR / "07_gantt.png", dpi=200, bbox_inches="tight")
    plt.savefig(FIG_DIR / "07_gantt.svg", bbox_inches="tight")
    plt.close()
    print(f"[OK] {FIG_DIR}/07_gantt.png")
    print(f"[OK] {FIG_DIR}/07_gantt.svg")


if __name__ == "__main__":
    main()
