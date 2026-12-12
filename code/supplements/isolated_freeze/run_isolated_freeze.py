"""Run and audit a deterministic, paired single-freeze support diagnostic."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import replace
from functools import partial
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
from statistics import mean


ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT.parent.parent
PROTOCOL_PATH = ROOT / "protocol.json"
PROTOCOL = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
START = PROTOCOL["start_step"]
DURATION = PROTOCOL["freeze_steps"]
RELEASE = START + DURATION
END = RELEASE + PROTOCOL["followup_steps_after_release"] - 1
PERSISTENCE = PROTOCOL["support_persistence"]
FRAMES = PROTOCOL["training_frames"]
INPUTS = ("real", "native_derived")
CONTROL_NAME = "parameter_matched_native_derived_ball_beam"
SOURCE = Path("code/unified/source/robust_balance")
CONTROL_DIR = Path("experiment_supplement/capacity_control")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    temporary = path.with_suffix(".part")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def write_json(path, value):
    temporary = path.with_suffix(".part")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def workload_hashes(archive):
    return {str(path): digest(archive / path) for path in (
        Path("model_index.csv"), CONTROL_DIR / "control.py", *(
            SOURCE / name for name in ("behavior.py", "environment.py", "evaluate.py", "freeze.py", "models.py",
                                       "observations.py", "physics_rng.py")
        ),
    )}


def checkpoint(archive, method, seed, input_kind):
    if input_kind == "real":
        record, = (row for row in read_csv(archive / "model_index.csv")
                   if row["experiment"] == PROTOCOL["checkpoint_group"] and row["model"] == f"{method}{seed}")
        path, config = archive / record["checkpoint"], archive / record["config"]
        checkpoint_hash = record["sha256"]
    else:
        folder = archive / CONTROL_DIR / "models" / f"{method}{seed}"
        record = json.loads((folder / "observation_control.json").read_text(encoding="utf-8"))
        require(record["input"] == CONTROL_NAME and record["method"] == method and record["seed"] == seed
                and record["threads"] == 4 and record["actor_parameters"] == 7284, f"Unexpected control: {folder}")
        path, = (folder / "checkpoints").glob("*.pt")
        config = folder / "config.pkl"
        checkpoint_hash = record["checkpoint_sha256"]
    config_hash = record["config_sha256"]
    require(int(record["frames"]) == FRAMES, f"Unexpected frame budget: {path}")
    require(config == path.parent.parent / "config.pkl", f"Unexpected config path: {config}")
    require(digest(path) == checkpoint_hash and digest(config) == config_hash, f"Checkpoint provenance: {path}")
    return path, {"checkpoint": path.relative_to(archive).as_posix(), "checkpoint_sha256": checkpoint_hash,
                  "config_sha256": config_hash}


def supporting(env, agent):
    return bool(env.metrics()["supporting"][0, agent].item())


def branch(env, policy, torch, *, scene_seed, freeze_seed, agent, intervention):
    observation = env.reset(seed=scene_seed, freeze_seed=freeze_seed)
    prefix = hashlib.sha256()
    prefix_actions = []
    frozen_steps = 0
    outcome = ""
    pre_support = False
    interval_loss = False
    lost_before_release = False
    confirmation_step = None
    streak = 0
    for step in range(1, END + 1):
        if step == START:
            pre_support = all(prefix_actions[-PERSISTENCE:])
            if intervention:
                env.freeze.selected[0] = agent
                env.freeze.remaining[0] = DURATION
                observation = env.observe()
        requested = policy(observation.actor)
        transition = env.step(requested)
        expected_override = intervention and START <= step < RELEASE
        selected = transition.frozen[0].nonzero().flatten().tolist()
        require(selected == ([agent] if expected_override else []), f"Schedule mismatch: scene {scene_seed}, step {step}")
        expected_action = requested.clamp(-1, 1)
        if expected_override:
            expected_action[0, agent] = 0
        require(torch.equal(transition.requested_action, requested) and torch.equal(transition.executed_action, expected_action),
                f"Action override mismatch: scene {scene_seed}, step {step}")
        frozen_steps += int(expected_override)
        is_supporting = supporting(env, agent)
        if step < START:
            for tensor in (observation.actor, observation.critic_state, requested, transition.team_reward,
                           transition.done, transition.success, transition.failure):
                prefix.update(tensor.contiguous().numpy().tobytes())
            prefix_actions.append(is_supporting)
        elif step < RELEASE:
            interval_loss |= not is_supporting
            if step == RELEASE - 1:
                lost_before_release = not is_supporting
        elif confirmation_step is None:
            streak = streak + 1 if is_supporting and not transition.failure.item() else 0
            if streak >= PERSISTENCE:
                confirmation_step = step
        if transition.done.item():
            outcome = "floor" if transition.failure.item() else "goal" if transition.success.item() else "timeout"
            require(outcome != "timeout", f"Unexpected original deadline reached: scene {scene_seed}")
            break
        observation = transition.observation

    eligible = step >= START
    if not eligible:
        endpoint = f"pre_event_{outcome}"
    elif confirmation_step is not None:
        endpoint = "confirmed_support"
    elif outcome:
        endpoint = f"{outcome}_before_confirmation"
    else:
        endpoint = "window_ended"
    require(frozen_steps == int(env.frozen_steps.item()), f"Freeze accounting: scene {scene_seed}")
    return {
        "prefix_sha256": prefix.hexdigest(), "pre_event_active": int(eligible), "pre_support_streak": int(pre_support),
        "support_lost_during_interval": int(interval_loss), "support_absent_at_release": int(lost_before_release),
        "confirmed_support": int(confirmation_step is not None),
        "confirmation_latency": "" if confirmation_step is None else confirmation_step - RELEASE + 1,
        "support_endpoint": endpoint, "frozen_steps": frozen_steps, "steps_observed": step,
        "terminal_outcome": outcome, "terminal_step": step if outcome else "",
        "native_return": float(env.episode_return.item()),
    }


def cases(smoke):
    for index in range(3 if smoke else PROTOCOL["scenes_per_checkpoint"]):
        offset = 100 if smoke else 0
        yield {"case": index, "scene_seed": PROTOCOL["base_scene_seed"] + offset + index,
               "freeze_seed": PROTOCOL["base_freeze_seed"] + offset + index, "agent": index % 3}


def verify_pair(fault, sham):
    for key in ("prefix_sha256", "case", "scene_seed", "freeze_seed", "agent", "pre_event_active", "pre_support_streak"):
        require(fault[key] == sham[key], f"Paired prefix mismatch on {key}: {fault}")
    expected = max(0, min(DURATION, int(fault["steps_observed"]) - START + 1))
    require(int(fault["frozen_steps"]) == expected and int(sham["frozen_steps"]) == 0, f"Paired dose mismatch: {fault}")
    require(int(fault["confirmed_support"]) <= int(fault["pre_event_active"]), f"Ineligible support confirmation: {fault}")
    require(int(sham["confirmed_support"]) <= int(sham["pre_event_active"]), f"Ineligible support confirmation: {sham}")


def run_worker(archive, output, method, seed, input_kind, smoke):
    import torch

    torch.set_num_threads(1)
    sys.path.insert(0, str((archive / SOURCE).parent))
    if input_kind == "native_derived":
        sys.path.insert(0, str(archive / CONTROL_DIR))
        from control import install_native_derived_input
        install_native_derived_input(archive)
    from robust_balance.environment import RobustBalanceEnv
    from robust_balance.evaluate import load_saved_actor

    path, hashes = checkpoint(archive, method, seed, input_kind)
    policy, cfg, metadata = load_saved_actor(path)
    require(cfg.method == method and cfg.seed == seed and cfg.extended and cfg.freeze_duration == DURATION
            and cfg.support_persistence == PERSISTENCE and sum(p.numel() for p in policy.parameters()) == 7284,
            f"Unexpected saved policy: {path}")
    cfg = replace(cfg, num_envs=1, device="cpu", evaluation_probability=0.0)
    env = RobustBalanceEnv(cfg)
    raw = []
    try:
        with torch.inference_mode():
            for case in cases(smoke):
                pair = [{"method": method, "seed": seed, "input": input_kind, "branch": name, **case,
                         **branch(env, policy, torch, scene_seed=case["scene_seed"], freeze_seed=case["freeze_seed"],
                                  agent=case["agent"], intervention=(name == "fault"))}
                        for name in ("fault", "sham")]
                verify_pair(*pair)
                raw.extend(pair)
    finally:
        env.close()
    write_csv(output.with_suffix(".csv"), raw)
    write_json(output.with_suffix(".json"), {**hashes, "method": method, "seed": seed, "input": input_kind,
               "rows": len(raw), "episode_records_sha256": digest(output.with_suffix(".csv")),
               "checkpoint_training_signature": metadata["training_signature"],
               "runtime": {name: version(name) for name in ("torch", "vmas", "benchmarl", "torchrl", "tensordict")},
               "protocol_sha256": digest(PROTOCOL_PATH), "runner_sha256": digest(Path(__file__))})
    print(f"{method}{seed}-{input_kind}: {len(raw)} audited branches", flush=True)


def group_summary(method, seed, kind, pairs):
    eligible = [pair for pair in pairs if int(pair[0]["pre_event_active"])]
    row = {"method": method, "seed": seed, "input": kind, "layouts": len(pairs), "active_at_onset": len(eligible),
           "pre_event_floor": sum(pair[0]["terminal_outcome"] == "floor" for pair in pairs if pair not in eligible),
           "pre_event_goal": sum(pair[0]["terminal_outcome"] == "goal" for pair in pairs if pair not in eligible)}
    for arm, branch_index in (("fault", 0), ("sham", 1)):
        branches = [pair[branch_index] for pair in eligible]
        preserved = [branch for branch in branches if int(branch["pre_support_streak"])]
        lost = [branch for branch in preserved if int(branch["support_lost_during_interval"])]
        row.update({f"{arm}_confirmation": sum(int(branch["confirmed_support"]) for branch in branches),
                    f"{arm}_floor_before_confirmation": sum(branch["support_endpoint"] == "floor_before_confirmation" for branch in branches),
                    f"{arm}_goal_before_confirmation": sum(branch["support_endpoint"] == "goal_before_confirmation" for branch in branches),
                    f"{arm}_window_ended": sum(branch["support_endpoint"] == "window_ended" for branch in branches),
                    f"{arm}_floor_total": sum(branch["terminal_outcome"] == "floor" for branch in branches),
                    f"{arm}_goal_total": sum(branch["terminal_outcome"] == "goal" for branch in branches),
                    f"{arm}_return_mean": mean(float(branch["native_return"]) for branch in branches),
                    f"{arm}_supportive_before": len(preserved), f"{arm}_support_lost": len(lost),
                    f"{arm}_confirmation_after_loss": sum(int(branch["confirmed_support"]) for branch in lost)})
    row["fault_minus_sham_confirmation_pp"] = 100 * (row["fault_confirmation"] - row["sham_confirmation"]) / len(eligible)
    row["fault_minus_sham_return"] = row["fault_return_mean"] - row["sham_return_mean"]
    return row


def analysis(root, archive, seeds, smoke):
    summaries, interactions = [], []
    hashes = workload_hashes(archive)
    for method in PROTOCOL["methods"]:
        for seed in seeds:
            groups, signatures = {}, {}
            for kind in INPUTS:
                file = root / f"{method}{seed}-{kind}"
                episodes = file.with_suffix(".csv")
                metadata = json.loads(file.with_suffix(".json").read_text(encoding="utf-8"))
                _, recorded_hashes = checkpoint(archive, method, seed, kind)
                require(all(metadata[key] == value for key, value in recorded_hashes.items()), f"Changed checkpoint: {file}")
                require(metadata["episode_records_sha256"] == digest(episodes) and metadata["protocol_sha256"] == digest(PROTOCOL_PATH)
                        and metadata["runner_sha256"] == digest(Path(__file__)), f"Changed diagnostic files: {file}")
                signatures[kind] = metadata["checkpoint_training_signature"]
                expected = list(cases(smoke))
                rows = read_csv(episodes)
                require(len(rows) == metadata["rows"] == len(expected) * 2, f"Incomplete diagnostic file: {file}")
                pairs = defaultdict(dict)
                for row in rows:
                    run = row["method"], int(row["seed"]), row["input"]
                    i = int(row["case"])
                    require(run == (method, seed, kind) and int(row["agent"]) == expected[i]["agent"]
                            and int(row["scene_seed"]) == expected[i]["scene_seed"] and int(row["freeze_seed"]) == expected[i]["freeze_seed"]
                            and row["branch"] in ("fault", "sham") and row["branch"] not in pairs[i], f"Invalid diagnostic row: {row}")
                    pairs[i][row["branch"]] = row
                paired = [(pairs[i]["fault"], pairs[i]["sham"]) for i in range(len(expected))]
                for pair in paired:
                    verify_pair(*pair)
                groups[kind] = paired
                summaries.append(group_summary(method, seed, kind, paired))
            require(signatures["real"] == signatures["native_derived"], f"Unmatched training signature: {method}{seed}")
            shared = [i for i, pair in enumerate(groups["real"])
                      if int(pair[0]["pre_event_active"]) and int(groups["native_derived"][i][0]["pre_event_active"])]
            real = group_summary(method, seed, "real", [groups["real"][i] for i in shared])
            control = group_summary(method, seed, "native_derived", [groups["native_derived"][i] for i in shared])
            delta = "fault_minus_sham_confirmation_pp"
            interactions.append({"method": method, "seed": seed, "shared_active_at_onset": len(shared),
                                 "real_fault_confirmation": real["fault_confirmation"], "real_sham_confirmation": real["sham_confirmation"],
                                 "native_fault_confirmation": control["fault_confirmation"], "native_sham_confirmation": control["sham_confirmation"],
                                 f"real_{delta}": real[delta], f"native_{delta}": control[delta],
                                 "real_minus_native_perturbation_pp": real[delta] - control[delta]})
    write_csv(root / "per_policy.csv", summaries)
    write_csv(root / "paired_input_effects.csv", interactions)
    write_csv(root / "across_seed_effects.csv", [
        {"method": method, "training_seeds": len(seeds),
         **{key: mean(row[key] for row in interactions if row["method"] == method) for key in (
             "real_fault_minus_sham_confirmation_pp", "native_fault_minus_sham_confirmation_pp", "real_minus_native_perturbation_pp")}}
        for method in PROTOCOL["methods"]])
    write_json(root / "manifest.json", {"status": "complete", "smoke": smoke, "seeds": seeds,
               "scenario_cases_per_checkpoint": len(list(cases(smoke))), "training_fits": len(summaries),
               "branch_count": sum(row["layouts"] * 2 for row in summaries), "source_file_hashes": hashes,
               "protocol_sha256": digest(PROTOCOL_PATH), "runner_sha256": digest(Path(__file__))})


def launch(job, *, archive, output, smoke):
    method, seed, kind = job
    name = output / f"{method}{seed}-{kind}"
    if name.with_suffix(".json").exists() and name.with_suffix(".csv").exists():
        return
    command = [sys.executable, str(Path(__file__)), "--archive", str(archive), "--output", str(name),
               "--worker", method, str(seed), kind]
    if smoke:
        command.append("--smoke")
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    with name.with_suffix(".log").open("w", encoding="utf-8") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=env, check=True)
    print(f"Completed {name.name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=range(1, 11), default=4)
    parser.add_argument("--seeds", nargs="+", type=int, choices=PROTOCOL["training_seeds"])
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--worker", nargs=3, help=argparse.SUPPRESS)
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    if args.worker:
        method, seed, input_kind = args.worker
        run_worker(archive, output, method, int(seed), input_kind, args.smoke)
        return
    seeds = sorted(set(args.seeds or ([0] if args.smoke else PROTOCOL["training_seeds"])))
    output.mkdir(parents=True, exist_ok=True)
    jobs = [(method, seed, kind) for seed in seeds for method in PROTOCOL["methods"] for kind in INPUTS]
    if not args.analyze_only:
        run_job = partial(launch, archive=archive, output=output, smoke=args.smoke)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(run_job, jobs))
    analysis(output, archive, seeds, args.smoke)


if __name__ == "__main__":
    main()
