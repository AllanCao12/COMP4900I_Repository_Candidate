"""Replicate the step-41 timing observation at two held-out fault onsets."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import partial
import importlib.util
from importlib.metadata import version
import json
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "protocol.json"
DESIGN = json.loads(PROTOCOL.read_text(encoding="utf-8"))
CORE = Path("experiment_supplement/isolated_freeze/run_isolated_freeze.py")
INPUTS = ("real", "native_derived")
WINDOWS = (DESIGN["primary_post_release_steps"], DESIGN["followup_steps"])
ONSET_CONFIGS = {int(step): config for step, config in DESIGN["starts"].items()}


def load_core(archive):
    spec = importlib.util.spec_from_file_location("archived_isolated_replay", archive / CORE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def settings_for(core, onset):
    core.START = onset
    core.RELEASE = onset + DESIGN["freeze_steps"]
    core.END = core.RELEASE + DESIGN["followup_steps"] - 1
    core.require(core.DURATION == DESIGN["freeze_steps"] and core.PERSISTENCE == DESIGN["support_persistence"],
                 "The archived mechanics must match the follow-up protocol")


def cases(smoke):
    for onset, config in ONSET_CONFIGS.items():
        for index in range(3 if smoke else DESIGN["layout_count_per_start"]):
            offset = 200 if smoke else 0
            yield {"onset": onset, "case": index, "scene_seed": config["scene_seed"] + offset + index,
                   "freeze_seed": config["freeze_seed"] + offset + index, "agent": index % 3}


def evidence_hashes(archive, core):
    return {"protocol_sha256": core.digest(PROTOCOL), "runner_sha256": core.digest(Path(__file__)),
            "archived_replay_sha256": core.digest(archive / CORE),
            "archived_replay_design_sha256": core.digest((archive / CORE).with_name("protocol.json"))}


def run_worker(archive, output, method, seed, kind, smoke):
    import torch

    torch.set_num_threads(1)
    core = load_core(archive)
    sys.path.insert(0, str((archive / core.SOURCE).parent))
    if kind == "native_derived":
        sys.path.insert(0, str(archive / core.CONTROL_DIR))
        from control import install_native_derived_input
        install_native_derived_input(archive)
    from robust_balance.environment import RobustBalanceEnv
    from robust_balance.evaluate import load_saved_actor

    path, hashes = core.checkpoint(archive, method, seed, kind)
    policy, cfg, metadata = load_saved_actor(path)
    core.require(cfg.method == method and cfg.seed == seed and cfg.extended and cfg.freeze_duration == DESIGN["freeze_steps"]
                 and cfg.support_persistence == DESIGN["support_persistence"] and metadata["training_signature"]["frames"] == DESIGN["training_frames"]
                 and sum(parameter.numel() for parameter in policy.parameters()) == 7284, f"Unexpected archived actor: {path}")
    env = RobustBalanceEnv(replace(cfg, num_envs=1, device="cpu", evaluation_probability=0.0))
    rows = []
    try:
        with torch.inference_mode():
            for case in cases(smoke):
                settings_for(core, case["onset"])
                paired = [{"method": method, "seed": seed, "input": kind, "branch": label, **case,
                           **core.branch(env, policy, torch, scene_seed=case["scene_seed"], freeze_seed=case["freeze_seed"],
                                         agent=case["agent"], intervention=(label == "fault"))}
                          for label in ("fault", "sham")]
                core.verify_pair(*paired)
                rows.extend(paired)
    finally:
        env.close()
    raw_path = output.with_suffix(".csv")
    core.write_csv(raw_path, rows)
    core.write_json(output.with_suffix(".json"), {**hashes, **evidence_hashes(archive, core),
                    "method": method, "seed": seed, "input": kind, "smoke": smoke, "rows": len(rows),
                    "episode_records_sha256": core.digest(raw_path), "checkpoint_training_signature": metadata["training_signature"],
                    "runtime": {name: version(name) for name in ("torch", "vmas", "benchmarl", "torchrl", "tensordict")}})
    print(f"{method}{seed} {kind}: {len(rows)} audited branches", flush=True)


def terminal_endpoint(row, window):
    if 0 < int(row["confirmation_latency"] or 0) <= window:
        return "confirmation"
    if row["terminal_outcome"] and int(row["terminal_step"]) < int(row["onset"]) + DESIGN["freeze_steps"] + window:
        return row["terminal_outcome"]
    return "unconfirmed"


def check_row(core, row):
    observed = int(row["steps_observed"])
    active = int(row["pre_event_active"])
    terminal = row["terminal_outcome"]
    core.require(active == (observed >= core.START) and terminal in ("floor", "goal", "")
                 and (int(row["terminal_step"]) == observed if terminal else observed == core.END), f"Invalid eligibility/termination: {row}")
    latency = int(row["confirmation_latency"] or 0)
    core.require(bool(latency) == bool(int(row["confirmed_support"])) and
                 (not latency or core.PERSISTENCE <= latency <= observed - core.RELEASE + 1), f"Invalid confirmation: {row}")
    if not active:
        expected = f"pre_event_{terminal}"
    elif latency:
        expected = "confirmed_support"
    elif terminal:
        expected = f"{terminal}_before_confirmation"
    else:
        expected = "window_ended"
    core.require(row["support_endpoint"] == expected, f"Inconsistent endpoint: {row}")


def paired_groups(core, archive, output, method, seed, kind, smoke):
    name = output / f"{method}{seed}-{kind}"
    raw_path = name.with_suffix(".csv")
    metadata = json.loads(name.with_suffix(".json").read_text(encoding="utf-8"))
    _, hashes = core.checkpoint(archive, method, seed, kind)
    expected_metadata = {**hashes, **evidence_hashes(archive, core), "method": method, "seed": seed,
                         "input": kind, "smoke": smoke, "episode_records_sha256": core.digest(raw_path)}
    core.require(all(metadata[key] == val for key, val in expected_metadata.items()), f"Provenance mismatch: {name}")
    expected_cases = {(row["onset"], row["case"]): row for row in cases(smoke)}
    pairs = defaultdict(dict)
    rows = core.read_csv(raw_path)
    core.require(len(rows) == metadata["rows"] == len(expected_cases) * 2, f"Matrix size mismatch: {name}")
    for row in rows:
        key = int(row["onset"]), int(row["case"])
        label = row["branch"]
        expected = expected_cases[key]
        core.require((row["method"], int(row["seed"]), row["input"]) == (method, seed, kind)
                     and label in ("fault", "sham") and label not in pairs[key]
                     and all(int(row[k]) == expected[k] for k in ("scene_seed", "freeze_seed", "agent")), f"Unexpected case: {row}")
        pairs[key][label] = row
    result = {}
    for key in expected_cases:
        settings_for(core, key[0])
        pair = pairs[key]["fault"], pairs[key]["sham"]
        core.verify_pair(*pair)
        for row in pair:
            check_row(core, row)
        result[key] = pair
    return result, metadata["checkpoint_training_signature"]


def counts(pairs, window):
    row = {"at_risk_layouts": len(pairs)}
    for index, arm in enumerate(("fault", "sham")):
        rows = [pair[index] for pair in pairs]
        endpoints = [terminal_endpoint(branch, window) for branch in rows]
        for kind in ("confirmation", "floor", "goal", "unconfirmed"):
            row[f"{arm}_{kind}"] = endpoints.count(kind)
        loss = [outcome for outcome, branch in zip(endpoints, rows)
                if branch["pre_support_streak"] == "1" and branch["support_lost_during_interval"] == "1"]
        row[f"{arm}_loss_subset"] = len(loss)
        row[f"{arm}_confirmed_after_loss"] = loss.count("confirmation")
        row[f"{arm}_return_mean_through_window_end"] = mean(float(branch["native_return"]) for branch in rows) if rows else None
    row["fault_minus_sham_confirmation_pp"] = ((row["fault_confirmation"] - row["sham_confirmation"]) * 100 / len(pairs)
                                               if pairs else None)
    return row


def prior_layout_audit(archive, core):
    old_ids = set()
    for file in archive.rglob("manifest.json"):
        manifest = json.loads(file.read_text(encoding="utf-8-sig"))
        old_ids.update(int(seed["episode_seed"]) for seed in manifest.get("seeds", ())
                       if isinstance(seed, dict) and "episode_seed" in seed)
    for file in (archive / CORE.parent / "results").glob("*-*.csv"):
        old_ids.update(int(row["scene_seed"]) for row in core.read_csv(file))
    ids = {case["scene_seed"] for case in cases(False)}
    core.require(len(ids) == len(list(cases(False))) and not ids.intersection(old_ids), "Unexpected reused layout identifier")
    return len(old_ids)


def analyze(archive, output, seeds, smoke):
    core = load_core(archive)
    policy_rows, paired_rows = [], []
    for method in DESIGN["methods"]:
        for seed in seeds:
            groups, signatures = {}, {}
            for kind in INPUTS:
                groups[kind], signatures[kind] = paired_groups(core, archive, output, method, seed, kind, smoke)
            core.require(signatures["real"] == signatures["native_derived"], f"Signature mismatch: {method}{seed}")
            for onset in ONSET_CONFIGS:
                eligible = {kind: {key: pair for key, pair in group.items()
                                  if key[0] == onset and pair[0]["pre_event_active"] == "1"} for kind, group in groups.items()}
                shared = sorted(eligible["real"].keys() & eligible["native_derived"].keys())
                for window in WINDOWS:
                    common = {"method": method, "seed": seed, "onset": onset, "post_release_window": window}
                    for kind in INPUTS:
                        policy_rows.append({**common, "input": kind, "assigned_layouts": len([key for key in groups[kind] if key[0] == onset]),
                                            **counts(list(eligible[kind].values()), window)})
                    results = {kind: counts([eligible[kind][key] for key in shared], window) for kind in INPUTS}
                    effect = "fault_minus_sham_confirmation_pp"
                    paired_rows.append({**common, "shared_risk_layouts": len(shared),
                                        **{f"{kind}_{key}": value for kind, result in results.items() for key, value in result.items()
                                           if key != "at_risk_layouts"},
                                        "real_minus_native_perturbation_pp": results["real"][effect] - results["native_derived"][effect] if shared else None})
    aggregate = []
    effects = ("real_fault_minus_sham_confirmation_pp", "native_derived_fault_minus_sham_confirmation_pp", "real_minus_native_perturbation_pp")
    for method in DESIGN["methods"]:
        for onset in ONSET_CONFIGS:
            for window in WINDOWS:
                rows = [row for row in paired_rows if (row["method"], row["onset"], row["post_release_window"]) == (method, onset, window)]
                used = [row for row in rows if row["shared_risk_layouts"]]
                aggregate.append({"method": method, "onset": onset, "post_release_window": window,
                                  "eligible_training_seeds": len(used), "shared_risk_layout_seed_pairs": sum(row["shared_risk_layouts"] for row in used),
                                  **{f"{kind}_{arm}_{outcome}": sum(row[f"{kind}_{arm}_{outcome}"] for row in used)
                                     for kind in INPUTS for arm in ("fault", "sham")
                                     for outcome in ("confirmation", "floor", "goal", "unconfirmed")},
                                  **{key: mean(row[key] for row in used) if used else None for key in effects}})
    core.write_csv(output / "per_policy.csv", policy_rows)
    core.write_csv(output / "paired_by_seed.csv", paired_rows)
    core.write_csv(output / "summary.csv", aggregate)
    core.write_json(output / "manifest.json", {**evidence_hashes(archive, core), "status": "complete", "smoke": smoke,
                    "training_seeds": seeds, "fits": len(seeds) * len(DESIGN["methods"]) * len(INPUTS),
                    "branches": len(list(cases(smoke))) * len(seeds) * len(DESIGN["methods"]) * len(INPUTS) * 2,
                    "prior_layout_ids_checked": prior_layout_audit(archive, core), "source_sha256": core.workload_hashes(archive)})


def run_job(job, *, archive, output, smoke):
    method, seed, kind = job
    name = output / f"{method}{seed}-{kind}"
    if name.with_suffix(".json").exists() and name.with_suffix(".csv").exists():
        return
    cmd = [sys.executable, "-B", str(Path(__file__)), "--archive", str(archive), "--output", str(name), "--worker", method, str(seed), kind]
    if smoke:
        cmd.append("--smoke")
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    with name.with_suffix(".log").open("w", encoding="utf-8") as log:
        subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f"Complete: {name.name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--worker", nargs=3, help=argparse.SUPPRESS)
    args = parser.parse_args()
    archive = args.archive.resolve()
    output = args.output.resolve()
    if args.worker:
        method, seed, kind = args.worker
        run_worker(archive, output, method, int(seed), kind, args.smoke)
        return
    seeds = [0] if args.smoke else DESIGN["training_seeds"]
    jobs = [(method, seed, kind) for seed in seeds for method in DESIGN["methods"] for kind in INPUTS]
    output.mkdir(parents=True, exist_ok=True)
    if not args.analyze_only:
        prior_layout_audit(archive, load_core(archive))
        run = partial(run_job, archive=archive, output=output, smoke=args.smoke)
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            list(executor.map(run, jobs))
    analyze(archive, output, seeds, args.smoke)


if __name__ == "__main__":
    main()
