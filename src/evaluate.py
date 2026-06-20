"""Evaluación standalone: carga métricas guardadas y genera tabla comparativa.

Uso:
    python src/evaluate.py --metrics-dir results/metrics --output results/comparison.csv
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def main(metrics_dir: str, output_path: str) -> None:
    rows = []
    for js in Path(metrics_dir).glob("*.json"):
        with open(js) as f:
            data = json.load(f)
        rows.append(
            {
                "model": data.get("model", js.stem),
                "n_districts": data.get("n_districts"),
                "mae_mean": round(data.get("mae_mean", float("nan")), 3),
                "mae_std": round(data.get("mae_std", float("nan")), 3),
                "r2_mean": round(data.get("r2_mean", float("nan")), 3),
                "accuracy_mean": round(data.get("accuracy_mean", float("nan")), 3),
                "auc_mean": round(data.get("auc_mean") or float("nan"), 3),
                "n_features": len(data.get("features", [])),
            }
        )

    df = pd.DataFrame(rows).sort_values("mae_mean")
    print("\n=== Tabla comparativa ===\n")
    print(df.to_string(index=False))

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"\nGuardado: {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics-dir", default="results/metrics")
    parser.add_argument("--output", default="results/comparison.csv")
    args = parser.parse_args()
    main(args.metrics_dir, args.output)
