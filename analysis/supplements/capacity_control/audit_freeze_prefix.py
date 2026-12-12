"""Check matched freeze schedules for real-teammate and native-derived policies."""

import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from math import isclose
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_ARCHIVE = ROOT.parent.parent
if not (DEFAULT_ARCHIVE / "model_index.csv").is_file():
    DEFAULT_ARCHIVE /= "COMP4900_Paper_Complete_Archive"
HORIZON = 450
FREEZE_DURATION = 5
SCENE_BASE = 3_000_000
FREEZE_BASE = 3_500_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def seed_pairs(offsets, count):
    scene_start = SCENE_BASE + offsets["episode_seed_offset"]
    freeze_start = FREEZE_BASE + offsets["freeze_seed_offset"]
    return tuple((scene_start + i, freeze_start + i) for i in range(count))


def case_key(row):
    return (row["method"], int(row["training_seed"]), float(row["probability"]),
            int(row["episode_seed"]), int(row["freeze_seed"]))


def check_manifest(directory, methods, seed, rates, pairs, frames):
    manifest = read_json(directory / "manifest.json")
    policies = manifest["policies"]
    actual = (manifest["status"], manifest["split"], manifest["learning"],
              manifest["deterministic_action"], manifest["evaluation_freeze_rng_scheme"],
              manifest["freeze_duration_override"], manifest["episodes_per_condition"],
              manifest["completed_episodes"], tuple(manifest["probabilities"]))
    expected = ("complete", "test", False, "TanhNormal.deterministic_sample",
                "sha256-run-row-domain-v1", None, len(pairs),
                len(pairs) * len(methods) * len(rates), tuple(rates))
    require(actual == expected, f"Unexpected evaluation manifest at {directory}: {actual!r}")
    require(Counter(policy["method"] for policy in policies) == Counter(methods),
            f"Wrong manifest policies at {directory}")
    require(tuple((row["episode_seed"], row["freeze_seed"]) for row in manifest["seeds"]) == pairs,
            f"Wrong manifest seed order or coverage at {directory}")
    for policy in policies:
        signature = policy["training_signature"]
        require((policy["policy_type"], policy["training_seed"], signature["frames"],
                 signature["max_steps"], signature["freeze_duration"]) ==
                ("trained", seed, frames, HORIZON, FREEZE_DURATION),
                f"Wrong policy metadata at {directory}: {policy['method']}")


def load_run(directory, methods, seed, rates, pairs, frames):
    check_manifest(directory, methods, seed, rates, pairs, frames)
    pair_indices = {pair: index for index, pair in enumerate(pairs)}
    require(len(pair_indices) == len(pairs), f"Duplicate planned seed pair at {directory}")
    expected = {(method, seed, rate, *pair) for method, rate, pair in product(methods, rates, pairs)}
    episodes = {}
    for row in read_csv(directory / "episodes.csv"):
        key = case_key(row)
        require(key in expected and key not in episodes and int(row["episode"]) == pair_indices[key[-2:]],
                f"Unexpected or duplicate episode key at {directory}: {key}")
        steps, frozen = int(row["steps"]), int(row["frozen_steps"])
        outcome = row["outcome"]
        require(1 <= steps <= HORIZON and 0 <= frozen <= steps and
                outcome in {"success", "failure", "timeout"} and (outcome != "timeout" or steps == HORIZON),
                f"Invalid episode outcome or step count at {directory}: {key}")
        require(isclose(frozen / steps, float(row["frozen_fraction"]), abs_tol=1e-7),
                f"Wrong frozen fraction at {directory}: {key}")
        episodes[key] = steps, frozen
    require(episodes.keys() == expected, f"Wrong episode row coverage at {directory}")

    logged = defaultdict(list)
    for row in read_csv(directory / "recoveries.csv"):
        key = case_key(row)
        require(key in episodes and int(row["episode"]) == pair_indices[key[-2:]],
                f"Recovery row without its episode at {directory}: {key}")
        logged[key].append((int(row["start_step"]), int(row["agent"])))

    checked = {}
    for key, (end, frozen) in episodes.items():
        schedule = tuple(sorted(logged[key]))
        require(all(1 <= start <= end and 0 <= agent < 3 for start, agent in schedule),
                f"Invalid freeze start or agent at {directory}: {key}")
        require(all(b[0] - a[0] >= FREEZE_DURATION for a, b in zip(schedule, schedule[1:])),
                f"Overlapping freeze events at {directory}: {key}")
        require(key[2] != 0.0 or not schedule, f"Freeze event in a clean case at {directory}: {key}")
        require(sum(min(FREEZE_DURATION, end - start + 1) for start, _ in schedule) == frozen,
                f"Frozen-step total does not match logged events at {directory}: {key}")
        checked[key] = end, frozen, schedule
    return checked


