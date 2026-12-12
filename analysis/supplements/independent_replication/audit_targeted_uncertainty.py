"""Regenerate the n=5 and targeted n=7 uncertainty summaries."""

import argparse
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--evaluation", type=Path, default=HERE / "evaluation")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    archive, evaluations = args.archive.resolve(), args.evaluation.resolve()
    analysis = archive / "experiment_supplement" / "uncertainty_audit" / "analyze_uncertainty.py"
    command = [sys.executable, "-B", str(analysis), "--archive", str(archive)]
    if args.output is not None:
        command.extend(["--output", str(args.output.resolve())])
    groups = {"": ("A", "B"), "real-": ("D",), "control-": ("N",)}
    panels = {"primary": "primary_first50", "second": "second"}
    for group, methods in groups.items():
        for alias, panel in panels.items():
            command.append(f"--{group}{alias}-extension")
            for method in methods:
                for seed in (5, 6):
                    data = evaluations / f"{method}{seed}" / panel / "test" / "episodes.csv"
                    if not data.is_file():
                        raise FileNotFoundError(data)
                    command.append(str(data))
    subprocess.run(command, cwd=archive, check=True)


if __name__ == "__main__":
    main()
