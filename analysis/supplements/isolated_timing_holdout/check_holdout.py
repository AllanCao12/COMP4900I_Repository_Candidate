"""Independently recalculate the held-out timing tables from the raw branch CSVs."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def status(row, onset, window):
    confirmation_step = int(row["confirmation_latency"] or 0)
    terminal_step = int(row["terminal_step"] or 0)
    if 1 <= confirmation_step <= window:
        return "confirmation"
    if 1 <= terminal_step <= onset + window + 4:
        return row["terminal_outcome"]
    return "unconfirmed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_path", type=Path)
    args = parser.parse_args()
    result = args.result_path
    beginning = {101: (3094600, 3594600), 201: (3094650, 3594650)}
    fits = {}
    pre_onset = Counter()
    dose = Counter()
    kinds = ("real", "native_derived")
    for data_path in sorted(result.glob("*-*.csv")):
        data = rows(data_path)
        sidecar = json.loads(data_path.with_suffix(".json").read_text(encoding="utf-8"))
        assert sha256(data_path.read_bytes()).hexdigest() == sidecar["episode_records_sha256"]
        assert len(data) == 72 and not sidecar["smoke"]
        method, seed, kind = sidecar["method"], int(sidecar["seed"]), sidecar["input"]
        fit = {(int(row["onset"]), int(row["case"]), row["branch"]): row for row in data}
        assert len(fit) == len(data)
        for onset, (scene_seed, freeze_seed) in beginning.items():
            for case in range(18):
                fault, sham = (fit[onset, case, arm] for arm in ("fault", "sham"))
                for row in (fault, sham):
                    assert (row["method"], int(row["seed"]), row["input"]) == (method, seed, kind)
                    assert int(row["scene_seed"]) == scene_seed + case and int(row["freeze_seed"]) == freeze_seed + case
                    assert int(row["agent"]) == case % 3
                assert fault["prefix_sha256"] == sham["prefix_sha256"] and len(fault["prefix_sha256"]) == 64
                assert fault["pre_event_active"] == sham["pre_event_active"] and int(sham["frozen_steps"]) == 0
                delivered = max(0, min(5, int(fault["steps_observed"]) + 1 - onset))
                assert int(fault["frozen_steps"]) == delivered
                dose[onset, delivered] += 1
                if fault["pre_event_active"] == "0":
                    assert fault["terminal_outcome"] == sham["terminal_outcome"]
                    pre_onset[method, kind, onset, fault["terminal_outcome"]] += 1
        fits[method, seed, kind] = fit
    assert len(fits) == 20
    seed_table = {(row["method"], int(row["seed"]), int(row["onset"]), int(row["post_release_window"])): row
                  for row in rows(result / "paired_by_seed.csv")}
    seed_effects = defaultdict(list)
    pooled = defaultdict(Counter)
    for method in "CD":
        for seed in range(5):
            for onset in beginning:
                eligible = [case for case in range(18) if all(fits[method, seed, kind][onset, case, "sham"]["pre_event_active"] == "1"
                                                            for kind in kinds)]
                for window in (10, 25):
                    row = seed_table[method, seed, onset, window]
                    assert int(row["shared_risk_layouts"]) == len(eligible)
                    contrasts = []
                    key = method, onset, window
                    counts = pooled[key]
                    counts["shared_risk_layout_seed_pairs"] += len(eligible)
                    for kind in kinds:
                        arms = [Counter(status(fits[method, seed, kind][onset, case, arm], onset, window) for case in eligible)
                                for arm in ("fault", "sham")]
                        for arm, outcomes in zip(("fault", "sham"), arms):
                            for outcome in ("confirmation", "floor", "goal", "unconfirmed"):
                                cell = f"{kind}_{arm}_{outcome}"
                                assert int(row[cell]) == outcomes[outcome]
                                counts[cell] += outcomes[outcome]
                        if eligible:
                            contrasts.append(100 * (arms[0]["confirmation"] - arms[1]["confirmation"]) / len(eligible))
                    if eligible:
                        effect = contrasts[0] - contrasts[1]
                        assert abs(float(row["real_minus_native_perturbation_pp"]) - effect) < 1e-9
                        seed_effects[key].append(effect)
                    else:
                        assert row["real_minus_native_perturbation_pp"] == ""
    summary = rows(result / "summary.csv")
    assert len(summary) == 8
    for row in summary:
        key = row["method"], int(row["onset"]), int(row["post_release_window"])
        assert all(int(row[cell]) == count for cell, count in pooled[key].items())
        assert int(row["eligible_training_seeds"]) == len(seed_effects[key])
        assert abs(float(row["real_minus_native_perturbation_pp"]) - mean(seed_effects[key])) < 1e-9 if seed_effects[key] else row["real_minus_native_perturbation_pp"] == ""
        print(f"{key}: N={pooled[key]['shared_risk_layout_seed_pairs']}; effects={seed_effects[key]}")
    print(f"Verified {sum(len(fit) for fit in fits.values())} branches, 720 paired prefixes and 8 independent summary rows.")
    print(f"Pre-onset outcomes across input-specific risks: {dict(pre_onset)}")
    print(f"Dose counts: {dict(dose)}")


if __name__ == "__main__":
    main()
