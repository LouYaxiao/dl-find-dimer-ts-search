"""Plot rotation/translation ForceCalls breakdown for the MB-25 toy benchmark.

Example:
    python scripts/plot_toy_step_breakdown.py \
        --input results/tables/toy_step_breakdown_v3.csv \
        --output results/figures/toy
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/tables/toy_step_breakdown_v3.csv")
    parser.add_argument("--output", default="results/figures/toy")
    parser.add_argument("--cases", nargs="+", default=["R1", "R9", "R25"])
    parser.add_argument("--prefix", default="FigureT4_step_breakdown_stacked")
    args = parser.parse_args()

    csv_path = Path(args.input)
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path)
    required_cols = {"Reaction", "Method", "RotationCalls", "TranslationCalls"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    methods = ["Dimer", "LOR"]
    rot = {m: [] for m in methods}
    tra = {m: [] for m in methods}

    for r in args.cases:
        for m in methods:
            row = df[(df["Reaction"] == r) & (df["Method"] == m)]
            if row.empty:
                raise ValueError(f"Missing data: Reaction={r}, Method={m}")
            rot[m].append(float(row["RotationCalls"].iloc[0]))
            tra[m].append(float(row["TranslationCalls"].iloc[0]))

    x = range(len(args.cases))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar([i - width / 2 for i in x], rot["Dimer"], width, label="Rotation calls (Dimer)")
    ax.bar([i - width / 2 for i in x], tra["Dimer"], width, bottom=rot["Dimer"], label="Translation calls (Dimer)")
    ax.bar([i + width / 2 for i in x], rot["LOR"], width, label="Rotation calls (LOR)")
    ax.bar([i + width / 2 for i in x], tra["LOR"], width, bottom=rot["LOR"], label="Translation calls (LOR)")

    ax.set_xticks(list(x))
    ax.set_xticklabels(args.cases)
    ax.set_ylabel("ForceCalls")
    ax.set_xlabel("Case")
    ax.set_title("Rotation–Translation Breakdown of ForceCalls (Toy PES)")
    ax.legend(ncol=2, fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    pdf_path = out_dir / f"{args.prefix}.pdf"
    png_path = out_dir / f"{args.prefix}.png"
    plt.savefig(pdf_path)
    plt.savefig(png_path, dpi=300)
    plt.close()

    print("Saved:")
    print(pdf_path)
    print(png_path)


if __name__ == "__main__":
    main()
