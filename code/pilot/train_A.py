"""Fresh Method B with the exact A81 training hyperparameters and initial weights."""

import argparse
import ast
from dataclasses import asdict, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import pickle
import sys
import time

WORK = Path(__file__).resolve().parent
PROJECT = WORK / "source"
if not PROJECT.is_dir():
    PROJECT = WORK.parents[1] / "output/code/COMP4900_balance_implementation"
sys.path.insert(0, str(PROJECT))

import torch
from benchmarl.experiment import Experiment
from robust_balance.benchmarl_adapter import RobustBalanceTask
from robust_balance.config import BalanceConfig, FREEZE_PROBABILITIES
from robust_balance.logging import TrainingMetricsCallback
from training_checks import invariant_spec
from b_training import BTrainingCallback, write_json


def make_experiment(destination, *, frames=4096000, audited=True, keep_last_gae=False, checkpoint=True):
    reference = json.loads((WORK / "A81_reference_training.json").read_text())
    with (WORK / "A81_reference_config.pkl").open("rb") as stream:
        _, task_values, algorithm, model, seed, settings, critic = [pickle.load(stream) for _ in range(7)]
    assert task_values == reference["task"] and asdict(algorithm) == reference["algorithm"]
    assert asdict(settings) == reference["experiment"]
    assert seed == 0 and task_values["method"] == "A"
    assert critic.num_cells == [64, 64] and critic.activation_class is torch.nn.Tanh
    critic = replace(critic, num_cells=[128, 128])
    task = BalanceConfig(**task_values)
    settings.save_folder = str(destination)
    settings.max_n_frames, settings.max_n_iters = frames, None
    settings.restore_file = settings.restore_map_location = None
    if not checkpoint:
        settings.checkpoint_interval = 0
        settings.checkpoint_at_end = False
        settings.loggers = []
    assert task.probabilities == (0.0,) and not task.extended
    assert task.actor_dim == 17 and task.max_steps == 450 and task.freeze_duration == 5
    assert task.num_envs == 64 and task.evaluation_probability is None
    assert settings.gamma == .99 and settings.lr == .0003
    assert settings.on_policy_n_minibatch_iters == 15 and settings.on_policy_minibatch_size == 1024
    assert algorithm.clip_epsilon == .2 and algorithm.entropy_coef == .005 and algorithm.lmbda == .95
    assert algorithm.minibatch_advantage is False
    destination.mkdir(parents=True, exist_ok=True)
    callback = BTrainingCallback(invariant_spec("e64_t64"), destination / "progress.json",
                                 keep_last_gae=keep_last_gae) if audited else None
    experiment = Experiment(task=RobustBalanceTask(task), algorithm_config=algorithm,
                            model_config=model, critic_model_config=critic, seed=seed, config=settings,
                            callbacks=([callback, TrainingMetricsCallback()] if audited else []))
    initial = {}
    for group, loss in experiment.losses.items():
        for role, parameters in (("actor", loss.actor_network_params), ("critic", loss.critic_network_params)):
            for key, value in parameters.flatten_keys().items():
                tensor = value.detach().cpu().contiguous()
                initial[f"{group}/{role}/{key}"] = dict(shape=list(tensor.shape), dtype=str(tensor.dtype),
                    sha256=hashlib.sha256(tensor.numpy().tobytes()).hexdigest())
    assert {k:v for k,v in initial.items() if "/actor/" in k} == {k:v for k,v in reference["initial_weights"].items() if "/actor/" in k}, "Actor initialization must match A81"
    assert sum(__import__("math").prod(v["shape"]) for k,v in initial.items() if "/critic/" in k) == 22913
    return experiment, callback, initial, reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=int, default=4096000)
    parser.add_argument("--destination", type=Path, default=WORK / "training")
    args = parser.parse_args()
    if args.frames < 4096 or args.frames % 4096:
        parser.error("frames must be a positive multiple of 4096")
    destination = args.destination.resolve()
    record = destination / "training-job.json"
    if record.exists():
        raise FileExistsError("Training metadata already exists; use a new destination")
    torch.set_num_threads(4)
    experiment, callback, initial, reference = make_experiment(destination, frames=args.frames)
    task = experiment.task.config
    differences = {name: [reference["task"][name], value] for name, value in task.items()
                   if reference["task"][name] != value}
    assert not differences
    settings = asdict(experiment.config)
    setting_changes = {name: [reference["experiment"][name], value] for name, value in settings.items()
                       if reference["experiment"][name] != value}
    assert set(setting_changes) <= {"save_folder", "max_n_frames"}
    critical = {name: hashlib.sha256((PROJECT / name).read_bytes()).hexdigest()
                for name in reference["source_sha256"] if name.startswith("robust_balance/")}
    for name, sha in critical.items():
        assert sha == reference["source_sha256"][name], name
    metadata = dict(status="training", started_utc=datetime.now(timezone.utc).isoformat(),
                    run=str(experiment.folder_name), task=task, experiment=settings,
                    algorithm=asdict(experiment.algorithm_config), initial_weights=initial,
                    initialization="fresh seed=0; actor initialization verified identical to A81; critic initialized from scratch",
                    critic_change=dict(hidden_widths_before=[64,64], hidden_widths_after=[128,128], activation="Tanh", input_dim=48, output_dim=1, parameter_count_before=7361, parameter_count_after=22913),
                    exact_training_command=[sys.executable, "-B", "-u", "train_A.py"], task_differences_from_A81=differences,
                    settings_differences_from_A81=setting_changes,
                    actor_advantage_normalization=False, gae_frequency="once_per_collection",
                    rollout_shape=[64, 64], expected_optimizer_steps_per_network=args.frames // 4096 * 60,
                    source_sha256=critical, reference_A81_checkpoint_sha256=(
                        "a7cf0834cd8f8077fb50ceb0c4e42faac136bf91c4390f880a74adf19f749f7e"),
                    torch_threads=torch.get_num_threads(), python_executable=sys.executable,
                    evaluation_plan=dict(split="validation", episodes_per_probability=100,
                                         probabilities=[0.0],
                                         episode_seed_offset=20000, freeze_seed_offset=20000))
    write_json(record, metadata)
    write_json(WORK / "training-settings.json", metadata)
    print(json.dumps({"training_started": True, "run": metadata["run"], "frames": args.frames,
                      "method": "A", "probabilities": [0.0]}), flush=True)
    started = time.monotonic()
    try:
        experiment.run()
        assert experiment.total_frames == args.frames
        assert callback.totals["actor_optimizer_steps"] == args.frames // 4096 * 60
        assert callback.excluded_agent_steps == 0
        metadata["status"] = "complete"
    except BaseException as error:
        metadata["status"], metadata["error"] = "interrupted" if isinstance(error, KeyboardInterrupt) else "failed", repr(error)
        raise
    finally:
        metadata["wall_seconds"] = time.monotonic() - started
        metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
        metadata["completed_frames"] = experiment.total_frames
        metadata["audit"] = callback.audit_state()
        metadata["excluded_agent_steps"] = callback.excluded_agent_steps
        write_json(record, metadata)


if __name__ == "__main__":
    main()

