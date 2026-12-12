"""Audit, import and evaluate the locked seven-seed comparison matrix."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict
import json
import math
import os
from pathlib import Path, PureWindowsPath
import shutil
import subprocess
import sys

from control import DEFAULT_ARCHIVE, INPUT_KIND, PROTOCOL, ROOT, install_native_derived_input, sha256


PROTOCOL_PATH = ROOT / "protocol.json"
FRAMES = PROTOCOL["training_frames"]
FRESH = PROTOCOL["fresh_panel"]
DATA_FILES = ("episodes.csv", "recoveries.csv", "manifest.json")
NEW = {(variant, seed) for variant in ("C", "CN") for seed in PROTOCOL["training_seeds"]}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def method_for(variant):
    return variant[0]


def panel_spec(panel):
    if panel == "fresh":
        return FRESH
    if panel in ("primary_first50", "primary_suffix50"):
        primary = PROTOCOL["panels"]["primary"]
        start = 50 if panel == "primary_suffix50" else 0
        return {**primary, "cases": 50, "episode_seed_offset": primary["episode_seed_offset"] + start,
                "freeze_seed_offset": primary["freeze_seed_offset"] + start,
                "probabilities": PROTOCOL["test_probabilities"]}
    return {**PROTOCOL["panels"][panel], "probabilities": PROTOCOL["test_probabilities"]}


def panel_pairs(spec):
    return [(3000000 + spec["episode_seed_offset"] + i, 3500000 + spec["freeze_seed_offset"] + i)
            for i in range(spec["cases"])]


def jobs_for(phase):
    existing, new = [], []
    for seed in FRESH["seeds"]:
        for variant in FRESH["variants"]:
            (new if (variant, seed) in NEW else existing).append((variant, seed, "fresh"))
    for seed in PROTOCOL["training_seeds"]:
        existing.append(("D", seed, "primary_suffix50"))
        for variant in ("C", "CN"):
            new.extend((variant, seed, panel) for panel in PROTOCOL["new_endpoint_evaluation"][variant])
    return {"existing": existing, "new": new, "all": existing + new}[phase]


def source_checkpoint(archive, variant, seed):
    tag = f"{variant}{seed}"
    method = method_for(variant)
    original = archive / "evidence/raw_evaluations/unified_original" / f"{method}0" / "checkpoint_audit.json"
    baseline = read_json(original)
    if (variant, seed) in NEW:
        folder = ROOT / "models" / tag
        provenance = read_json(folder / "checkpoint_audit.json")
        checkpoint = folder / "checkpoints" / f"checkpoint_{FRAMES}.pt"
        config = folder / "config.pkl"
        assert provenance["model"] == tag and provenance["seed"] == seed
    elif seed < 5 and len(variant) == 1:
        entry, = [row for row in read_rows(archive / "model_index.csv")
                  if row["experiment"] == "unified" and row["model"] == tag]
        checkpoint, config = archive / entry["checkpoint"], archive / entry["config"]
        dataset = "unified_original" if seed < 3 else "unified_extension"
        original_row = read_json(archive / "evidence/raw_evaluations" / dataset / tag / "checkpoint_audit.json")
        assert original_row["sha256"] == entry["sha256"]
        assert original_row["signature"] == baseline["signature"]
        provenance = {"checkpoint_sha256": entry["sha256"], "config_sha256": entry["config_sha256"]}
    else:
        supplement = archive / "experiment_supplement"
        normal_tag = f"{'N' if variant == 'DN' else variant}{seed}"
        source = supplement / ("capacity_control" if seed < 5 else "independent_replication")
        if seed < 5:
            normal_tag = f"{method}{seed}"
            provenance, = [row for row in read_json(source / "checkpoint_audit.json")
                           if row["method"] == method and row["seed"] == seed]
            assert provenance["original_training_signature_matched"]
        else:
            provenance = read_json(source / "evaluation" / normal_tag / "provenance.json")
            assert provenance["model"] == normal_tag and provenance["training_signature"] == baseline["signature"]
        folder = source / "models" / normal_tag
        checkpoint, config = folder / "checkpoints" / f"checkpoint_{FRAMES}.pt", folder / "config.pkl"
    assert checkpoint.resolve().is_relative_to(archive) and config.resolve().is_relative_to(archive)
    assert checkpoint.parent.parent / "config.pkl" == config
    assert sha256(checkpoint) == provenance["checkpoint_sha256"]
    assert sha256(config) == provenance["config_sha256"]
    if len(variant) == 2:
        marker = read_json(config.parent / "observation_control.json")
        assert marker["input"] == INPUT_KIND and marker["method"] == method
        assert marker["seed"] == seed and marker["frames"] == FRAMES
        assert marker["checkpoint_sha256"] == provenance["checkpoint_sha256"]
        assert marker["config_sha256"] == provenance["config_sha256"]
    return checkpoint, config, baseline, provenance


def lock_fresh_layouts(archive):
    cases, streams = map(set, zip(*panel_pairs(FRESH)))
    paths_checked = 0
    for path in archive.rglob("*.csv"):
        if path.resolve().is_relative_to(ROOT):
            continue
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream)
            fields = rows.fieldnames or ()
            present = [key for key in ("episode_seed", "scene_seed", "layout_seed", "freeze_seed") if key in fields]
            if not present:
                continue
            for row in rows:
                for key in present:
                    value = row.get(key)
                    if value and value.isdigit():
                        assert int(value) not in (streams if key == "freeze_seed" else cases), (path, key, value)
            paths_checked += 1
    assert paths_checked > 0
    return {"archive_prior_case_tables_checked": paths_checked, "unique_scene_seeds": len(cases),
            "unique_freeze_seeds": len(streams), "scene_seed_range": [min(cases), max(cases)],
            "freeze_seed_range": [min(streams), max(streams)], "protocol_sha256": sha256(PROTOCOL_PATH)}


def import_fits(archive, training):
    sys.path[:0] = [str(archive / "code/unified/source"), str(archive / "code/unified")]
    import torch
    from robust_balance.evaluate import load_saved_actor
    from training_checks import verify_saved_invariants

    torch.set_num_threads(1)
    baseline = read_json(archive / "evidence/raw_evaluations/unified_original/C0/checkpoint_audit.json")
    settings = archive / "code/unified/selected_settings.json"
    invariants = read_json(settings)["invariants"]
    for variant, seed in sorted(NEW):
        tag = f"{variant}{seed}"
        checkpoint, = (training / tag).glob(f"*/checkpoints/checkpoint_{FRAMES}.pt")
        source = checkpoint.parent.parent
        config_path = source / "config.pkl"
        model_hash, config_hash = sha256(checkpoint), sha256(config_path)
        actor, config, metadata = load_saved_actor(checkpoint, "cpu")
        assert asdict(config) == {**baseline["task"], "seed": seed, "freeze_seed": seed + 10000}
        assert metadata["training_signature"] == baseline["signature"] and metadata["training_seed"] == seed
        assert sum(parameter.numel() for parameter in actor.parameters()) == 7284
        assert all(torch.isfinite(parameter).all() for parameter in actor.parameters())
        checkpoint_value = torch.load(checkpoint, map_location="cpu", weights_only=False)
        verify_saved_invariants(checkpoint_value["training_invariants"], invariants, FRAMES, checkpoint_value)
        assert checkpoint_value["epoch_gae"]["native_source_sha256"] == baseline["update_audit"]["native_source_sha256"]
        frames = [int(row["environment_steps"]) for row in read_rows(source / "learning_curve.csv")]
        assert frames == list(range(4096, FRAMES + 1, 4096))
        mask_frames = set(int(row["environment_steps"]) for row in read_rows(source / "training_invariants.csv"))
        assert mask_frames.issuperset(frames)
        wanted = ["config.pkl", "learning_curve.csv", "training_invariants.csv", "gae_batches.csv", "learning_rate.csv"]
        if variant == "CN":
            marker = read_json(source / "observation_control.json")
            assert marker["input"] == INPUT_KIND and marker["method"] == "C" and marker["seed"] == seed
            assert marker["threads"] == PROTOCOL["training_cpu_threads"] and marker["frames"] == FRAMES
            assert marker["checkpoint_sha256"] == model_hash and marker["config_sha256"] == config_hash
            assert marker["protocol_sha256"] == sha256(PROTOCOL_PATH) and marker["settings_sha256"] == sha256(settings)
            wanted.append("observation_control.json")
        audited = dict(model=tag, method="C", seed=seed, frames=FRAMES, actor_parameters=7284,
                       input=INPUT_KIND if variant == "CN" else "real_teammate",
                       checkpoint_sha256=model_hash, config_sha256=config_hash,
                       settings_sha256=sha256(settings), protocol_sha256=sha256(PROTOCOL_PATH),
                       training_signature=metadata["training_signature"],
                       native_training_source_sha256=checkpoint_value["epoch_gae"]["native_source_sha256"],
                       updates=checkpoint_value["epoch_gae"]["totals"])
        destination = ROOT / "models" / tag
        if destination.exists():
            assert read_json(destination / "checkpoint_audit.json") == audited
            continue
        (destination / "checkpoints").mkdir(parents=True, exist_ok=False)
        for name in wanted:
            shutil.copy2(source / name, destination / name)
        shutil.copy2(checkpoint, destination / "checkpoints" / checkpoint.name)
        shutil.copy2(training / f"{tag}.log", destination / "train.log")
        write_json(destination / "checkpoint_audit.json", audited)
        print(f"Imported and audited {tag}.", flush=True)


def validate_branch(archive, output, variant, seed, panel):
    checkpoint, config, baseline, source = source_checkpoint(archive, variant, seed)
    branch = output / f"{variant}{seed}" / panel
    records = branch / "test"
    provenance = read_json(branch / "provenance.json")
    spec = panel_spec(panel)
    assert provenance["protocol_sha256"] == sha256(PROTOCOL_PATH) and provenance["threads"] == 1
    assert tuple(provenance[key] for key in ("variant", "seed", "panel")) == (variant, seed, panel)
    assert provenance["checkpoint_sha256"] == source["checkpoint_sha256"]
    assert provenance["config_sha256"] == source["config_sha256"]
    assert provenance["checkpoint"] == checkpoint.relative_to(archive).as_posix()
    assert provenance["config"] == config.relative_to(archive).as_posix()
    assert provenance["input"] == (INPUT_KIND if len(variant) == 2 else "real_teammate" if variant in "CD" else "native")
    assert provenance["evaluator_sha256"] == sha256(archive / "code/unified/source/robust_balance/evaluate.py")
    assert provenance["control_source_sha256"] == sha256(ROOT / "control.py")
    assert all(provenance["raw_sha256"][name] == sha256(records / name) for name in DATA_FILES)
    manifest = read_json(records / "manifest.json")
    cases, rates = spec["cases"], spec["probabilities"]
    assert manifest["status"] == "complete" and manifest["learning"] is False and manifest["split"] == "test"
    assert manifest["freeze_duration_override"] is None and manifest["probabilities"] == rates
    assert manifest["deterministic_action"] == "TanhNormal.deterministic_sample"
    assert manifest["episodes_per_condition"] == cases and manifest["completed_episodes"] == cases * len(rates)
    pairs = panel_pairs(spec)
    assert [(row["episode_seed"], row["freeze_seed"]) for row in manifest["seeds"]] == pairs
    policy, = manifest["policies"]
    assert policy["method"] == method_for(variant) and policy["training_seed"] == seed
    assert policy["training_signature"] == baseline["signature"]
    assert PureWindowsPath(policy["checkpoint"]).name == checkpoint.name
    by_case = {}
    for row in read_rows(records / "episodes.csv"):
        key = float(row["probability"]), int(row["episode"])
        step = int(row["steps"])
        assert row["method"] == method_for(variant) and int(row["training_seed"]) == seed
        assert key not in by_case and key[0] in rates and 0 <= key[1] < cases
        assert (int(row["episode_seed"]), int(row["freeze_seed"])) == pairs[key[1]]
        assert 1 <= step <= 450 and (row["outcome"] != "timeout" or step == 450)
        assert row["outcome"] in ("success", "failure", "timeout") and math.isfinite(float(row["team_return"]))
        by_case[key] = row
    assert len(by_case) == cases * len(rates)
    events = defaultdict(list)
    for row in read_rows(records / "recoveries.csv"):
        key = float(row["probability"]), int(row["episode"])
        assert key in by_case and row["method"] == method_for(variant) and int(row["training_seed"]) == seed
        assert (int(row["episode_seed"]), int(row["freeze_seed"])) == pairs[key[1]]
        events[key].append((int(row["start_step"]), int(row["agent"])))
    for key, episode in by_case.items():
        sequence, stop = sorted(events[key]), int(episode["steps"])
        assert key[0] or not sequence
        assert all(1 <= step <= stop and 0 <= robot < 3 for step, robot in sequence)
        assert all(second[0] - first[0] >= 5 for first, second in zip(sequence, sequence[1:]))
        assert sum(min(5, stop - step + 1) for step, _ in sequence) == int(episode["frozen_steps"])
        events[key] = sequence
    return by_case, events


def evaluate_worker(archive, output, variant, seed, panel):
    checkpoint, config, baseline, source = source_checkpoint(archive, variant, seed)
    sys.path[:0] = [str(archive / "code/unified/source"), str(archive / "code/unified")]
    import torch
    from robust_balance.evaluate import evaluate_checkpoints, load_saved_actor

    torch.set_num_threads(1)
    actor, saved_task, metadata = load_saved_actor(checkpoint, "cpu")
    assert asdict(saved_task) == {**baseline["task"], "seed": seed, "freeze_seed": seed + 10000}
    assert metadata["training_signature"] == baseline["signature"] and metadata["training_seed"] == seed
    assert sum(parameter.numel() for parameter in actor.parameters()) == (7284 if variant[0] in "CD" else 5572)
    assert all(torch.isfinite(parameter).all() for parameter in actor.parameters())
    if len(variant) == 2:
        install_native_derived_input(archive)
    branch = output / f"{variant}{seed}" / panel
    branch.mkdir(parents=True, exist_ok=False)
    spec = panel_spec(panel)
    result = evaluate_checkpoints([checkpoint], branch, episodes=spec["cases"],
                                  probabilities=spec["probabilities"], split="test", device="cpu",
                                  episode_seed=spec["episode_seed_offset"], freeze_seed=spec["freeze_seed_offset"])
    records = Path(result["output_dir"])
    write_json(branch / "provenance.json", dict(
        variant=variant, seed=seed, panel=panel, threads=torch.get_num_threads(),
        input=INPUT_KIND if len(variant) == 2 else "real_teammate" if variant in "CD" else "native",
        checkpoint=checkpoint.relative_to(archive).as_posix(), config=config.relative_to(archive).as_posix(),
        checkpoint_sha256=source["checkpoint_sha256"], config_sha256=source["config_sha256"],
        protocol_sha256=sha256(PROTOCOL_PATH), driver_sha256=sha256(Path(__file__)),
        evaluator_sha256=sha256(archive / "code/unified/source/robust_balance/evaluate.py"),
        control_source_sha256=sha256(ROOT / "control.py"),
        raw_sha256={name: sha256(records / name) for name in DATA_FILES},
    ))
    outcomes, _ = validate_branch(archive, output, variant, seed, panel)
    print(f"Verified {variant}{seed} {panel}: {len(outcomes)} episodes.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=ROOT / "evaluation")
    parser.add_argument("--phase", choices=("existing", "new", "all"), default="all")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--import-training", type=Path)
    parser.add_argument("--import-only", action="store_true")
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--worker", nargs=3, metavar=("VARIANT", "SEED", "PANEL"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    if args.worker:
        variant, seed, panel = args.worker
        evaluate_worker(archive, output, variant, int(seed), panel)
        return
    if args.import_training:
        import_fits(archive, args.import_training.resolve())
    if args.import_only:
        return
    jobs = jobs_for(args.phase)
    if args.audit_only:
        n = sum(len(validate_branch(archive, output, *job)[0]) for job in jobs)
        print(f"Audited {n} completed episode records.")
        return
    output.mkdir(parents=True, exist_ok=True)
    lock = output / "fresh_layout_audit.json"
    if not lock.exists():
        write_json(lock, lock_fresh_layouts(archive))
    assert read_json(lock)["protocol_sha256"] == sha256(PROTOCOL_PATH)
    env = os.environ | {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONUNBUFFERED": "1"}

    def launch(variant, seed, panel):
        branch = output / f"{variant}{seed}" / panel
        if branch.exists():
            validate_branch(archive, output, variant, seed, panel)
            return
        command = [sys.executable, "-B", str(Path(__file__)), "--archive", str(archive),
                   "--output", str(output), "--worker", variant, str(seed), panel]
        with (output / f"{variant}{seed}_{panel}.log").open("x", encoding="utf-8") as stream:
            subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT, check=True)
        print(f"Audited {variant}{seed} {panel}.", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        tasks = [pool.submit(launch, *job) for job in jobs]
        for task in tasks:
            task.result()


if __name__ == "__main__":
    main()
