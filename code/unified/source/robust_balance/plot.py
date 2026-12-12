"""Return and success curves; variability is across independent training seeds."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_summaries(rows, output_dir):
    """Plot means with +/- one sample SD; one seed has no uncertainty band."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    figure, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    colors = {"A": "#4477AA", "B": "#EE6677", "C": "#228833", "D": "#AA3377"}
    probabilities = sorted({float(row["probability"]) for row in rows})
    try:
        for method in sorted({row["method"] for row in rows}):
            selected = sorted((row for row in rows if row["method"] == method),
                              key=lambda row: float(row["probability"]))
            x = [float(row["probability"]) for row in selected]
            reference = method.endswith("_untrained")
            label = method.replace("_untrained", " (untrained)")
            for axis, metric in zip(axes, ("mean_return", "success_rate")):
                y = [float(row[f"{metric}_mean"]) for row in selected]
                deviation = [row[f"{metric}_std"] for row in selected]
                color = colors.get(method.split("_")[0])
                axis.plot(x, y, marker="o", linestyle="--" if reference else "-",
                          label=label, color=color)
                valid = [value is not None and value != "" for value in deviation]
                if any(valid):
                    low = [value - float(sd) if ok else float("nan")
                           for value, sd, ok in zip(y, deviation, valid)]
                    high = [value + float(sd) if ok else float("nan")
                            for value, sd, ok in zip(y, deviation, valid)]
                    axis.fill_between(x, low, high, alpha=0.15, color=color)
        for axis, label in zip(axes, ("Mean team episode return", "Success rate")):
            axis.set_xlabel("Freeze event trigger probability p")
            axis.set_ylabel(label)
            axis.set_xticks(probabilities, labels=[f"{p:g}" for p in probabilities],
                           rotation=45, ha="right")
            axis.grid(alpha=0.25)
        axes[1].set_ylim(-0.03, 1.03)
        if rows:
            axes[0].legend(fontsize="small")
        figure.suptitle("Shading: +/-1 SD across independent seeds; absent for one seed", fontsize=10)
        paths = [output / "performance.png", output / "performance.pdf"]
        for path in paths:
            figure.savefig(path, dpi=180)
        return paths
    finally:
        plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    with args.summary.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    plot_summaries(rows, args.output_dir or args.summary.parent)


if __name__ == "__main__":
    main()
