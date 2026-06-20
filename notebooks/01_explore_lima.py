"""Exploración inicial: pobreza monetaria distrital en Lima Metropolitana 2018.

Produce 4 figuras + estadísticas resumidas. Diseñado para ejecutarse como
script (genera PNGs) o ser convertido a notebook con jupytext.

Uso:
    python notebooks/01_explore_lima.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid", context="talk")
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 12
plt.rcParams["figure.dpi"] = 110

FIG_DIR = Path("results/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    # === Carga ===
    lima = pd.read_csv("data/labels/lima_2018.csv", dtype={"ubigeo": str})
    peru = pd.read_csv("data/labels/peru_distrital_2018.csv", dtype={"ubigeo": str})

    lima["distrito"] = lima["distrito"].str.strip()
    lima = lima.sort_values("pobreza_total_pct").reset_index(drop=True)

    print(f"Lima Metropolitana: {len(lima)} distritos")
    print(f"Pobreza monetaria (midpoint IC95):")
    print(lima["pobreza_total_pct"].describe().round(2))
    print(f"\nTop 5 distritos MÁS pobres:")
    print(lima.nlargest(5, "pobreza_total_pct")[["ubigeo", "distrito", "pobreza_total_pct", "ic95_inf", "ic95_sup"]].to_string(index=False))
    print(f"\nTop 5 distritos MENOS pobres:")
    print(lima.nsmallest(5, "pobreza_total_pct")[["ubigeo", "distrito", "pobreza_total_pct", "ic95_inf", "ic95_sup"]].to_string(index=False))

    # === Figura 1: barplot ranking ===
    fig, ax = plt.subplots(figsize=(10, 12))
    colors = ["#c0392b" if p > 20 else "#2980b9" if p > 10 else "#27ae60" for p in lima["pobreza_total_pct"]]
    ax.barh(lima["distrito"], lima["pobreza_total_pct"], color=colors, edgecolor="black", linewidth=0.3)
    ax.errorbar(
        lima["pobreza_total_pct"],
        range(len(lima)),
        xerr=[lima["pobreza_total_pct"] - lima["ic95_inf"], lima["ic95_sup"] - lima["pobreza_total_pct"]],
        fmt="none",
        ecolor="black",
        elinewidth=0.6,
        capsize=2,
        alpha=0.5,
    )
    ax.axvline(20, color="red", linestyle="--", alpha=0.5, label="Umbral pobreza 20%")
    ax.set_xlabel("Pobreza monetaria (%, midpoint IC95)")
    ax.set_title("Pobreza monetaria distrital — Lima Metropolitana 2018\nFuente: INEI, Mapa de Pobreza")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "01_lima_ranking.png", bbox_inches="tight")
    plt.close()
    print(f"\n[OK] {FIG_DIR}/01_lima_ranking.png")

    # === Figura 2: histograma comparación Lima vs Perú ===
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharex=True)
    axes[0].hist(lima["pobreza_total_pct"], bins=20, color="#3498db", edgecolor="black", alpha=0.8)
    axes[0].set_title(f"Lima Metropolitana (n={len(lima)})")
    axes[0].set_xlabel("Pobreza monetaria (%)")
    axes[0].set_ylabel("N distritos")
    axes[0].axvline(lima["pobreza_total_pct"].median(), color="red", linestyle="--", label=f"Mediana {lima['pobreza_total_pct'].median():.1f}%")
    axes[0].legend()

    axes[1].hist(peru["pobreza_total_pct"], bins=40, color="#e67e22", edgecolor="black", alpha=0.8)
    axes[1].set_title(f"Perú nacional (n={len(peru)})")
    axes[1].set_xlabel("Pobreza monetaria (%)")
    axes[1].axvline(peru["pobreza_total_pct"].median(), color="red", linestyle="--", label=f"Mediana {peru['pobreza_total_pct'].median():.1f}%")
    axes[1].legend()
    fig.suptitle("Distribución de pobreza monetaria distrital — Lima vs Perú", y=1.02)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "02_distribucion_lima_vs_peru.png", bbox_inches="tight")
    plt.close()
    print(f"[OK] {FIG_DIR}/02_distribucion_lima_vs_peru.png")

    # === Figura 3: scatter pobreza vs población ===
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(lima["poblacion_2020"], lima["pobreza_total_pct"], s=120, alpha=0.7, edgecolor="black", color="#9b59b6")
    for _, r in lima.iterrows():
        if r["pobreza_total_pct"] > 18 or r["pobreza_total_pct"] < 2 or r["poblacion_2020"] > 700_000:
            ax.annotate(r["distrito"], (r["poblacion_2020"], r["pobreza_total_pct"]), fontsize=8, alpha=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("Población proyectada 2020 (log)")
    ax.set_ylabel("Pobreza monetaria (%)")
    ax.set_title("Pobreza vs población — Distritos de Lima Metropolitana")
    ax.axhline(20, color="red", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "03_pobreza_vs_poblacion.png", bbox_inches="tight")
    plt.close()
    print(f"[OK] {FIG_DIR}/03_pobreza_vs_poblacion.png")

    # === Figura 4: ancho del IC vs nivel pobreza (calidad estimación INEI) ===
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(lima["pobreza_total_pct"], lima["ic95_width"], s=110, alpha=0.7, color="#16a085", edgecolor="black")
    ax.set_xlabel("Pobreza monetaria (%, midpoint IC95)")
    ax.set_ylabel("Ancho del IC95 (puntos porcentuales)")
    ax.set_title("Incertidumbre de la estimación INEI por distrito de Lima\n(IC más ancho = estimación más ruidosa)")
    ax.axhline(lima["ic95_width"].mean(), color="red", linestyle="--", alpha=0.4, label=f"Media {lima['ic95_width'].mean():.1f} pp")
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "04_incertidumbre_inei.png", bbox_inches="tight")
    plt.close()
    print(f"[OK] {FIG_DIR}/04_incertidumbre_inei.png")

    print(f"\n[OK] 4 figuras generadas en {FIG_DIR}/")


if __name__ == "__main__":
    main()
