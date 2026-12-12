"""Audit, evaluate and summarize the locked targeted replications."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict
import json
import os
from pathlib import Path
import shutil
from statistics import mean
import subprocess
import sys

from control import INPUT_KIND, PROTOCOL, ROOT as HERE, install_native_derived_input, sha256


FRAMES = PROTOCOL["training_frames"]
MODELS = HERE / "models"
KINDS = (*PROTOCOL["real_methods"], "N")


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fit_path(kind, seed):
    return MODELS / f"{kind}{seed}"


def checkpoint(kind, seed):
    return fit_path(kind, seed) / "checkpoints" / f"checkpoint_{FRAMES}.pt"


def stage_fit(training, kind, seed):
    tag = f"{kind}{seed}"
    source_checkpoint, = (training / tag).glob(f"*/checkpoints/checkpoint_{FRAMES}.pt")
    run = source_checkpoint.parent.parent
    target = fit_path(kind, seed)
    checkpoint(kind, seed).parent.mkdir(parents=True, exist_ok=False)
    shutil.copy2(source_checkpoint, checkpoint(kind, seed))
    for name in ("config.pkl", "learning_curve.csv", "training_invariants.csv", "gae_batches.csv"):
        shutil.copy2(run / name, target / name)
    if kind == "N":
        shutil.copy2(run / "observation_control.json", target / "observation_control.json")
    shutil.copy2(training / f"{tag}.log", target / "train.log")


def audit_fit(archive, kind, seed):
    unified = archive / "code" / "unified"
    sys.path[:0] = [str(unified / "source"), str(unified)]
    import torch
    from robust_balance.evaluate import load_saved_actor
    from training_checks import verify_saved_invariants

    torch.set_num_threads(1)
    method = "D" if kind == "N" else kind
    baseline = read_json(archive / "evidence" / "raw_evaluations" / "unified_original"
                         / f"{method}0" / "checkpoint_audit.json")
    path = checkpoint(kind, seed)
    config_path = fit_path(kind, seed) / "config.pkl"
    actor, config, metadata = load_saved_actor(path, "cpu")
    task = {**baseline["task"], "seed": seed, "freeze_seed": seed + 10000}
    assert asdict(config) == task
    assert metadata["training_signature"] == baseline["signature"]
    assert metadata["training_seed"] == seed
    assert all(parameter.isfinite().all() for parameter in actor.parameters())
    count = sum(parameter.numel() for parameter in actor.parameters())
    assert count == (7284 if method == "D" else 5572)
    saved = torch.load(path, map_location="cpu", weights_only=False)
    specification = read_json(unified / "selected_settings.json")["invariants"]
    verify_saved_invariants(saved["training_invariants"], specification, FRAMES, saved)
    assert saved["epoch_gae"]["native_source_sha256"] == baseline["update_audit"]["native_source_sha256"]
    model_hash, config_hash = sha256(path), sha256(config_path)
    if kind == "N":
        marker = read_json(fit_path(kind, seed) / "observation_control.json")
        assert marker["input"] == INPUT_KIND
        assert marker["threads"] == PROTOCOL["training_cpu_threads"]
        assert marker["checkpoint_sha256"] == model_hash and marker["config_sha256"] == config_hash
        assert marker["protocol_sha256"] == sha256(HERE / "protocol.json")
    return {"model": f"{kind}{seed}", "seed": seed, "method": method, "actor_parameters": count,
            "checkpoint_sha256": model_hash, "config_sha256": config_hash,
            "reference_checkpoint_sha256": baseline["sha256"],
            "training_signature": metadata["training_signature"],
            "native_training_source_sha256": saved["epoch_gae"]["native_source_sha256"],
            "updates": saved["epoch_gae"]["totals"]}


def episodes_for(kind, panel):
    if kind in {"A", "B"} and panel == "primary_first50":
        return PROTOCOL["AB_primary_episodes"]
    return PROTOCOL["episodes_per_checkpoint_panel_rate"]


def evaluate_panel(archive, output, kind, seed, panel):
    record = audit_fit(archive, kind, seed)
    if kind == "N":
        install_native_derived_input(archive)
    from robust_balance.evaluate import evaluate_checkpoints

    destination = output / f"{kind}{seed}"
    panel_folder = destination / panel
    if panel_folder.exists():
        raise FileExistsError(panel_folder)
    offsets = PROTOCOL["panels"][panel]
    evaluate_checkpoints(
        [checkpoint(kind, seed)], panel_folder, episodes=episodes_for(kind, panel),
        probabilities=PROTOCOL["test_probabilities"], split="test", device="cpu",
        episode_seed=offsets["episode_seed_offset"], freeze_seed=offsets["freeze_seed_offset"],
    )
    files = [Path(panel) / "test" / name for name in ("episodes.csv", "recoveries.csv", "manifest.json")]
    write_json(panel_folder / "provenance.json", {
        **record, "protocol_sha256": sha256(HERE / "protocol.json"), "threads": 1,
        "driver_sha256": sha256(Path(__file__)),
        "raw_sha256": {path.as_posix(): sha256(destination / path) for path in files},
    })


def combine_provenance(output, kind, seed):
    root = output / f"{kind}{seed}"
    common = None
    raw_hashes = {}
    for panel in PROTOCOL["panels"]:
        panel_data = read_json(root / panel / "provenance.json")
        raw_hashes.update(panel_data.pop("raw_sha256"))
        if common is None:
            common = panel_data
        assert common == panel_data
    write_json(root / "provenance.json", {**common, "raw_sha256": raw_hashes})


def subprocess_panel(archive, output, kind, seed, panel):
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONUNBUFFERED="1")
    with (output / f"{kind}{seed}_{panel}.log").open("x", encoding="utf-8") as log:
        subprocess.run([sys.executable, "-B", str(Path(__file__)), "--archive", str(archive),
                        "--output", str(output), "--worker-panel", kind, str(seed), panel],
                       cwd=archive, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f"Validated and evaluated {kind}{seed} {panel}", flush=True)


def load_episodes(output, kind, seed, panel):
    root = output / f"{kind}{seed}"
    folder = root / panel / "test"
    provenance = read_json(root / "provenance.json")
    assert provenance["checkpoint_sha256"] == sha256(checkpoint(kind, seed))
    assert provenance["config_sha256"] == sha256(fit_path(kind, seed) / "config.pkl")
    assert provenance["protocol_sha256"] == sha256(HERE / "protocol.json")
    assert provenance["driver_sha256"] == sha256(Path(__file__))
    assert provenance["threads"] == 1
    for name in ("episodes.csv", "recoveries.csv", "manifest.json"):
        relative = (Path(panel) / "test" / name).as_posix()
        assert provenance["raw_sha256"][relative] == sha256(folder / name)
    manifest = read_json(folder / "manifest.json")
    n = episodes_for(kind, panel)
    rates = PROTOCOL["test_probabilities"]
    assert manifest["status"] == "complete" and manifest["completed_episodes"] == n * len(rates)
    assert manifest["probabilities"] == rates and manifest["learning"] is False
    assert manifest["freeze_duration_override"] is None
    assert manifest["deterministic_action"] == "TanhNormal.deterministic_sample"
    policy, = manifest["policies"]
    assert policy["training_signature"] == provenance["training_signature"]
    offsets = PROTOCOL["panels"][panel]
    with (folder / "episodes.csv").open(encoding="utf-8-sig", newline="") as stream:
        indexed = {}
        for row in csv.DictReader(stream):
            expected_method = "D" if kind == "N" else kind
            assert row["method"] == expected_method and int(row["training_seed"]) == seed
            assert row["outcome"] in ("success", "failure", "timeout")
            assert 1 <= int(row["steps"]) <= 450
            key = float(row["probability"]), int(row["episode"])
            assert key not in indexed
            assert int(row["episode_seed"]) == 3000000 + offsets["episode_seed_offset"] + key[1]
            assert int(row["freeze_seed"]) == 3500000 + offsets["freeze_seed_offset"] + key[1]
            indexed[key] = row
    assert set(indexed) == {(p, i) for p in rates for i in range(n)}
    events = defaultdict(list)
    with (folder / "recoveries.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = float(row["probability"]), int(row["episode"])
            assert key in indexed
            assert row["episode_seed"] == indexed[key]["episode_seed"]
            assert row["freeze_seed"] == indexed[key]["freeze_seed"]
            events[key].append((int(row["start_step"]), int(row["agent"])))
    for key, episode in indexed.items():
        stop = int(episode["steps"])
        schedule = sorted(events[key])
        events[key] = schedule
        assert key[0] or not schedule
        assert all(1 <= step <= stop and 0 <= agent < 3 for step, agent in schedule)
        assert all(right[0] - left[0] >= 5 for left, right in zip(schedule, schedule[1:]))
        assert int(episode["frozen_steps"]) == sum(min(5, stop - step + 1) for step, _ in schedule)
    return indexed, events


def summarize(output, seeds):
    table = []
    for panel in PROTOCOL["panels"]:
        for contrast, first, second in (("B-A", "B", "A"), ("D_real-D_native", "D", "N")):
            for seed in seeds:
                (arm, arm_events), (reference, reference_events) = [
                    load_episodes(output, k, seed, panel) for k in (first, second)
                ]
                assert set(arm) == set(reference)
                for probability in PROTOCOL["test_probabilities"]:
                    keys = [k for k in arm if k[0] == probability]
                    matched_events = 0
                    for key in keys:
                        cut = min(int(arm[key]["steps"]), int(reference[key]["steps"]))
                        prefix = [event for event in arm_events[key] if event[0] <= cut]
                        assert prefix == [event for event in reference_events[key] if event[0] <= cut]
                        matched_events += len(prefix)
                    counts = [sum(records[key]["outcome"] == "success" for key in keys)
                              for records in (arm, reference)]
                    table.append(dict(panel=panel, contrast=contrast, training_seed=seed, probability=probability,
                                      n=len(keys), success_arm=counts[0], success_reference=counts[1],
                                      difference_pp=100 * (counts[0] - counts[1]) / len(keys),
                                      return_difference=mean(float(arm[key]["team_return"]) -
                                                             float(reference[key]["team_return"]) for key in keys),
                                      floor_arm=sum(arm[key]["outcome"] == "failure" for key in keys),
                                      floor_reference=sum(reference[key]["outcome"] == "failure" for key in keys),
                                      matched_freeze_events=matched_events))
    with (output / "paired_by_seed.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    print(f"Audited {sum(2 * row['n'] for row in table)} new evaluation episodes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--import-training", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--seeds", type=int, nargs="+", choices=PROTOCOL["training_seeds"],
                        default=PROTOCOL["training_seeds"])
    parser.add_argument("--worker-panel", nargs=3, metavar=("MODEL", "SEED", "PANEL"), help=argparse.SUPPRESS)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    if args.worker_panel:
        kind, raw_seed, panel = args.worker_panel
        evaluate_panel(archive, output, kind, int(raw_seed), panel)
        return
    fits = [(kind, seed) for seed in args.seeds for kind in KINDS]
    if not args.summarize_only:
        output.mkdir(parents=True, exist_ok=True)
        if args.import_training is not None:
            for kind, seed in fits:
                stage_fit(args.import_training.resolve(), kind, seed)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            jobs = [pool.submit(subprocess_panel, archive, output, kind, seed, panel)
                    for kind, seed in fits for panel in PROTOCOL["panels"]]
            for job in jobs:
                job.result()
        for kind, seed in fits:
            combine_provenance(output, kind, seed)
    summarize(output, args.seeds)


if __name__ == "__main__":
    main()
