"""Run the original duration evaluator with archive-local evidence and lock checks."""

import argparse
import csv
import json
from pathlib import Path

import run_duration_stress as original


REQUIRED_CASE_TABLES = (
    "evidence/all_episodes.csv",
    "evidence/seed_extension/controlled_episodes_8000.csv",
)
CASE_TABLES = (
    "evidence/untrained_sanity/test/episodes.csv",
    "evidence/pilot/paired_episodes.csv",
    "evidence/scene_followup/results/seed_*/test/episodes.csv",
    "experiment_supplement/evidence/crossed_scene_freeze/results/crossed_episodes_4000.csv",
    "experiment_supplement/capacity_control/evaluations/*/*/test/episodes.csv",
    "experiment_supplement/horizon_diagnostic/results/matched_episodes.csv",
    "experiment_supplement/isolated_freeze/results/[CD][0-4]-*.csv",
    "experiment_supplement/unified_primary_p001/results/[ABCD][0-4]/test/episodes.csv",
)


def verify_archived_panels(archive):
    """Check disjoint IDs against the named panels shipped with the paper."""
    scenes, streams = map(set, zip(*original.PAIR_BY_INDEX.values()))
    tables = {archive / name for name in REQUIRED_CASE_TABLES}
    tables.update(path for pattern in CASE_TABLES for path in archive.glob(pattern))
    for path in sorted(tables):
        if not path.resolve().is_relative_to(archive):
            raise ValueError(f"Prior panel path escapes the paper archive: {path}")
        with path.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            fields = set(reader.fieldnames or ())
            scene_key = "episode_seed" if "episode_seed" in fields else "scene_seed"
            if not {scene_key, "freeze_seed"}.issubset(fields):
                raise ValueError(f"Missing seed columns in archived panel: {path}")
            for row in reader:
                if int(row[scene_key]) in scenes:
                    raise ValueError(f"Prior scene overlap: {path}")
                if int(row["freeze_seed"]) in streams:
                    raise ValueError(f"Prior freeze-stream overlap: {path}")
    return len(tables)


def verify_result_lock(archive, output):
    """Validate historical SHA-256 fields before reading or rewriting summaries."""
    lock = json.loads((output / "protocol_lock.json").read_text(encoding="utf-8"))
    source = archive / "code" / "unified" / "source" / "robust_balance"
    locked_inputs = {
        "protocol_sha256": original.PROTOCOL_FILE,
        "runner_sha256": Path(original.__file__),
        "checkpoint_index_sha256": archive / "model_index.csv",
        "archived_evaluator_sha256": source / "evaluate.py",
        "archived_scheduler_sha256": source / "freeze.py",
    }
    for field, path in locked_inputs.items():
        if lock.get(field) != original.digest(path):
            raise ValueError(f"Duration result lock mismatch for {field}: {path}")


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--archive", type=Path, default=original.DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=original.ROOT / "results")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--summarize-only", action="store_true")
    args, other = parser.parse_known_args()
    if args.summarize_only and not args.preflight and not {"-h", "--help"}.intersection(other):
        verify_result_lock(args.archive.resolve(), args.output.resolve())
    original.verify_prior_panels = verify_archived_panels
    original.main()


if __name__ == "__main__":
    main()
