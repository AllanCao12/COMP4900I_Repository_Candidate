"""Verify the archived controlled data and regenerate the five-seed tables."""

import argparse
import csv
from collections import Counter
from pathlib import Path
from statistics import mean, median, stdev


METHODS = "ABCD"
RATES = (0.0, 0.05, 0.10, 0.20)
SEEDS = range(5)
OUTCOMES = ("success", "failure", "timeout")
COMPARISONS = (("B", "A"), ("D", "C"), ("C", "A"), ("D", "B"))
DEADLINES = (200, 250, 300, 350, 400, 450)
EPISODES_PER_CELL = 100


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def condition(row):
    return row["method"], int(row["training_seed"]), float(row["probability"])


def scene(row):
    return int(row["episode_seed"]), int(row["freeze_seed"])


def load_verified_episodes(evidence):
    combined = read_csv(evidence / "seed_extension" / "controlled_episodes_8000.csv")
    raw = []
    expected_cells = {(m, s, p) for m in METHODS for s in SEEDS for p in RATES}
    for method in METHODS:
        for seed in SEEDS:
            source = "unified_original" if seed < 3 else "unified_extension"
            path = evidence / "raw_evaluations" / source / f"{method}{seed}" / "test" / "episodes.csv"
            rows = read_csv(path)
            if {condition(row) for row in rows} != {(method, seed, p) for p in RATES}:
                raise ValueError(f"Unexpected method, training seed, or probability in {path}")
            raw.extend(rows)

    def order(row):
        return condition(row), scene(row)

    if len(combined) != 8000 or sorted(combined, key=order) != sorted(raw, key=order):
        raise ValueError("The combined 8,000 rows do not match the raw episode records")

    batches = {key: {} for key in sorted(expected_cells)}
    for row in combined:
        key = condition(row)
        pair = scene(row)
        steps = int(row["steps"])
        frozen = int(row["frozen_steps"])
        outcome = row["outcome"]
        if (
            key not in batches or pair in batches[key]
            or not 1 <= steps <= DEADLINES[-1] or not 0 <= frozen <= steps
            or outcome not in OUTCOMES or (outcome == "timeout" and steps != DEADLINES[-1])
        ):
            raise ValueError(f"Invalid episode record {key}, {pair}")
        batches[key][pair] = row

    panel = {(seed, seed + 500_000) for seed in range(3_081_743, 3_081_843)}
    if any(set(rows) != panel for rows in batches.values()):
        raise ValueError("Each condition must use the same 100 matched scene/freeze seed pairs")
    return batches


def episode_counts(rows):
    counts = Counter(row["outcome"] for row in rows)
    return {
        "n": len(rows),
        "success": counts["success"],
        "floor_failure": counts["failure"],
        "timeout": counts["timeout"],
    }


def completion_timing(rows):
    finish_steps = [int(row["steps"]) for row in rows if row["outcome"] == "success"]
    return {
        **episode_counts(rows),
        **{f"success_by_{step}": sum(steps <= step for steps in finish_steps) for step in DEADLINES},
        "median_success_steps": median(finish_steps) if finish_steps else "",
    }


def summarize(batches):
    per_seed = {}
    timing = []
    for (method, seed, rate), lookup in batches.items():
        rows = list(lookup.values())
        counts = episode_counts(rows)
        labels = {"method": method, "seed": seed, "p": rate}
        per_seed[method, seed, rate] = {
            **labels,
            **counts,
            "success_pct": 100 * counts["success"] / counts["n"],
            "team_return": mean(float(row["team_return"]) for row in rows),
            "frozen_fraction": mean(float(row["frozen_fraction"]) for row in rows),
        }
        timing.append({**labels, **completion_timing(rows)})

    summary = []
    for method in METHODS:
        for rate in RATES:
            labels = {"method": method, "p": rate}
            seed_rows = [per_seed[method, seed, rate] for seed in SEEDS]
            episodes = [row for seed in SEEDS for row in batches[method, seed, rate].values()]
            success = [row["success_pct"] for row in seed_rows]
            returns = [row["team_return"] for row in seed_rows]
            summary.append({
                **labels,
                **episode_counts(episodes),
                "success_mean_pct": mean(success),
                "success_sd_pp": stdev(success),
                "return_mean": mean(returns),
                "return_sd": stdev(returns),
                "frozen_fraction": mean(row["frozen_fraction"] for row in seed_rows),
            })
            timing.append({"method": method, "seed": "pooled", "p": rate, **completion_timing(episodes)})
    return per_seed, summary, timing


def contrasts(per_seed):
    summary = []
    for rate in RATES:
        differences = {
            f"{new}-{ref}": [
                per_seed[new, seed, rate]["success_pct"] - per_seed[ref, seed, rate]["success_pct"]
                for seed in SEEDS
            ]
            for new, ref in COMPARISONS
        }
        differences["(D-C)-(B-A)"] = [d - b for d, b in zip(differences["D-C"], differences["B-A"])]
        for label, values in differences.items():
            summary.append({
                "contrast": label,
                "p": rate,
                **{f"seed{seed}_pp": value for seed, value in enumerate(values)},
                "original_mean_pp": mean(values[:3]),
                "new_mean_pp": mean(values[3:]),
                "mean_pp": mean(values),
                "sd_pp": stdev(values),
            })
    return summary


def outcome_row(label, rate, seed, counts):
    gains = sum(counts[outcome, "success"] for outcome in OUTCOMES[1:])
    losses = sum(counts["success", outcome] for outcome in OUTCOMES[1:])
    return {
        "contrast": label,
        "p": rate,
        "seed": seed,
        "n": sum(counts.values()),
        "success_gains": gains,
        "success_losses": losses,
        "net_successes": gains - losses,
        **{f"{before}_to_{after}": counts[before, after] for before in OUTCOMES for after in OUTCOMES},
    }


def paired_outcomes(batches):
    output = []
    for new, ref in COMPARISONS:
        label = f"{new}-{ref}"
        for rate in RATES:
            pooled = Counter()
            for seed in SEEDS:
                before = batches[ref, seed, rate]
                after = batches[new, seed, rate]
                counts = Counter((before[pair]["outcome"], after[pair]["outcome"]) for pair in before)
                output.append(outcome_row(label, rate, seed, counts))
                pooled.update(counts)
            output.append(outcome_row(label, rate, "pooled", pooled))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, help="Defaults to evidence/seed_extension in the archive")
    args = parser.parse_args()
    evidence = args.archive / "evidence"
    output = args.output or evidence / "seed_extension"
    batches = load_verified_episodes(evidence)
    per_seed, summary, timing = summarize(batches)
    files = {
        "five_seed_per_seed.csv": list(per_seed.values()),
        "five_seed_summary.csv": summary,
        "five_seed_paired_contrasts.csv": contrasts(per_seed),
        "five_seed_paired_outcomes.csv": paired_outcomes(batches),
        "five_seed_completion_timing.csv": timing,
    }
    output.mkdir(parents=True, exist_ok=True)
    for filename, rows in files.items():
        write_csv(output / filename, rows)
    print(f"Verified 8,000 matched records ({EPISODES_PER_CELL} per method, seed, and rate), wrote {len(files)} tables to {output}")


if __name__ == "__main__":
    main()
