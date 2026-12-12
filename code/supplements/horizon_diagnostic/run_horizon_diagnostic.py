"""Rerun fixed archived policies to step 500 and audit their 450-step prefixes."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import replace
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
ARCHIVE_DEFAULT = ROOT.parent.parent
if not (ARCHIVE_DEFAULT / "model_index.csv").is_file():
    ARCHIVE_DEFAULT /= "COMP4900_Paper_Complete_Archive"
PROTOCOL_PATH = ROOT / "protocol.json"
PROTOCOL = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
SOURCE = Path("code/unified/source/robust_balance")
OLD_LIMIT = PROTOCOL["archived_horizon"]
NEW_LIMIT = PROTOCOL["extended_horizon"]
RATE = PROTOCOL["freeze_probability"]
FREEZE_STEPS = PROTOCOL["freeze_duration"]
FRAME_BUDGET = PROTOCOL["training_frames"]
ENDPOINTS = ("success", "failure", "timeout")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def signature(archive):
    return {
        "protocol_sha256": digest(PROTOCOL_PATH),
        "runner_sha256": digest(Path(__file__)),
        "model_index_sha256": digest(archive / "model_index.csv"),
        "evaluator_sha256": digest(archive / SOURCE / "evaluate.py"),
        "environment_sha256": digest(archive / SOURCE / "environment.py"),
        "scheduler_sha256": digest(archive / SOURCE / "freeze.py"),
    }


def design(smoke):
    if smoke:
        return ("A",), (0,), 5
    return PROTOCOL["methods"], PROTOCOL["training_seeds"], PROTOCOL["episodes_per_checkpoint_and_panel"]


def scenario_pairs(panel, episodes):
    offsets = PROTOCOL["panels"][panel]
    scene = 3000000 + offsets["episode_seed_offset"]
    freeze = 3500000 + offsets["freeze_seed_offset"]
    return {(scene + index, freeze + index) for index in range(episodes)}


def case_key(row):
    return row["method"], int(row["training_seed"]), int(row["episode_seed"]), int(row["freeze_seed"])


def run_worker(archive, output, panel, seed, smoke):
    sys.path[:0] = [str(archive), str((archive / SOURCE).parent)]
    import torch
    from run_model import files, index
    from robust_balance import evaluate, plot

    torch.set_num_threads(1)
    methods, _, episodes = design(smoke)
    entries = [index[PROTOCOL["checkpoint_group"], f"{method}{seed}"] for method in methods]
    assert all(int(entry["frames"]) == FRAME_BUDGET for entry in entries)
    checkpoints = [files(entry) for entry in entries]
    cutoff_rows = []
    base_environment = evaluate.RobustBalanceEnv

    class PrefixEnvironment(base_environment):
        def reset(self, indices=None, *, seed=None, freeze_seed=None):
            self.case_seeds = seed, freeze_seed
            return super().reset(indices, seed=seed, freeze_seed=freeze_seed)

        def step(self, action):
            transition = super().step(action)
            step = int(self.steps.item())
            if step == OLD_LIMIT or (step < OLD_LIMIT and transition.done.item()):
                case = "timeout"
                if transition.failure.item():
                    case = "failure"
                elif transition.success.item():
                    case = "success"
                cutoff_rows.append(dict(method=self.config.method, training_seed=self.config.seed,
                                        episode_seed=self.case_seeds[0], freeze_seed=self.case_seeds[1],
                                        steps=step, outcome=case, team_return=float(self.episode_return.item()),
                                        frozen_steps=int(self.frozen_steps.item())))
            return transition

    def with_extended_horizon(config, **updates):
        assert config.max_steps == OLD_LIMIT and config.freeze_duration == FREEZE_STEPS
        return replace(config, max_steps=NEW_LIMIT, **updates)

    offsets = PROTOCOL["panels"][panel]
    with (patch.object(evaluate, "replace", with_extended_horizon),
          patch.object(evaluate, "RobustBalanceEnv", PrefixEnvironment),
          patch.object(plot, "plot_summaries")):
        result = evaluate.evaluate_checkpoints(
            checkpoints, output / panel / f"seed_{seed}", episodes=episodes,
            probabilities=(RATE,), split="test", device="cpu",
            episode_seed=offsets["episode_seed_offset"], freeze_seed=offsets["freeze_seed_offset"],
        )
    destination = Path(result["output_dir"])
    assert len(cutoff_rows) == len(result["episodes"]) == len(methods) * episodes
    write_csv(destination / "archived_cutoff_prefix.csv", cutoff_rows)
    manifest = destination / "manifest.json"
    details = json.loads(manifest.read_text(encoding="utf-8"))
    details.update(signature(archive), evaluation_horizon=NEW_LIMIT, training_horizon=OLD_LIMIT,
                   cpu_threads=torch.get_num_threads(), checkpoints={entry["method"]: {
                       "checkpoint_sha256": entry["sha256"], "config_sha256": entry["config_sha256"],
                   } for entry in entries})
    write_json(manifest, details)
    print(f"{panel} seed {seed}: recorded {len(cutoff_rows)} matched cutoff prefixes.", flush=True)


def archived_rows(archive, panel, methods, seed, pairs):
    data = archive / "evidence"
    if panel == "second":
        folders = [data / "scene_followup" / "results" / f"seed_{seed}" / "test"]
    else:
        dataset = "unified_original" if seed < 3 else "unified_extension"
        folders = [data / "raw_evaluations" / dataset / f"{method}{seed}" / "test" for method in methods]

    def selected(name):
        for folder in folders:
            for row in read_csv(folder / name):
                method, _, scene, freeze = case_key(row)
                if method in methods and float(row["probability"]) == RATE and (scene, freeze) in pairs:
                    yield row

    return list(selected("episodes.csv")), list(selected("recoveries.csv"))


def episode_index(rows, expected):
    index = {case_key(row): row for row in rows}
    assert len(index) == len(rows) and set(index) == expected
    return index


def event_index(rows, cases):
    index = defaultdict(list)
    for row in rows:
        key = case_key(row)
        assert key in cases and float(row["probability"]) == RATE
        index[key].append(row)
    for key, events in index.items():
        events.sort(key=lambda event: int(event["start_step"]))
        end = int(cases[key]["steps"])
        starts = [int(event["start_step"]) for event in events]
        assert all(1 <= start <= end for start in starts)
        assert all(second - first >= FREEZE_STEPS for first, second in zip(starts, starts[1:]))
        assert all(0 <= int(event["agent"]) < 3 for event in events)
    return index


def event_prefix(events, cutoff):
    return [(start, int(event["agent"])) for event in events
            if (start := int(event["start_step"])) <= cutoff]


def sum_frozen_steps(events, cutoff):
    return sum(min(FREEZE_STEPS, cutoff - start + 1) for start, _ in event_prefix(events, cutoff))


def verify_case(panel, key, old, new, prefix, old_events, new_events):
    cutoff, end = int(old["steps"]), int(new["steps"])
    before, after = old["outcome"], new["outcome"]
    assert float(old["probability"]) == float(new["probability"]) == RATE, key
    assert before in ENDPOINTS and after in ENDPOINTS and 1 <= cutoff <= OLD_LIMIT, key
    assert (before != "timeout" or cutoff == OLD_LIMIT) and (after != "timeout" or end == NEW_LIMIT), key
    assert 1 <= end <= NEW_LIMIT and int(prefix["steps"]) == cutoff and prefix["outcome"] == before, key
    assert math.isclose(float(prefix["team_return"]), float(old["team_return"]), rel_tol=0,
                        abs_tol=PROTOCOL["return_absolute_tolerance"]), key
    assert math.isfinite(float(new["team_return"])), key
    assert int(prefix["frozen_steps"]) == int(old["frozen_steps"]) == sum_frozen_steps(old_events, cutoff), key
    assert int(new["frozen_steps"]) == sum_frozen_steps(new_events, end), key
    early_events = event_prefix(new_events, cutoff)
    assert event_prefix(old_events, cutoff) == early_events, key
    if before == "timeout":
        assert end > OLD_LIMIT, key
    else:
        assert (after, end) == (before, cutoff) and float(new["team_return"]) == float(prefix["team_return"]), key
        assert new_events == old_events, key
    return dict(panel=panel, method=key[0], training_seed=key[1], episode_seed=key[2], freeze_seed=key[3],
                outcome_450=before, steps_450=cutoff, return_450=old["team_return"],
                frozen_steps_450=old["frozen_steps"], matched_early_events=len(early_events),
                outcome_500=after, steps_500=end, return_500=new["team_return"],
                frozen_steps_500=new["frozen_steps"], prefix_return=prefix["team_return"],
                prefix_frozen_steps=prefix["frozen_steps"])


def tally(rows, dimensions):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[dimension] for dimension in dimensions)].append(row)
    series = []
    for key, cases in sorted(groups.items()):
        old = Counter(case["outcome_450"] for case in cases)
        later = Counter(case["outcome_500"] for case in cases if case["outcome_450"] == "timeout")
        assert sum(later.values()) == old["timeout"]
        series.append(dict(zip(dimensions, key), evaluations=len(cases),
                           success_by_450=old["success"], floor_by_450=old["failure"], timeout_at_450=old["timeout"],
                           timeout_to_success=later["success"], timeout_to_floor=later["failure"],
                           still_timeout_at_500=later["timeout"]))
    return series


def summarize(archive, output, smoke):
    methods, seeds, episodes = design(smoke)
    expected_signature = signature(archive)
    model_index = {(row["method"], int(row["training_seed"])): row
                   for row in read_csv(archive / "model_index.csv") if row["experiment"] == PROTOCOL["checkpoint_group"]}
    recorded = []
    for panel in PROTOCOL["panels"]:
        pairs = scenario_pairs(panel, episodes)
        for seed in seeds:
            folder = output / panel / f"seed_{seed}" / "test"
            manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            assert all(manifest[key] == value for key, value in expected_signature.items()), folder
            assert manifest["status"] == "complete" and manifest["learning"] is False, folder
            assert manifest["deterministic_action"] == "TanhNormal.deterministic_sample", folder
            assert manifest["freeze_duration_override"] is None and manifest["probabilities"] == [RATE], folder
            assert manifest["training_horizon"] == OLD_LIMIT and manifest["evaluation_horizon"] == NEW_LIMIT, folder
            assert manifest["cpu_threads"] == 1 and manifest["completed_episodes"] == len(methods) * episodes, folder
            assert manifest["episodes_per_condition"] == episodes, folder
            assert {(row["episode_seed"], row["freeze_seed"]) for row in manifest["seeds"]} == pairs, folder
            assert Counter(policy["method"] for policy in manifest["policies"]) == Counter(methods), folder
            for policy in manifest["policies"]:
                settings = policy["training_signature"]
                model = model_index[policy["method"], seed]
                assert manifest["checkpoints"][policy["method"]] == {
                    "checkpoint_sha256": model["sha256"], "config_sha256": model["config_sha256"],
                }, folder
                assert policy["training_seed"] == seed and policy["policy_type"] == "trained", folder
                assert settings["frames"] == FRAME_BUDGET and settings["max_steps"] == OLD_LIMIT, folder
                assert settings["freeze_duration"] == FREEZE_STEPS, folder
            expected = {(method, seed, scene, freeze) for method in methods for scene, freeze in pairs}
            old_rows, old_log = archived_rows(archive, panel, methods, seed, pairs)
            old_cases = episode_index(old_rows, expected)
            new_cases = episode_index(read_csv(folder / "episodes.csv"), expected)
            prefixes = episode_index(read_csv(folder / "archived_cutoff_prefix.csv"), expected)
            old_events = event_index(old_log, old_cases)
            new_events = event_index(read_csv(folder / "recoveries.csv"), new_cases)
            for key in sorted(expected):
                recorded.append(verify_case(panel, key, old_cases[key], new_cases[key], prefixes[key],
                                            old_events[key], new_events[key]))
    assert len(recorded) == len(PROTOCOL["panels"]) * len(methods) * len(seeds) * episodes
    write_csv(output / "matched_episodes.csv", recorded)
    write_csv(output / "per_seed.csv", tally(recorded, ("panel", "method", "training_seed")))
    write_csv(output / "per_panel_method.csv", tally(recorded, ("panel", "method")))
    write_csv(output / "per_panel.csv", tally(recorded, ("panel",)))
    write_csv(output / "overall.csv", tally(recorded, ()))
    print(f"Verified {len(recorded)} archived prefixes and categorized all timeout extensions.")


def start_runs(archive, output, smoke, workers):
    _, seeds, _ = design(smoke)
    output.mkdir(parents=True, exist_ok=False)
    env = os.environ | {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}

    def start(panel, seed):
        command = [sys.executable, "-B", str(Path(__file__)), "--archive", str(archive), "worker",
                   str(output), panel, str(seed)]
        if smoke:
            command.append("--smoke")
        subprocess.run(command, env=env, check=True)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs = [pool.submit(start, panel, seed) for panel in PROTOCOL["panels"] for seed in seeds]
        for job in jobs:
            job.result()
    summarize(archive, output, smoke)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE_DEFAULT)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "smoke", "summarize", "worker"):
        command = commands.add_parser(name)
        command.add_argument("output", type=Path)
        if name in ("run", "smoke"):
            command.add_argument("--workers", type=int, default=4)
        if name in ("summarize", "worker"):
            command.add_argument("--smoke", action="store_true")
        if name == "worker":
            command.add_argument("panel", choices=PROTOCOL["panels"])
            command.add_argument("seed", type=int, choices=PROTOCOL["training_seeds"])
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    if args.command == "worker":
        run_worker(archive, output, args.panel, args.seed, args.smoke)
    elif args.command == "summarize":
        summarize(archive, output, args.smoke)
    else:
        start_runs(archive, output, args.command == "smoke", args.workers)


if __name__ == "__main__":
    main()
