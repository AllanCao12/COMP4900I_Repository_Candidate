"""Verify every control model against the original fits and the training protocol."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import sys

from control import DEFAULT_ARCHIVE, INPUT_KIND, PROTOCOL, ROOT, sha256


def protocol_digest(seed):
    extension = PROTOCOL["seed_extension"]
    if seed in extension["inherited_seeds"]:
        return sha256(ROOT / extension["inherited_protocol"])
    return sha256(ROOT / "protocol.json")


def copy_runs(training_root, seeds):
    for method in PROTOCOL["methods"]:
        for seed in seeds:
            tag = f"{method}{seed}"
            frame = PROTOCOL["training_frames"]
            checkpoint, = (training_root / tag).glob(f"*/checkpoints/checkpoint_{frame}.pt")
            run = checkpoint.parent.parent
            target = ROOT / "models" / tag
            (target / "checkpoints").mkdir(parents=True, exist_ok=False)
            shutil.copy2(checkpoint, target / "checkpoints" / checkpoint.name)
            for name in ("config.pkl", "observation_control.json", "learning_curve.csv",
                         "training_invariants.csv", "gae_batches.csv"):
                shutil.copy2(run / name, target / name)
            shutil.copytree(training_root / f"{tag}_evaluation", ROOT / "evaluations" / tag)


def audit(archive):
    unified = archive / "code" / "unified"
    sys.path[:0] = [str(unified / "source"), str(unified)]
    import torch
    from robust_balance.evaluate import load_saved_actor
    from training_checks import verify_saved_invariants

    torch.set_num_threads(1)
    settings = unified / "selected_settings.json"
    spec = json.loads(settings.read_text(encoding="utf-8"))["invariants"]
    records = []
    for method in PROTOCOL["methods"]:
        for seed in PROTOCOL["training_seeds"]:
            tag = f"{method}{seed}"
            original_group = ("unified_extension" if seed in PROTOCOL["seed_extension"]["new_seeds"]
                              else "unified_original")
            ref_path = archive / "evidence" / "raw_evaluations" / original_group / tag / "checkpoint_audit.json"
            reference = json.loads(ref_path.read_text(encoding="utf-8"))
            folder = ROOT / "models" / tag
            record = json.loads((folder / "observation_control.json").read_text(encoding="utf-8"))
            assert (record["input"], record["method"], record["seed"]) == (INPUT_KIND, method, seed)
            assert record["threads"] == PROTOCOL["training_cpu_threads"]
            assert record["settings_sha256"] == sha256(settings)
            assert record["protocol_sha256"] == protocol_digest(seed)
            frames = PROTOCOL["training_frames"]
            checkpoint = folder / "checkpoints" / f"checkpoint_{frames}.pt"
            assert record["checkpoint_sha256"] == sha256(checkpoint)
            assert record["config_sha256"] == sha256(folder / "config.pkl")
            actor, config, metadata = load_saved_actor(checkpoint, "cpu")
            assert metadata["training_seed"] == seed
            assert asdict(config) == reference["task"]
            assert metadata["training_signature"] == reference["signature"]
            assert all(torch.isfinite(weight).all() for weight in actor.parameters())
            assert sum(weight.numel() for weight in actor.parameters()) == record["actor_parameters"] == 7284
            saved = torch.load(checkpoint, map_location="cpu", weights_only=False)
            assert saved["epoch_gae"]["native_source_sha256"] == reference["update_audit"]["native_source_sha256"]
            verify_saved_invariants(saved["training_invariants"], spec, frames, saved)
            records.append(dict(**record, original_checkpoint_sha256=reference["sha256"],
                                original_training_signature_matched=True,
                                native_training_source_matched=True, updates=saved["epoch_gae"]["totals"]))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--import-runs", type=Path)
    parser.add_argument("--import-seeds", type=int, nargs="+", choices=PROTOCOL["training_seeds"],
                        default=PROTOCOL["training_seeds"])
    parser.add_argument("--audit-output", type=Path)
    args = parser.parse_args()
    if args.import_runs is not None:
        copy_runs(args.import_runs.resolve(), args.import_seeds)
    records = audit(args.archive.resolve())
    if args.audit_output is not None:
        with args.audit_output.open("x", encoding="utf-8") as stream:
            json.dump(records, stream, indent=2)
            stream.write("\n")
    print(f"Matched training settings and source hashes for {len(records)} parameter-matched controls.")


if __name__ == "__main__":
    main()