def matched_counts(original, control, context):
    counts = Counter()
    for key, (control_end, control_frozen, control_schedule) in control.items():
        require(key in original, f"No original episode for {context}: {key}")
        real_end, real_frozen, real_schedule = original[key]
        cutoff = min(real_end, control_end)
        real_prefix = tuple(event for event in real_schedule if event[0] <= cutoff)
        control_prefix = tuple(event for event in control_schedule if event[0] <= cutoff)
        require(real_prefix == control_prefix,
                f"Freeze prefixes differ for {context}: {key}, common end {cutoff}")
        counts.update(matched_episodes=1, matched_positive_rate_episodes=int(key[2] > 0.0),
                      real_events=len(real_schedule), control_events=len(control_schedule),
                      common_prefix_events=len(real_prefix), real_frozen_steps=real_frozen,
                      control_frozen_steps=control_frozen)
    return counts


def audit(archive, evaluation, protocol, seeds):
    evidence = archive / "evidence"
    primary_protocol = evidence / "raw_evaluations" / "unified_original" / "protocol.json"
    if not primary_protocol.is_file():
        primary_protocol = evidence / "unified_protocol" / "protocol.json"
    primary = read_json(primary_protocol)
    extension = read_json(evidence / "seed_extension" / "protocol.json")
    second = read_json(evidence / "scene_followup" / "protocol.json")
    primary_paths = {seed: (name, lock) for name, lock in
                     (("unified_original", primary), ("unified_extension", extension))
                     for seed in lock["training_seeds"]}
    methods = protocol["methods"]
    require(set(protocol["panels"]) == {"primary_first50", "second"}, "Unknown capacity-control panel names")
    require(set(seeds) <= set(primary_paths) and set(seeds) <= set(second["training_seeds"]),
            "Missing archived reference runs for selected training seeds")
    frames = protocol["training_frames"]
    size = protocol["episodes_per_checkpoint_panel_rate"]
    rates = protocol["test_probabilities"]
    totals, by_panel = Counter(), {}
    for panel, offsets in protocol["panels"].items():
        pairs = seed_pairs(offsets, size)
        panel_counts = Counter()
        for seed in seeds:
            if panel == "second":
                second_pairs = seed_pairs(second, second["episodes_per_checkpoint_and_rate"])
                require(pairs == second_pairs and rates == second["probabilities"],
                        "The control second panel does not match the archived second panel")
                base = evidence / "scene_followup" / "results" / f"seed_{seed}" / "test"
                original = load_run(base, second["methods"], seed, rates, second_pairs, frames)
            for method in methods:
                if panel == "primary_first50":
                    group, lock = primary_paths[seed]
                    primary_pairs = tuple(zip(lock["seeds"], lock["freeze_seeds"], strict=True))
                    require(pairs == primary_pairs[:size] and set(rates) <= set(lock["probabilities"]),
                            "The control primary panel does not match the archived primary prefix")
                    base = evidence / "raw_evaluations" / group / f"{method}{seed}" / "test"
                    original = load_run(base, (method,), seed, lock["probabilities"], primary_pairs, frames)
                control_dir = evaluation / f"{method}{seed}" / panel / "test"
                control = load_run(control_dir, (method,), seed, rates, pairs, frames)
                panel_counts.update(matched_counts(original, control, (panel, method, seed)))
        by_panel[panel] = dict(panel_counts)
        totals.update(panel_counts)
    require(totals["matched_episodes"] == len(seeds) * len(methods) * len(rates) * size * len(by_panel),
            "Wrong audit coverage")
    return {"training_seeds": list(seeds), "test_probabilities": rates, "total": dict(totals),
            "by_panel": by_panel,
            "check": "Matched event starts and robot IDs through the earlier stopping time; reconstructed frozen-step counts for each arm through its own stopping time."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--evaluation", type=Path, default=ROOT / "evaluations")
    parser.add_argument("--seeds", type=int, nargs="+", help="Defaults to every seed in the locked control protocol")
    parser.add_argument("--output", type=Path, help="New JSON file for audit counts")
    args = parser.parse_args()
    protocol = read_json(ROOT / "protocol.json")
    seeds = args.seeds if args.seeds is not None else protocol["training_seeds"]
    if len(set(seeds)) != len(seeds) or not set(seeds) <= set(protocol["training_seeds"]):
        parser.error("Choose distinct seeds from the locked control protocol.")
    result = audit(args.archive.resolve(), args.evaluation.resolve(), protocol, sorted(seeds))
    report = json.dumps(result, indent=2)
    if args.output is not None:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
