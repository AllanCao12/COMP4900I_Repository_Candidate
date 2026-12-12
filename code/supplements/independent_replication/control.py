"""Train or evaluate the native-derived observation control using the unified archive."""

import argparse
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parent
DEFAULT_ARCHIVE = ROOT.parent.parent
if not (DEFAULT_ARCHIVE / "model_index.csv").is_file():
    DEFAULT_ARCHIVE = DEFAULT_ARCHIVE / "COMP4900_Paper_Complete_Archive"
PROTOCOL = json.loads((ROOT / "protocol.json").read_text(encoding="utf-8"))
INPUT_KIND = "parameter_matched_native_derived_ball_beam"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def install_native_derived_input(archive):
    unified = archive / "code" / "unified"
    sys.path[:0] = [str(unified / "source"), str(unified)]
    import torch
    from robust_balance import environment

    build = environment.build_observations

    def control_observations(native, flags, positions, velocities, extended):
        actor, critic = build(native, flags, positions, velocities, False)
        if not extended:
            return actor, critic
        velocity = native[..., 2:4]
        ball = torch.cat((-native[..., 4:6], native[..., 10:12] - velocity), dim=-1)
        beam = torch.cat((-native[..., 6:8], native[..., 12:14] - velocity), dim=-1)
        return torch.cat((actor, ball, beam), dim=-1), critic

    environment.build_observations = control_observations
    return unified


def train(args, unified):
    import torch
    from benchmarl.experiment import ExperimentConfig
    from benchmarl.models import MlpConfig
    from epoch_gae import EpochGAEExperiment
    from robust_balance.benchmarl_adapter import AnonymousActorConfig, MaskedMappoConfig, RobustBalanceTask
    from robust_balance.config import BalanceConfig
    from robust_balance.evaluate import load_saved_actor
    from robust_balance.logging import TrainingMetricsCallback
    from training_checks import TrainingInvariantCallback, verify_saved_invariants

    if torch.get_num_threads() != PROTOCOL["training_cpu_threads"]:
        raise RuntimeError("The control requires the archived training thread count.")

    source = unified / "selected_settings.json"
    selected = json.loads(source.read_text(encoding="utf-8"))
    settings = ExperimentConfig.get_from_yaml()
    for key, value in selected["experiment"].items():
        setattr(settings, key, value)
    settings.sampling_device = settings.train_device = settings.buffer_device = "cpu"
    settings.max_n_frames = args.frames
    settings.max_n_iters = None
    settings.restore_file = settings.restore_map_location = None
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    settings.save_folder = str(output)
    if args.frames < 1 or args.frames % settings.on_policy_collected_frames_per_batch:
        raise ValueError("Frame budget must be a positive integer multiple of the collection batch.")
    task = replace(BalanceConfig(**selected["task"]), method=args.method, seed=args.seed,
                   freeze_seed=args.seed + 10000, num_envs=settings.on_policy_n_envs_per_worker,
                   device="cpu")
    invariants = selected["invariants"]
    critic = MlpConfig(num_cells=[64, 64], layer_class=torch.nn.Linear, activation_class=torch.nn.Tanh)
    experiment = EpochGAEExperiment(
        refresh_gae_each_epoch=invariants["refresh_gae_each_epoch"], task=RobustBalanceTask(task),
        algorithm_config=MaskedMappoConfig(**selected["algorithm"]),
        model_config=AnonymousActorConfig(), critic_model_config=critic, seed=args.seed, config=settings,
        callbacks=[TrainingInvariantCallback(invariants), TrainingMetricsCallback()],
    )
    started = perf_counter()
    experiment.run()
    checkpoint, = output.glob(f"*/checkpoints/checkpoint_{args.frames}.pt")
    saved = torch.load(checkpoint, map_location="cpu", weights_only=False)
    verify_saved_invariants(saved["training_invariants"], invariants, args.frames, saved)
    actor, config, metadata = load_saved_actor(checkpoint, "cpu")
    count = sum(parameter.numel() for parameter in actor.parameters())
    assert count == 7284
    assert metadata["training_seed"] == args.seed and config.method == args.method
    config_file = checkpoint.parent.parent / "config.pkl"
    record = {
        "input": INPUT_KIND,
        "method": args.method,
        "seed": args.seed,
        "frames": args.frames,
        "threads": torch.get_num_threads(),
        "elapsed_seconds": perf_counter() - started,
        "actor_parameters": count,
        "settings_sha256": sha256(source),
        "protocol_sha256": sha256(ROOT / "protocol.json"),
        "checkpoint_sha256": sha256(checkpoint),
        "config_sha256": sha256(config_file),
    }
    (config_file.parent / "observation_control.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Audited {checkpoint.name} for {args.method} seed {args.seed}, {args.frames} frames.")


def evaluate(args):
    import torch
    from robust_balance.evaluate import evaluate_checkpoints

    if torch.get_num_threads() != PROTOCOL["evaluation_cpu_threads"]:
        raise RuntimeError("The control requires the archived evaluation thread count.")

    checkpoint = args.checkpoint.resolve()
    marker = checkpoint.parent.parent / "observation_control.json"
    record = json.loads(marker.read_text(encoding="utf-8"))
    if (record["input"] != INPUT_KIND or record["checkpoint_sha256"] != sha256(checkpoint)
            or record["config_sha256"] != sha256(marker.with_name("config.pkl"))
            or record["frames"] != PROTOCOL["training_frames"]
            or record["protocol_sha256"] != sha256(ROOT / "protocol.json")):
        raise ValueError("Use an audited full-budget checkpoint from this observation control.")
    args.output.mkdir(parents=True, exist_ok=False)
    provenance = {**record, "evaluation_driver_sha256": sha256(Path(__file__))}
    (args.output / "control_provenance.json").write_text(
        json.dumps(provenance, indent=2) + "\n", encoding="utf-8"
    )
    for panel, offsets in PROTOCOL["panels"].items():
        result = evaluate_checkpoints(
            [checkpoint], args.output / panel, episodes=PROTOCOL["episodes_per_checkpoint_panel_rate"],
            probabilities=PROTOCOL["test_probabilities"], split="test", device="cpu",
            episode_seed=offsets["episode_seed_offset"], freeze_seed=offsets["freeze_seed_offset"],
        )
        assert len(result["episodes"]) == (
            PROTOCOL["episodes_per_checkpoint_panel_rate"] * len(PROTOCOL["test_probabilities"])
        )
        print(f"{panel}: {len(result['episodes'])} evaluations for {record['method']} seed {record['seed']}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    commands = parser.add_subparsers(dest="mode", required=True)
    fitting = commands.add_parser("train")
    fitting.add_argument("--method", choices=PROTOCOL["methods"], required=True)
    fitting.add_argument("--seed", type=int, choices=PROTOCOL["training_seeds"], required=True)
    fitting.add_argument("--frames", type=int, default=PROTOCOL["training_frames"])
    fitting.add_argument("--output", type=Path, required=True)
    evaluation = commands.add_parser("evaluate")
    evaluation.add_argument("--checkpoint", type=Path, required=True)
    evaluation.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    threads = PROTOCOL["training_cpu_threads"] if args.mode == "train" else PROTOCOL["evaluation_cpu_threads"]
    os.environ["OMP_NUM_THREADS"] = str(threads)
    os.environ["MKL_NUM_THREADS"] = str(threads)
    unified = install_native_derived_input(args.archive.resolve())
    if args.mode == "train":
        train(args, unified)
    else:
        evaluate(args)


if __name__ == "__main__":
    main()
