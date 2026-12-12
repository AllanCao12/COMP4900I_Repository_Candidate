"""Train clean method A with actor-only thinning matched to the archived B rollout counts."""

import argparse
import csv
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT.parents[1]
PROTOCOL_PATH = ROOT / "protocol.json"
PROTOCOL = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
BATCH_FRAMES = PROTOCOL["frames_per_batch"]
AGENTS = PROTOCOL["agent_count"]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def expected_counts(archive, seed):
    reference = PROTOCOL["references"][str(seed)]
    with (archive / "model_index.csv").open(encoding="utf-8", newline="") as stream:
        model, = [row for row in csv.DictReader(stream)
                  if row["experiment"] == PROTOCOL["checkpoint_group"] and row["model"] == reference["model"]]
    assert model["sha256"] == reference["checkpoint_sha256"] == digest(archive / model["checkpoint"])
    assert model["config_sha256"] == reference["config_sha256"] == digest(archive / model["config"])
    curve = ROOT / reference["training_curve"]
    assert digest(curve) == reference["curve_sha256"]
    with curve.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) * BATCH_FRAMES == PROTOCOL["training_frames"]
    counts = []
    for index, row in enumerate(rows):
        count = float(row["step_frozen_fraction"]) * BATCH_FRAMES
        assert int(row["environment_steps"]) == (index + 1) * BATCH_FRAMES
        assert count.is_integer() and 0 <= count <= BATCH_FRAMES
        counts.append(int(count))
    assert sum(counts) == reference["expected_excluded_actor_steps"]
    return counts


def train(archive, output, seed, smoke):
    unified = archive / "code" / "unified"
    sys.path[:0] = [str(unified / "source"), str(unified)]
    import torch
    from benchmarl.experiment import ExperimentConfig
    from benchmarl.models import MlpConfig
    from epoch_gae import NATIVE_HASHES
    from robust_balance.benchmarl_adapter import AnonymousActorConfig, MaskedMappoConfig, RobustBalanceTask
    from robust_balance.config import BalanceConfig
    from robust_balance.logging import TrainingMetricsCallback
    from training_checks import TrainingInvariantCallback, verify_saved_invariants
    from training_mask import ActorMaskCount, ActorThinningExperiment

    torch.set_num_threads(PROTOCOL["training_cpu_threads"])
    selected = unified / "selected_settings.json"
    assert digest(selected) == PROTOCOL["settings_sha256"]
    recipe = json.loads(selected.read_text(encoding="utf-8"))
    for method in "AB":
        original = archive / "evidence" / "raw_evaluations" / "unified_original" / f"{method}{seed}"
        reference = json.loads((original / "checkpoint_audit.json").read_text(encoding="utf-8"))
        assert reference["update_audit"]["native_source_sha256"] == NATIVE_HASHES
        assert reference["invariants"]["spec"] == recipe["invariants"]
    counts = expected_counts(archive, seed)
    if smoke:
        counts = counts[:1]
    total_frames = len(counts) * BATCH_FRAMES
    mask_seed = int.from_bytes(hashlib.sha256(
        f'{PROTOCOL["mask_rng_domain"]}:{seed}'.encode("ascii")
    ).digest()[:8], "little")

    thinning = ActorMaskCount(counts, mask_seed, BATCH_FRAMES, AGENTS)

    settings = ExperimentConfig.get_from_yaml()
    for key, value in recipe["experiment"].items():
        setattr(settings, key, value)
    settings.sampling_device = settings.train_device = settings.buffer_device = "cpu"
    settings.max_n_frames = total_frames
    settings.max_n_iters = None
    settings.restore_file = settings.restore_map_location = None
    output.mkdir(parents=True, exist_ok=False)
    settings.save_folder = str(output)
    task = replace(BalanceConfig(**recipe["task"]), method="A", seed=seed, freeze_seed=seed + 10000,
                   num_envs=settings.on_policy_n_envs_per_worker, device="cpu")
    assert task.probabilities == (0.0,) and task.actor_dim == 17
    critic = MlpConfig(num_cells=[64, 64], layer_class=torch.nn.Linear, activation_class=torch.nn.Tanh)
    invariants = recipe["invariants"]
    experiment = ActorThinningExperiment(
        mask_control=thinning,
        refresh_gae_each_epoch=invariants["refresh_gae_each_epoch"], task=RobustBalanceTask(task),
        algorithm_config=MaskedMappoConfig(**recipe["algorithm"]), model_config=AnonymousActorConfig(),
        critic_model_config=critic, seed=seed, config=settings,
        callbacks=[TrainingInvariantCallback(invariants), TrainingMetricsCallback(), thinning],
    )
    started = perf_counter()
    experiment.run()
    assert thinning.batch == len(counts) and thinning.total_dropped == sum(counts)
    assert thinning.epochs_verified == len(counts) * PROTOCOL["ppo_epochs"]
    checkpoint, = output.glob(f"*/checkpoints/checkpoint_{total_frames}.pt")
    config = checkpoint.parent.parent / "config.pkl"
    saved = torch.load(checkpoint, map_location="cpu", weights_only=False)
    verify_saved_invariants(saved["training_invariants"], invariants, total_frames, saved)
    assert saved["epoch_gae"]["native_source_sha256"] == NATIVE_HASHES
    mark = dict(control="A_thin", source="B", training_seed=seed, training_frames=total_frames,
                training_cpu_threads=torch.get_num_threads(), independent_mask_seed=mask_seed,
                batches_verified=thinning.batch, epochs_with_exact_mask_verified=thinning.epochs_verified,
                excluded_actor_agent_steps=thinning.total_dropped,
                retained_actor_agent_steps=total_frames * AGENTS - thinning.total_dropped,
                elapsed_seconds=perf_counter() - started, reference=PROTOCOL["references"][str(seed)],
                checkpoint_sha256=digest(checkpoint), config_sha256=digest(config),
                protocol_sha256=digest(PROTOCOL_PATH), runner_sha256=digest(Path(__file__)),
                mask_source_sha256=digest(ROOT / "training_mask.py"),
                counts_sha256=digest(config.with_name("actor_mask_counts.csv")))
    config.with_name("actor_thinning.json").write_text(json.dumps(mark, indent=2) + "\n", encoding="utf-8")
    print(f"A_thin seed {seed}: verified {thinning.batch} masks and {thinning.epochs_verified} epoch checks.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--seed", type=int, choices=PROTOCOL["training_seeds"], required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    train(args.archive.resolve(), args.output.resolve(), args.seed, args.smoke)


if __name__ == "__main__":
    main()
