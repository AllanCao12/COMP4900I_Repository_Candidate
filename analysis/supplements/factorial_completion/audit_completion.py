"""Verify all new evaluation branches, matched freeze prefixes and imported fit logs."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from evaluate_completion import (
    DEFAULT_ARCHIVE, FRAMES, NEW, ROOT, jobs_for, lock_fresh_layouts, panel_pairs,
    panel_spec, read_json, read_rows, sha256, validate_branch, write_json,
)


def verify_fit_logs(archive):
    expected_totals = read_json(
        archive / "evidence/raw_evaluations/unified_original/C0/checkpoint_audit.json"
    )["update_audit"]["totals"]
    results = {}
    for variant, seed in sorted(NEW):
        tag = f"{variant}{seed}"
        path = ROOT / "models" / tag
        fit = read_json(path / "checkpoint_audit.json")
        assert fit["updates"] == expected_totals
        frame_count = 4096
        frames = list(range(frame_count, FRAMES + 1, frame_count))
        assert [int(row["environment_steps"]) for row in read_rows(path / "learning_curve.csv")] == frames
        batches = read_rows(path / "gae_batches.csv")
        assert [int(row["environment_steps"]) for row in batches] == frames
        assert all((row["group"], row["refresh_gae_each_epoch"], row["epoch_records"], row["initial_gae_calls"],
                    row["refresh_calls"], row["actor_steps"], row["critic_steps"]) ==
                   ("agents", "False", "15", "1", "0", "60", "60") for row in batches)
        invariants = read_rows(path / "training_invariants.csv")
        assert Counter((int(row["environment_steps"]), row["phase"]) for row in invariants) == {
            (frame, phase): 1 for frame in frames for phase in ("before_update", "after_update")}
        log_files = ("learning_curve.csv", "gae_batches.csv", "training_invariants.csv", "learning_rate.csv", "train.log")
        results[tag] = {"frame_batches": len(frames), "updates": expected_totals,
                        "log_sha256": {name: sha256(path / name) for name in log_files}}
    return results


def verify_d_primary_extension(archive, seed, suffix):
    archived = archive / "experiment_supplement/independent_replication/evaluation"
    prefix = read_rows(archived / f"D{seed}/primary_first50/test/episodes.csv")
    combined = [*prefix, *suffix.values()]
    spec = panel_spec("primary")
    assert len(combined) == spec["cases"] * len(spec["probabilities"])
    assert all(row["method"] == "D" and int(row["training_seed"]) == seed for row in combined)
    for rate in spec["probabilities"]:
        pairs = {(int(row["episode_seed"]), int(row["freeze_seed"]))
                 for row in combined if float(row["probability"]) == rate}
        assert pairs == set(panel_pairs(spec))


def verify_evaluation(archive, output):
    original = archive / "evidence/raw_evaluations/unified_original"
    reference = read_json(original / "A0/checkpoint_audit.json")
    for method in "BCD":
        original_fit = read_json(original / f"{method}0/checkpoint_audit.json")
        assert original_fit["task"] == {**reference["task"], "method": method}
        assert original_fit["signature"] == reference["signature"]
    jobs = jobs_for("all")
    expected = {(f"{variant}{seed}", panel) for variant, seed, panel in jobs}
    actual = {(path.parent.parent.name, path.parent.name) for path in output.glob("*/*/provenance.json")}
    assert len(jobs) == len(expected) and actual == expected, (expected - actual, actual - expected)
    driver_sha256 = sha256(ROOT / "evaluate_completion.py")
    counts, outcomes, schedules, rng_schemes = Counter(), Counter(), defaultdict(list), set()
    for variant, seed, panel in jobs:
        records, events = validate_branch(archive, output, variant, seed, panel)
        if panel == "primary_suffix50":
            verify_d_primary_extension(archive, seed, records)
        branch = output / f"{variant}{seed}" / panel
        assert read_json(branch / "provenance.json")["driver_sha256"] == driver_sha256
        rng_schemes.add(read_json(branch / "test/manifest.json")["evaluation_freeze_rng_scheme"])
        counts[panel] += len(records)
        for (probability, index), row in records.items():
            case = (probability, int(row["episode_seed"]), int(row["freeze_seed"]))
            schedules[case].append((int(row["steps"]), events[(probability, index)]))
            outcomes[f"{variant}:{panel}:p={probability:g}", row["outcome"]] += 1
    assert rng_schemes == {"sha256-run-row-domain-v1"}
    assert sum(counts.values()) == sum(outcomes.values()) == 2460
    for case, cohort in schedules.items():
        _, longest_schedule = max(cohort, key=lambda record: record[0])
        for stop, events in cohort:
            assert events == [event for event in longest_schedule if event[0] <= stop], (case, stop, events)
    return {"branches": len(jobs), "episodes": sum(counts.values()), "episodes_by_output_panel": dict(counts),
            "episode_schedule_prefixes_checked": sum(map(len, schedules.values())),
            "environment_and_fault_conditions": len(schedules), "freeze_rng_scheme": rng_schemes.pop(),
            "D_primary_prefix_suffix_unions_verified": True,
            "archived_task_configs_match_except_method": True,
            "evaluation_driver_sha256": driver_sha256,
            "counts_by_variant_panel_probability": {key: {outcome: outcomes[key, outcome]
                for outcome in ("success", "failure", "timeout")} for key in sorted({key for key, _ in outcomes})}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--evaluation", type=Path, default=ROOT / "evaluation")
    parser.add_argument("--summary", type=Path, default=ROOT / "audit_summary.json")
    args = parser.parse_args()
    archive = args.archive.resolve()
    result = verify_evaluation(archive, args.evaluation.resolve())
    result["fits"] = verify_fit_logs(archive)
    result["final_fresh_collision_check"] = lock_fresh_layouts(archive)
    write_json(args.summary, result)
    print(f"Audited {result['branches']} branches and {result['episodes']} episode schedule prefixes.", flush=True)


if __name__ == "__main__":
    main()
