"""Evaluate a locked heavier payload with seven matched, fixed D policy pairs."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import partial
import importlib.util
from importlib.metadata import version
import hashlib
import json
import math
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol.json"
DESIGN = json.loads(PROTOCOL.read_text(encoding="utf-8"))
BASELINE_CORE = Path("experiment_supplement/isolated_freeze/run_isolated_freeze.py")
REPLICATION = Path("experiment_supplement/independent_replication")
P = DESIGN["freeze_start_probability"]
DURATION = DESIGN["freeze_steps"]
LIMIT = DESIGN["test_deadline"]
REFERENCE = DESIGN["payload_mass"]["reference"]
HEAVY = DESIGN["payload_mass"]["heavy"]
NATIVE_CONTROL = "parameter_matched_native_derived_ball_beam"
OUTCOMES = ("success", "failure", "timeout")


def load_core(archive):
    spec = importlib.util.spec_from_file_location("archived_payload_core", archive / BASELINE_CORE)
    core = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core)
    return core


def named_run(archive, seed, kind, core):
    if seed < 5:
        checkpoint, hashes = core.checkpoint(archive, "D", seed, kind)
        if kind == "real":
            reference = archive / "evidence" / "scene_followup" / "results" / f"seed_{seed}" / "test"
        else:
            reference = archive / core.CONTROL_DIR / "evaluations" / f"D{seed}" / "second" / "test"
    else:
        tag = f"{'D' if kind == 'real' else 'N'}{seed}"
        model_dir = archive / REPLICATION / "models" / tag
        checkpoint = model_dir / "checkpoints" / f"checkpoint_{DESIGN['training_frames']}.pt"
        panel_dir = archive / REPLICATION / "evaluation" / tag / "second"
        provenance = json.loads((panel_dir / "provenance.json").read_text(encoding="utf-8"))
        reference = panel_dir / "test"
        hashes = {key: provenance[key] for key in ("checkpoint_sha256", "config_sha256")}
        hashes["checkpoint"] = checkpoint.relative_to(archive).as_posix()
        core.require(provenance["seed"] == seed and provenance["method"] == "D" and provenance["actor_parameters"] == 7284
                     and core.digest(checkpoint) == hashes["checkpoint_sha256"]
                     and core.digest(model_dir / "config.pkl") == hashes["config_sha256"], f"Replication checkpoint mismatch: {tag}")
        if kind == "native_derived":
            control = json.loads((model_dir / "observation_control.json").read_text(encoding="utf-8"))
            core.require(control["input"] == NATIVE_CONTROL and control["seed"] == seed and control["method"] == "D"
                         and all(control[key] == hashes[key] for key in ("checkpoint_sha256", "config_sha256")), f"Replication control mismatch: {tag}")
        for path in reference.iterdir():
            relative = path.relative_to(panel_dir.parent).as_posix()
            expected = provenance["raw_sha256"].get(relative)
            if expected is not None:
                core.require(core.digest(path) == expected, f"Replication reference changed: {path}")
    references = {key: (reference / key).relative_to(archive).as_posix() for key in
                  ("manifest.json", "episodes.csv", "recoveries.csv")}
    return checkpoint, {**hashes, "references": references,
                        "reference_hashes": {name: core.digest(archive / path) for name, path in references.items()}}


def matched_case(index):
    return {"case": index, "episode_seed": DESIGN["scene_base"] + index, "freeze_seed": DESIGN["freeze_base"] + index}


def archived_cases(archive, core, provenance, seed, count):
    refs = provenance["references"]
    manifest = json.loads((archive / refs["manifest.json"]).read_text(encoding="utf-8"))
    core.require(manifest["status"] == "complete" and not manifest["learning"]
                 and manifest["deterministic_action"] == "TanhNormal.deterministic_sample"
                 and manifest["freeze_duration_override"] in (None, DURATION) and P in manifest["probabilities"],
                 f"Unexpected reference manifest: {refs}")
    rows = {}
    events = defaultdict(list)
    for source, destination in (("episodes.csv", rows), ("recoveries.csv", events)):
        for record in core.read_csv(archive / refs[source]):
            if record["method"] != "D" or int(record["training_seed"]) != seed or float(record["probability"]) != P:
                continue
            index = int(record["episode"])
            if not 0 <= index < count:
                continue
            expected = matched_case(index)
            core.require(all(int(record[key]) == expected[key] for key in ("episode_seed", "freeze_seed")), f"Wrong reference seeds: {record}")
            if source == "episodes.csv":
                core.require(index not in destination, f"Duplicate reference case: {record}")
                destination[index] = {**expected, "outcome": record["outcome"], "steps": int(record["steps"]),
                                      "team_return": float(record["team_return"]), "frozen_steps": int(record["frozen_steps"])}
            else:
                destination[index].append((int(record["start_step"]), int(record["agent"])))
    core.require(set(rows) == set(range(count)), f"Incomplete mass-5 reference data: {refs}")
    for index, row in rows.items():
        events[index].sort()
        verify_event_dose(core, row, events[index])
    return rows, events


def verify_event_dose(core, row, events):
    steps = int(row["steps"])
    core.require(row["outcome"] in OUTCOMES and 1 <= steps <= LIMIT and
                 (row["outcome"] != "timeout" or steps == LIMIT), f"Invalid terminal outcome: {row}")
    core.require(all(1 <= time <= steps and 0 <= agent < 3 for time, agent in events)
                 and all(b[0] - a[0] >= DURATION for a, b in zip(events, events[1:]))
                 and sum(min(DURATION, steps - time + 1) for time, _ in events) == int(row["frozen_steps"]),
                 f"Inconsistent event dose: {row}")


def world_constants(world):
    return {entity.name: {"mass": entity.mass, "inertia": entity.moment_of_inertia} for entity in world.entities}


def spawn_signature(env, observation):
    digest = hashlib.sha256()
    for entity in env.vmas.world.entities:
        digest.update(entity.name.encode("ascii"))
        for key in ("pos", "vel", "rot", "ang_vel"):
            digest.update(getattr(entity.state, key).contiguous().numpy().tobytes())
    for tensor in (observation.critic_state, env.freeze.flags, env.freeze.remaining, env.freeze.selected):
        digest.update(tensor.contiguous().numpy().tobytes())
    return digest.hexdigest(), hashlib.sha256(observation.actor.contiguous().numpy().tobytes()).hexdigest()


def run_episode(core, torch, env, policy, observation, case):
    events = []
    for step in range(1, LIMIT + 1):
        flags = env.freeze.flags.clone()
        if int(env.freeze.remaining.item()) == DURATION:
            events.append((step, int(env.freeze.selected.item())))
        requested = policy(observation.actor)
        transition = env.step(requested)
        expected = requested.clamp(-1, 1).masked_fill(flags.unsqueeze(-1), 0)
        core.require(torch.equal(transition.frozen, flags) and torch.equal(transition.executed_action, expected),
                     f"Override mismatch at {case}, step {step}")
        if transition.done.item():
            outcome = "failure" if transition.failure.item() else "success" if transition.success.item() else "timeout"
            row = {**case, "outcome": outcome, "steps": step, "team_return": float(env.episode_return.item()),
                   "frozen_steps": int(env.frozen_steps.item())}
            verify_event_dose(core, row, events)
            return row, events
        observation = transition.observation
    raise RuntimeError(f"Missing episode termination: {case}")


def verify_replay(core, actual, expected, new_events, old_events):
    core.require(all(actual[key] == expected[key] for key in ("case", "episode_seed", "freeze_seed", "outcome", "steps", "frozen_steps"))
                 and math.isclose(actual["team_return"], expected["team_return"], rel_tol=0, abs_tol=DESIGN["return_replay_absolute_tolerance"])
                 and new_events == old_events, f"Mass-5 reference replay mismatch: {actual} vs {expected}")


def verify_world(core, ref_world, heavy_world):
    ref_payload = ref_world["package"]
    heavy_payload = heavy_world["package"]
    core.require(ref_payload["mass"] == REFERENCE and heavy_payload["mass"] == HEAVY
                 and ref_payload["inertia"] > 0 and math.isclose(heavy_payload["inertia"] / ref_payload["inertia"], HEAVY / REFERENCE)
                 and {k: v for k, v in ref_world.items() if k != "package"} == {k: v for k, v in heavy_world.items() if k != "package"},
                 "Payload did not change exactly as specified, or a different entity changed")


def fixed_sources(core, archive):
    return {"protocol_sha256": core.digest(PROTOCOL), "runner_sha256": core.digest(Path(__file__)),
            "archived_helper_sha256": core.digest(archive / BASELINE_CORE), "sources": core.workload_hashes(archive)}


def evaluate_worker(archive, output, seed, kind, smoke):
    import torch
    import vmas

    torch.set_num_threads(1)
    core = load_core(archive)
    sys.path.insert(0, str((archive / core.SOURCE).parent))
    if kind == "native_derived":
        sys.path.insert(0, str(archive / core.CONTROL_DIR))
        from control import install_native_derived_input
        install_native_derived_input(archive)
    from robust_balance.environment import RobustBalanceEnv
    from robust_balance.evaluate import load_saved_actor

    checkpoint, provenance = named_run(archive, seed, kind, core)
    policy, cfg, meta = load_saved_actor(checkpoint)
    core.require(cfg.method == "D" and cfg.seed == seed and cfg.n_agents == 3 and cfg.package_mass == REFERENCE
                 and cfg.max_steps == LIMIT and cfg.freeze_duration == DURATION and meta["training_signature"]["frames"] == DESIGN["training_frames"]
                 and sum(p.numel() for p in policy.parameters()) == 7284, f"Invalid checkpoint: {checkpoint}")
    cfg = replace(cfg, num_envs=1, device="cpu", evaluation_probability=P)
    count = 2 if smoke else DESIGN["cases_per_fit"]
    old, old_events = archived_cases(archive, core, provenance, seed, count)
    ref = RobustBalanceEnv(cfg)
    original_make = vmas.make_env

    def make_heavy(*args, **kwargs):
        core.require(kwargs["package_mass"] == REFERENCE and kwargs["n_agents"] == 3
                     and kwargs["seed"] == seed and kwargs["max_steps"] == LIMIT, "Unexpected archive construction arguments")
        return original_make(*args, **{**kwargs, "package_mass": HEAVY})

    with patch.object(vmas, "make_env", side_effect=make_heavy) as factory:
        heavy = RobustBalanceEnv(cfg)
    core.require(factory.call_count == 1 and ref.vmas.scenario.package_mass == REFERENCE
                 and heavy.vmas.scenario.package_mass == HEAVY, "Expected exactly one world constructor override")
    ref_world, heavy_world = (world_constants(env.vmas.world) for env in (ref, heavy))
    verify_world(core, ref_world, heavy_world)
    branches, event_rows = [], []
    common = {"training_seed": seed, "input": kind}
    try:
        with torch.inference_mode():
            for index in range(count):
                case = matched_case(index)
                reset = {"seed": case["episode_seed"], "freeze_seed": case["freeze_seed"]}
                a, b = ref.reset(**reset), heavy.reset(**reset)
                ref_spawn, heavy_spawn = spawn_signature(ref, a), spawn_signature(heavy, b)
                core.require(ref_spawn == heavy_spawn, f"Initial state changed: {case}")
                runs = []
                if index < DESIGN["reference_replay_cases_per_fit"]:
                    row, events = run_episode(core, torch, ref, policy, a, case)
                    verify_replay(core, row, old[index], events, old_events[index])
                    runs.append(("reference_replay", row, events))
                row, events = run_episode(core, torch, heavy, policy, b, case)
                cutoff = min(row["steps"], old[index]["steps"])
                core.require([e for e in events if e[0] <= cutoff] == [e for e in old_events[index] if e[0] <= cutoff],
                             f"A matched heavy/archived freeze stream diverged: {case}")
                runs.append(("heavy", row, events))
                for arm, arm_row, arm_events in runs:
                    branches.append({**common, "arm": arm, **arm_row, "reference_spawn_sha256": ref_spawn[0],
                                     "heavy_spawn_sha256": heavy_spawn[0], "reference_actor_spawn_sha256": ref_spawn[1],
                                     "heavy_actor_spawn_sha256": heavy_spawn[1]})
                    event_rows.extend({**common, "arm": arm, **case, "start_step": time, "agent": agent}
                                      for time, agent in arm_events)
    finally:
        ref.close()
        heavy.close()
    episodes_path = output / "episodes.csv"
    events_path = output / "freeze_events.csv"
    core.write_csv(episodes_path, branches)
    core.write_csv(events_path, event_rows)
    core.write_json(output / "provenance.json", {**provenance, **fixed_sources(core, archive), **common,
                    "smoke": smoke, "policy_training_signature": meta["training_signature"],
                    "reference_world": ref_world, "heavy_world": heavy_world,
                    "observed_probabilities": list(heavy.config.probabilities), "freeze_steps": heavy.config.freeze_duration,
                    "test_deadline": heavy.config.max_steps, "episodes_sha256": core.digest(episodes_path),
                    "events_sha256": core.digest(events_path),
                    "runtime": {key: version(key) for key in ("torch", "vmas", "benchmarl", "torchrl", "tensordict")}})


def analyze_run(archive, core, output, seed, kind, smoke):
    run = output / f"{kind}_{seed}"
    _, reference_lineage = named_run(archive, seed, kind, core)
    meta = json.loads((run / "provenance.json").read_text(encoding="utf-8"))
    required = {**reference_lineage, **fixed_sources(core, archive), "input": kind, "training_seed": seed, "smoke": smoke,
                "observed_probabilities": [P], "freeze_steps": DURATION, "test_deadline": LIMIT,
                "episodes_sha256": core.digest(run / "episodes.csv"), "events_sha256": core.digest(run / "freeze_events.csv")}
    core.require(all(meta[key] == val for key, val in required.items()), f"Run provenance mismatch: {run}")
    verify_world(core, meta["reference_world"], meta["heavy_world"])
    count = 2 if smoke else DESIGN["cases_per_fit"]
    replay_count = DESIGN["reference_replay_cases_per_fit"]
    ref, ref_events = archived_cases(archive, core, reference_lineage, seed, count)
    episodes, events = {}, defaultdict(list)
    for filename in ("episodes.csv", "freeze_events.csv"):
        for row in core.read_csv(run / filename):
            idx, arm = int(row["case"]), row["arm"]
            case = matched_case(idx)
            core.require(row["input"] == kind and int(row["training_seed"]) == seed and
                         all(int(row[key]) == case[key] for key in ("episode_seed", "freeze_seed"))
                         and ((arm == "heavy" and 0 <= idx < count) or (arm == "reference_replay" and 0 <= idx < replay_count)),
                         f"Unexpected row: {row}")
            key = arm, idx
            if filename == "episodes.csv":
                core.require(key not in episodes and all(row[f"reference_{field}"] == row[f"heavy_{field}"]
                             and len(row[f"heavy_{field}"]) == 64 for field in ("spawn_sha256", "actor_spawn_sha256")),
                             f"Episode duplication or init drift: {row}")
                episodes[key] = {**row, **case, "steps": int(row["steps"]), "team_return": float(row["team_return"]),
                                 "frozen_steps": int(row["frozen_steps"])}
            else:
                events[key].append((int(row["start_step"]), int(row["agent"])))
    expected_keys = ({("heavy", i) for i in range(count)} | {("reference_replay", i) for i in range(replay_count)})
    core.require(set(episodes) == expected_keys and set(events).issubset(expected_keys), f"Incomplete case matrix: {run}")
    prefixes, ep_rows = [], []
    for (arm, idx), row in episodes.items():
        stream = events[arm, idx]
        verify_event_dose(core, row, stream)
        if arm == "reference_replay":
            verify_replay(core, row, ref[idx], stream, ref_events[idx])
        else:
            stop = min(row["steps"], ref[idx]["steps"])
            matched = [e for e in stream if e[0] <= stop]
            core.require(matched == [e for e in ref_events[idx] if e[0] <= stop], f"Event prefix mismatch: {run}/{idx}")
            prefixes.append({"training_seed": seed, "input": kind, "case": idx, "prefix_steps": stop, "prefix_freeze_events": len(matched),
                             "reference_episode_steps": ref[idx]["steps"], "heavy_episode_steps": row["steps"],
                             "spawn_sha256": row["heavy_spawn_sha256"], "actor_spawn_sha256": row["heavy_actor_spawn_sha256"]})
            for mass, payload in ((REFERENCE, ref[idx]), (HEAVY, row)):
                ep_rows.append({"training_seed": seed, "input": kind, "payload_mass": mass, **matched_case(idx),
                                **{key: payload[key] for key in ("outcome", "steps", "team_return", "frozen_steps")}})
    return ep_rows, prefixes, meta["policy_training_signature"]


def summarize(rows):
    groups = defaultdict(dict)
    for row in rows:
        groups[row["training_seed"], row["input"], row["payload_mass"]][row["case"]] = row
    fits, effects, transitions = [], [], []
    for key, subset in sorted(groups.items()):
        seed, feature, mass = key
        endpoints = Counter(row["outcome"] for row in subset.values())
        fits.append({"training_seed": seed, "input": feature, "payload_mass": mass, "n": len(subset),
                     **{outcome: endpoints[outcome] for outcome in OUTCOMES},
                     "mean_return": mean(row["team_return"] for row in subset.values()),
                     "mean_frozen_fraction": mean(row["frozen_steps"] / row["steps"] for row in subset.values())})
    for seed in sorted({key[0] for key in groups}):
        for mass in (REFERENCE, HEAVY):
            a, b = (groups[seed, kind, mass] for kind in DESIGN["inputs"])
            effects.append({"training_seed": seed, "payload_mass": mass, "case_pairs": len(a),
                            **{f"real_minus_native_{outcome}_pp": 100 * mean((a[i]["outcome"] == outcome) - (b[i]["outcome"] == outcome) for i in a)
                               for outcome in OUTCOMES}, "real_minus_native_return": mean(a[i]["team_return"] - b[i]["team_return"] for i in a)})
            transitions.append((seed, f"native_to_real_mass_{mass:g}", b, a))
        for feature in DESIGN["inputs"]:
            transitions.append((seed, f"mass_5_to_6.25_{feature}", groups[seed, feature, REFERENCE], groups[seed, feature, HEAVY]))
    transition_rows = []
    for seed, label, start, end in transitions:
        counts = Counter((start[i]["outcome"], end[i]["outcome"]) for i in start)
        transition_rows.extend({"training_seed": seed, "comparison": label, "from_outcome": a, "to_outcome": b,
                                "layout_seed_pairs": counts[a, b]} for a in OUTCOMES for b in OUTCOMES)
    return fits, effects, transition_rows


def main_analysis(archive, output, seeds, smoke):
    core = load_core(archive)
    rows, prefixes = [], []
    for seed in seeds:
        signatures = []
        for kind in DESIGN["inputs"]:
            episodes, checks, signature = analyze_run(archive, core, output, seed, kind, smoke)
            rows.extend(episodes)
            prefixes.extend(checks)
            signatures.append(signature)
        core.require(signatures[0] == signatures[1], f"Unmatched training recipe: seed {seed}")
    spawn_groups, actor_groups = defaultdict(set), defaultdict(set)
    for row in prefixes:
        spawn_groups[row["case"]].add(row["spawn_sha256"])
        actor_groups[row["case"], row["input"]].add(row["actor_spawn_sha256"])
    core.require(all(len(hashes) == 1 for hashes in spawn_groups.values()) and all(len(hashes) == 1 for hashes in actor_groups.values()),
                 "A shared physical spawn or within-input observation varies across fitted policies")
    fits, effects, transition_rows = summarize(rows)
    totals = []
    for mass in (REFERENCE, HEAVY):
        for kind in DESIGN["inputs"]:
            selected = [row for row in fits if (row["payload_mass"], row["input"]) == (mass, kind)]
            totals.append({"payload_mass": mass, "input": kind, "training_seeds": len(selected),
                           **{k: sum(row[k] for row in selected) for k in ("n", *OUTCOMES)},
                           **{k: mean(row[k] for row in selected) for k in ("mean_return", "mean_frozen_fraction")}})
    effect_names = [f"real_minus_native_{outcome}_pp" for outcome in OUTCOMES] + ["real_minus_native_return"]
    contrasts = [{"payload_mass": mass, "training_seeds": len(seeds),
                  **{name: mean(row[name] for row in effects if row["payload_mass"] == mass) for name in effect_names}}
                 for mass in (REFERENCE, HEAVY)]
    shifts = [{"training_seed": seed, **{f"heavy_minus_reference_{name}": b[name] - a[name] for name in effect_names}}
              for seed in seeds for a, b in [[row for row in effects if row["training_seed"] == seed]]]
    core.write_csv(output / "paired_episodes.csv", rows)
    core.write_csv(output / "prefix_audit.csv", prefixes)
    core.write_csv(output / "per_fit.csv", fits)
    core.write_csv(output / "by_mass.csv", totals)
    core.write_csv(output / "paired_seed_contrasts.csv", effects)
    core.write_csv(output / "mean_contrasts.csv", contrasts)
    core.write_csv(output / "paired_shift_by_seed.csv", shifts)
    core.write_csv(output / "outcome_transitions_by_seed.csv", transition_rows)
    pooled = Counter()
    for row in transition_rows:
        pooled[row["comparison"], row["from_outcome"], row["to_outcome"]] += row["layout_seed_pairs"]
    core.write_csv(output / "outcome_transitions_pooled.csv", [{"comparison": key[0], "from_outcome": key[1], "to_outcome": key[2],
                                                              "layout_seed_pairs": pooled[key]} for key in sorted(pooled)])
    core.write_json(output / "manifest.json", {**fixed_sources(core, archive), "status": "complete", "smoke": smoke,
                    "training_seeds": seeds, "new_heavy_episodes": len(prefixes), "archived_reference_episodes": len(prefixes),
                    "reference_replay_episodes": len(seeds) * len(DESIGN["inputs"]) * DESIGN["reference_replay_cases_per_fit"],
                    "freeze_prefix_steps_checked": sum(row["prefix_steps"] for row in prefixes),
                    "freeze_prefix_events_checked": sum(row["prefix_freeze_events"] for row in prefixes)})


def launch(job, *, archive, output, smoke):
    seed, kind = job
    path = output / f"{kind}_{seed}"
    path.mkdir(exist_ok=True)
    if all((path / name).exists() for name in ("episodes.csv", "freeze_events.csv", "provenance.json")):
        return
    command = [sys.executable, "-B", str(Path(__file__)), "--archive", str(archive), "--output", str(path), "--worker", str(seed), kind]
    if smoke:
        command.append("--smoke")
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    with (path / "execution.log").open("w", encoding="utf-8") as log:
        subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f"Complete: {path.name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--workers", type=int, default=2, choices=(1, 2))
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--worker", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    if args.worker:
        seed, kind = args.worker
        evaluate_worker(archive, output, int(seed), kind, args.smoke)
        return
    seeds = [0] if args.smoke else DESIGN["training_seeds"]
    jobs = [(seed, kind) for seed in seeds for kind in DESIGN["inputs"]]
    output.mkdir(parents=True, exist_ok=True)
    if not args.analyze_only:
        execute = partial(launch, archive=archive, output=output, smoke=args.smoke)
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            list(executor.map(execute, jobs))
    main_analysis(archive, output, seeds, args.smoke)


if __name__ == "__main__":
    main()
