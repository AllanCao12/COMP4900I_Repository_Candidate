"""Audit endpoints and tabulate support confirmation over the observed window."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean

from run_isolated_freeze import END, INPUTS, PERSISTENCE, PROTOCOL, RELEASE, START, cases, read_csv, require, write_csv


MILESTONES = (5, 10, 15, END - RELEASE + 1)


def verify_endpoint(row):
    stop = int(row["steps_observed"])
    latency = int(row["confirmation_latency"]) if row["confirmation_latency"] else None
    active = int(row["pre_event_active"])
    require(active == (stop >= START), f"Invalid at-risk classification: {row}")
    require(bool(latency) == bool(int(row["confirmed_support"])), f"Invalid confirmation latency: {row}")
    if latency is not None:
        require(PERSISTENCE <= latency <= stop - RELEASE + 1, f"Impossible confirmation: {row}")
    outcome = row["terminal_outcome"]
    require(outcome in ("floor", "goal", "") and (int(row["terminal_step"]) == stop if outcome else stop == END),
            f"Invalid episode outcome: {row}")
    if not active:
        expected = f"pre_event_{outcome}"
    elif latency:
        expected = "confirmed_support"
    elif outcome:
        expected = f"{outcome}_before_confirmation"
    else:
        expected = "window_ended"
    require(row["support_endpoint"] == expected, f"Inconsistent endpoint: {row}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    path = args.results
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    require(manifest["status"] == "complete", "The selected training-seed matrix is incomplete")
    seeds = manifest["seeds"]
    cases_count = len(list(cases(manifest["smoke"])))
    seed_rows, aggregate_rows = [], []
    for method in PROTOCOL["methods"]:
        by_time = defaultdict(list)
        for seed in seeds:
            groups = {}
            for kind in INPUTS:
                rows = read_csv(path / f"{method}{seed}-{kind}.csv")
                for row in rows:
                    verify_endpoint(row)
                groups[kind] = {(int(row["case"]), row["branch"]): row for row in rows}
            eligible = [case for case in range(cases_count)
                        if all(int(groups[kind][case, branch]["pre_event_active"])
                               for kind in INPUTS for branch in ("fault", "sham"))]
            for time in MILESTONES:
                counts = {f"{kind}_{branch}": sum(0 < int(groups[kind][case, branch]["confirmation_latency"] or 0) <= time
                                                for case in eligible)
                          for kind in INPUTS for branch in ("fault", "sham")}
                real_pp = 100 * (counts["real_fault"] - counts["real_sham"]) / len(eligible)
                control_pp = 100 * (counts["native_derived_fault"] - counts["native_derived_sham"]) / len(eligible)
                row = {"method": method, "seed": seed, "steps_after_release": time, "paired_layouts": len(eligible), **counts,
                       "real_fault_minus_sham_pp": real_pp, "control_fault_minus_sham_pp": control_pp,
                       "between_input_perturbation_pp": real_pp - control_pp}
                seed_rows.append(row)
                by_time[time].append(row)
        for time, rows in by_time.items():
            aggregate_rows.append({"method": method, "steps_after_release": time, "training_seeds": len(seeds),
                                   **{key: mean(row[key] for row in rows) for key in (
                                       "real_fault_minus_sham_pp", "control_fault_minus_sham_pp", "between_input_perturbation_pp")}})
    write_csv(path / "exploratory_timing_by_seed.csv", seed_rows)
    write_csv(path / "exploratory_timing_across_seeds.csv", aggregate_rows)


if __name__ == "__main__":
    main()
