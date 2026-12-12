"""Evaluate all locked unified policies at a 1% freeze-start probability."""

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import csv
from datetime import datetime, timezone
from hashlib import file_digest
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4


ROOT = Path(__file__).resolve().parent
LOCKED_PRIMARY_PROTOCOL_PATH = "evidence/unified_protocol/protocol.json"
PRIMARY_PROTOCOL_PATH = "evidence/raw_evaluations/unified_original/protocol.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def resolve_locked_archive_path(archive, name):
    # The archived 1% run plan pins the protocol with its original path key.
    if name == LOCKED_PRIMARY_PROTOCOL_PATH:
        relocated = archive / PRIMARY_PROTOCOL_PATH
        if relocated.is_file():
            return relocated
    return archive / name


def entries(archive, protocol):
    for name, expected in protocol["archive_hashes"].items():
        if sha256(resolve_locked_archive_path(archive, name)) != expected:
            raise ValueError(f"Archive file differs from the locked record: {name}")
    original = read_json(resolve_locked_archive_path(archive, LOCKED_PRIMARY_PROTOCOL_PATH))
    extension = read_json(archive / "evidence/seed_extension/protocol.json")
    episodes = protocol["episodes_per_checkpoint_rate"]
    scenario_seeds = list(range(3_000_000 + protocol["episode_seed_offset"],
                                3_000_000 + protocol["episode_seed_offset"] + episodes))
    freeze_seeds = list(range(3_500_000 + protocol["freeze_seed_offset"],
                              3_500_000 + protocol["freeze_seed_offset"] + episodes))
    for prior in (original, extension):
        if (prior["seeds"], prior["freeze_seeds"], prior["frames"], prior["horizon"], prior["freeze_duration"]) != (
            scenario_seeds, freeze_seeds, protocol["frames"], protocol["horizon"], protocol["freeze_duration"]
        ):
            raise ValueError("The locked follow-up differs from the archived primary panel")
    source = archive / "code/unified"
    for name, expected in original["train_source_sha256"].items():
        if sha256(source / name) != expected:
            raise ValueError(f"Unified source differs from the archived record: {name}")
    with (archive / "model_index.csv").open(encoding="utf-8-sig", newline="") as stream:
        index = {row["model"]: row for row in csv.DictReader(stream) if row["experiment"] == "unified"}
    selected = []
    for method, seed in product(protocol["methods"], protocol["training_seeds"]):
        row = index[f"{method}{seed}"]
        if (row["method"], int(row["training_seed"]), int(row["frames"])) != (method, seed, protocol["frames"]):
            raise ValueError(f"Unexpected indexed model: {row['model']}")
        checkpoint, config = ((archive / row[k]).resolve() for k in ("checkpoint", "config"))
        if not (checkpoint.is_relative_to(archive / "models") and config == checkpoint.parent.parent / "config.pkl"):
            raise ValueError(f"Unexpected model paths: {row['model']}")
        if (sha256(checkpoint), sha256(config)) != (row["sha256"], row["config_sha256"]):
            raise ValueError(f"Model or config hash mismatch: {row['model']}")
        selected.append(row)
    return selected


def evaluate(archive, output, protocol, model):
    tag = model["model"]
    target = output / tag
    if target.exists():
        manifest = read_json(target / protocol["split"] / "manifest.json")
        if manifest["status"] != "complete" or manifest["completed_episodes"] != protocol["episodes_per_checkpoint_rate"]:
            raise ValueError(f"Unexpected existing output {target}; preserve it before starting a replacement job.")
        print(f"Using recorded run {tag}", flush=True)
        return

    attempt = output / "attempts" / f"{tag}_{uuid4().hex[:10]}"
    attempt.mkdir(parents=True)
    env = os.environ | {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    command = [sys.executable, "-B", "-m", "robust_balance.evaluate", "--checkpoints",
               str(archive / model["checkpoint"]), "--output-dir", str(attempt), "--split", protocol["split"],
               "--episode-seed", str(protocol["episode_seed_offset"]), "--freeze-seed", str(protocol["freeze_seed_offset"]),
               "--episodes", str(protocol["episodes_per_checkpoint_rate"]), "--probabilities", str(protocol["probability"]),
               "--device", "cpu"]
    print(f"Starting {tag}", flush=True)
    with (attempt / "runner.log").open("wb") as log:
        subprocess.run(command, cwd=archive / "code/unified/source", env=env, check=True, stdout=log, stderr=subprocess.STDOUT)
    attempt.rename(target)
    print(f"Completed {tag}", flush=True)


def isolated_finished(directory):
    if directory is None:
        return False
    return all((directory / f"{method}{seed}-{arm}.{extension}").is_file()
               for method, seed, arm, extension in product("CD", range(3), ("real", "native_derived"), ("csv", "json")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=2, choices=(1, 2, 3, 4))
    parser.add_argument("--expand-after-isolated", type=Path, help="Raise the worker limit to four after all 12 isolated-freeze seed 0–2 runs finish")
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    protocol_path = ROOT / "protocol.json"
    protocol = read_json(protocol_path)
    models = entries(archive, protocol)
    output.mkdir(parents=True, exist_ok=True)
    plan_path = output / "run_plan.json"
    plan = {"protocol_sha256": sha256(protocol_path), "models": models}
    if plan_path.exists():
        previous = read_json(plan_path)
        if any(previous[key] != value for key, value in plan.items()):
            raise ValueError("Existing evaluation directory uses a different locked plan")
    else:
        with plan_path.open("x", encoding="utf-8") as stream:
            json.dump(plan | {"started_utc": datetime.now(timezone.utc).isoformat()}, stream, indent=2)
            stream.write("\n")

    waiting = iter(models)
    active = set()
    exhausted = False
    with ThreadPoolExecutor(max_workers=4 if args.expand_after_isolated is not None else args.workers) as pool:
        while active or not exhausted:
            limit = 4 if isolated_finished(args.expand_after_isolated) else args.workers
            while len(active) < limit and not exhausted:
                model = next(waiting, None)
                if model is None:
                    exhausted = True
                else:
                    active.add(pool.submit(evaluate, archive, output, protocol, model))
            if active:
                done, active = wait(active, timeout=10, return_when=FIRST_COMPLETED)
                for future in done:
                    future.result()


if __name__ == "__main__":
    main()
