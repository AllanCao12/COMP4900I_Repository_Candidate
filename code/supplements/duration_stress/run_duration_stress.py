"""Evaluate and audit a fixed-policy, nominal-occupancy-matched duration stress test."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path, PureWindowsPath
from statistics import mean, stdev
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[1]
DEFAULT_ARCHIVE = WORKSPACE / "final" / "COMP4900_Paper_Complete_Archive"
PROTOCOL_FILE = ROOT / "protocol.json"
PROTOCOL = json.loads(PROTOCOL_FILE.read_text(encoding="utf-8"))
ARMS = PROTOCOL["arms"]
METHODS = PROTOCOL["methods"]
SEEDS = PROTOCOL["training_seeds"]
N = PROTOCOL["episodes_per_checkpoint_and_arm"]
HORIZON = PROTOCOL["horizon"]
PAIR_BY_INDEX = {
    i: (PROTOCOL["scene_seed_range"][0] + i, PROTOCOL["freeze_seed_range"][0] + i) for i in range(N)
}


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_prior_panels(archive):
    scenes, streams = map(set, zip(*PAIR_BY_INDEX.values()))
    checked = 0
    for base in (archive.parent, ROOT.parent):
        for path in base.rglob("*episode*.csv"):
            if path.is_relative_to(ROOT):
                continue
            with path.open(newline="", encoding="utf-8-sig") as stream:
                reader = csv.DictReader(stream)
                if reader.fieldnames is None or not {"episode_seed", "freeze_seed"}.issubset(reader.fieldnames):
                    continue
                checked += 1
                for row in reader:
                    if row["episode_seed"] and int(row["episode_seed"]) in scenes:
                        raise ValueError(f"Prior scene overlap: {path}")
                    if row["freeze_seed"] and int(row["freeze_seed"]) in streams:
                        raise ValueError(f"Prior freeze-stream overlap: {path}")
    if not checked:
        raise ValueError("Prior episode panels are unavailable")
    return checked


def get_models(archive):
    sys.path.insert(0, str(archive))
    from run_model import files, index, reset_env, source

    models = {}
    for s in SEEDS:
        models[s] = {}
        for m in METHODS:
            row = index[PROTOCOL["checkpoint_group"], f"{m}{s}"]
            if int(row["frames"]) != PROTOCOL["frames"]:
                raise ValueError(f"Wrong checkpoint budget: {row}")
            models[s][m] = files(row)
    return models, reset_env(), source(PROTOCOL["checkpoint_group"])


def run_seed(output, arm, seed, models, environment, source):
    settings = ARMS[arm]
    directory = output / arm / f"seed_{seed}"
    if directory.exists():
        partial = json.loads((directory / "test" / "manifest.json").read_text(encoding="utf-8"))
        if partial["status"] != "complete":
            raise ValueError(f"An incomplete run exists at {directory}. Preserve it and rerun in a new output.")
        return
    args = [
        sys.executable, "-B", "-m", "robust_balance.evaluate",
        "--checkpoints", *map(str, models[seed].values()), "--output-dir", str(directory),
        "--episodes", str(N), "--probabilities", str(float(Fraction(settings["probability"]))),
        "--freeze-duration", str(settings["duration"]), "--split", PROTOCOL["split"], "--device", "cpu",
        "--episode-seed", str(PROTOCOL["episode_seed_offset"]), "--freeze-seed", str(PROTOCOL["freeze_seed_offset"]),
    ]
    print(f"Starting {arm}, training seed {seed}", flush=True)
    subprocess.run(args, cwd=source, env=environment, check=True)


def expected_streams(rng_scheme):
    import torch

    torch.set_num_threads(1)
    schedules = {}
    for _, stream in PAIR_BY_INDEX.values():
        digest_prefix = hashlib.sha256(f"{rng_scheme}:{stream}:0:event".encode("ascii")).digest()[:8]
        rng = torch.Generator().manual_seed(int.from_bytes(digest_prefix, "little"))
        candidates = [
            (float(torch.rand((), generator=rng)), int(torch.randint(3, (), generator=rng)))
            for _ in range(HORIZON)
        ]
        for arm, settings in ARMS.items():
            trigger_probability = float(torch.tensor(float(Fraction(settings["probability"])), dtype=torch.float32))
            next_eligible = 1
            scheduled = []
            for step, (trigger, agent) in enumerate(candidates, start=1):
                if step >= next_eligible and trigger < trigger_probability:
                    scheduled.append((step, agent))
                    next_eligible = step + settings["duration"]
            schedules[arm, stream] = scheduled
    return schedules


def load_complete_runs(output, models):
    all_rows = []
    totals = Counter()
    rng_scheme = "sha256-run-row-domain-v1"
    schedules = expected_streams(rng_scheme)
    for arm, settings in ARMS.items():
        p = float(Fraction(settings["probability"]))
        length = settings["duration"]
        for seed in SEEDS:
            directory = output / arm / f"seed_{seed}" / PROTOCOL["split"]
            manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
            assert manifest["status"] == "complete" and not manifest["learning"], directory
            assert manifest["deterministic_action"] == "TanhNormal.deterministic_sample", directory
            assert manifest["split"] == PROTOCOL["split"] and manifest["freeze_duration_override"] == length
            assert manifest["evaluation_freeze_rng_scheme"] == rng_scheme
            assert manifest["probabilities"] == [p] and manifest["episodes_per_condition"] == N
            assert manifest["completed_episodes"] == N * len(METHODS)
            assert [(r["episode_seed"], r["freeze_seed"]) for r in manifest["seeds"]] == list(PAIR_BY_INDEX.values())
            assert Counter(m["method"] for m in manifest["policies"]) == Counter(METHODS)
            for policy in manifest["policies"]:
                signature = policy["training_signature"]
                assert policy["training_seed"] == seed and policy["policy_type"] == "trained"
                assert PureWindowsPath(policy["checkpoint"]).name == models[seed][policy["method"]].name
                assert signature["frames"] == PROTOCOL["frames"] and signature["max_steps"] == HORIZON
                assert signature["freeze_duration"] == 5

            def case(row):
                i = int(row["episode"])
                assert i in PAIR_BY_INDEX and int(row["training_seed"]) == seed and float(row["probability"]) == p
                assert (int(row["episode_seed"]), int(row["freeze_seed"])) == PAIR_BY_INDEX[i]
                return row["method"], i

            episodes = read_csv(directory / "episodes.csv")
            assert Counter(map(case, episodes)) == Counter((m, i) for m in METHODS for i in range(N))
            event_log = defaultdict(list)
            for event in read_csv(directory / "recoveries.csv"):
                event_log[case(event)].append((int(event["start_step"]), int(event["agent"])))
            for row in episodes:
                steps, frozen = int(row["steps"]), int(row["frozen_steps"])
                assert row["outcome"] in ("success", "failure", "timeout")
                assert 1 <= steps <= HORIZON and (row["outcome"] != "timeout" or steps == HORIZON)
                assert math.isfinite(float(row["team_return"]))
                expected = [e for e in schedules[arm, int(row["freeze_seed"])] if e[0] <= steps]
                recorded = sorted(event_log.pop(case(row), []))
                assert recorded == expected, (arm, seed, case(row))
                assert frozen == sum(min(length, steps - step + 1) for step, _ in recorded)
                assert math.isclose(frozen / steps, float(row["frozen_fraction"]), rel_tol=0, abs_tol=1e-7)
                totals[arm] += len(recorded)
                all_rows.append({"arm": arm, "duration": length, "freeze_events": len(recorded), **row})
            assert not event_log
    return all_rows, dict(totals)


def summarize(output, rows):
    by_seed = []
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["arm"], r["method"], int(r["training_seed"])].append(r)
    summary = []
    lookups = {}
    for arm in ARMS:
        for method in METHODS:
            fits = []
            for seed in SEEDS:
                case_rows = grouped[arm, method, seed]
                successes = sum(r["outcome"] == "success" for r in case_rows)
                result = dict(arm=arm, method=method, training_seed=seed, episodes=len(case_rows),
                              success_rate_pct=100*successes/len(case_rows), success=successes,
                              floor_failure=sum(r["outcome"] == "failure" for r in case_rows),
                              timeout=sum(r["outcome"] == "timeout" for r in case_rows),
                              mean_return=mean(float(r["team_return"]) for r in case_rows),
                              mean_episode_frozen_fraction=mean(float(r["frozen_fraction"]) for r in case_rows),
                              frozen_steps=sum(int(r["frozen_steps"]) for r in case_rows),
                              steps=sum(int(r["steps"]) for r in case_rows),
                              freeze_events=sum(r["freeze_events"] for r in case_rows))
                fits.append(result)
                lookups[arm, method, seed] = result["success_rate_pct"]
            by_seed.extend(fits)
            counts = {field: sum(r[field] for r in fits) for field in
                      ("episodes", "success", "floor_failure", "timeout", "frozen_steps", "steps", "freeze_events")}
            summary.append(dict(arm=arm, method=method, **counts,
                                success_mean_pct=mean(r["success_rate_pct"] for r in fits),
                                success_sd_pp=stdev(r["success_rate_pct"] for r in fits),
                                return_mean=mean(r["mean_return"] for r in fits),
                                mean_episode_frozen_fraction=mean(r["mean_episode_frozen_fraction"] for r in fits),
                                pooled_frozen_fraction=counts["frozen_steps"]/counts["steps"]))
    contrasts = []
    for label in PROTOCOL["primary_contrasts"]:
        method, baseline = label.split("-")
        effects = {arm: [lookups[arm, method, s]-lookups[arm, baseline, s] for s in SEEDS] for arm in ARMS}
        effects["shifted_minus_reference"] = [new-old for old, new in zip(effects["reference_5"], effects["shifted_10"])]
        for arm, values in effects.items():
            contrasts.append(dict(contrast=label, arm=arm, mean_pp=mean(values), sample_sd_pp=stdev(values),
                                  **{f"seed{seed}_pp": value for seed, value in zip(SEEDS,values)}))
    write_csv(output / "episodes_2000.csv", rows)
    write_csv(output / "per_seed.csv", by_seed)
    write_csv(output / "summary.csv", summary)
    write_csv(output / "paired_contrasts.csv", contrasts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()

    for settings in ARMS.values():
        p, length = Fraction(settings["probability"]), settings["duration"]
        assert length*p/(1+(length-1)*p) == Fraction(PROTOCOL["nominal_stationary_frozen_fraction"])
    assert PAIR_BY_INDEX[0] == (3000000+PROTOCOL["episode_seed_offset"], 3500000+PROTOCOL["freeze_seed_offset"])
    assert PAIR_BY_INDEX[N-1] == (PROTOCOL["scene_seed_range"][1], PROTOCOL["freeze_seed_range"][1])
    checked = verify_prior_panels(archive)
    models, environ, source = get_models(archive)
    signatures = {
        "protocol_sha256": digest(PROTOCOL_FILE), "runner_sha256": digest(Path(__file__)),
        "checkpoint_index_sha256": digest(archive / "model_index.csv"),
        "archived_evaluator_sha256": digest(source / "robust_balance" / "evaluate.py"),
        "archived_scheduler_sha256": digest(source / "robust_balance" / "freeze.py"),
        "prior_case_tables_checked": checked,
    }
    print(f"Verified disjoint seed ranges across {checked} prior case tables and all 20 checkpoint/config hashes.", flush=True)
    if args.preflight:
        return
    if not args.summarize_only:
        output.mkdir(parents=True, exist_ok=True)
        lock = output / "protocol_lock.json"
        if lock.exists():
            previous = json.loads(lock.read_text(encoding="utf-8"))
            if any(v != previous[k] for k, v in signatures.items() if k.endswith("_sha256")):
                raise ValueError("The locked protocol/source has changed")
        else:
            write_json(lock, signatures)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            jobs = [pool.submit(run_seed, output, arm, seed, models, environ, source) for seed in SEEDS for arm in ARMS]
            for future in jobs:
                future.result()
    rows, events = load_complete_runs(output, models)
    assert len(rows) == 2000
    summarize(output, rows)
    write_json(output / "audit.json", dict(**signatures, episodes=len(rows),
                                         exact_verified_event_starts_and_agent_ids=events))
    print(f"Verified {len(rows)} episodes and independent event replay: {events}.", flush=True)


if __name__ == "__main__":
    main()
