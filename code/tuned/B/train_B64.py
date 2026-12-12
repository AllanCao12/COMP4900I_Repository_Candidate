"""Train fresh Method B without team observations and a 64x64 critic."""

import argparse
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
sys.path.insert(0, str(PROJECT))
import torch
from benchmarl.experiment import Experiment
from benchmarl.models import MlpConfig
from benchmarl.experiment.callback import Callback
from robust_balance.benchmarl_adapter import RobustBalanceTask
from robust_balance.config import BalanceConfig, FREEZE_PROBABILITIES
from robust_balance.logging import TrainingMetricsCallback
from b_training import write_json
from training_checks import invariant_spec
from trial_callbacks import TrialCallback


class RequestedNormalization(Callback):
    def __init__(self, enabled):
        super().__init__()
        self.enabled = enabled

    def on_setup(self):
        for loss in self.experiment.losses.values():
            loss.normalize_actor_advantages = self.enabled


def make_experiment(key, destination, *, frames=4096000, audited=True, keep_last_gae=False, checkpoint=True, training_seed=0):
    plan = json.loads((WORK / "plan.json").read_text())
    definition = plan["variants"][key]
    with (WORK / "A81_reference_config.pkl").open("rb") as stream:
        _, task_values, algorithm, model, seed, settings, critic = [pickle.load(stream) for _ in range(7)]
    assert seed == 0 and critic.num_cells == [64,64] and critic.activation_class is torch.nn.Tanh

    for name,value in definition.get('algorithm',{}).items():
        assert name in ('lmbda','clip_epsilon','entropy_coef')
        setattr(algorithm,name,value)
    task = replace(BalanceConfig(**task_values), method="B", seed=training_seed, freeze_seed=10000+training_seed)
    assert task.probabilities == FREEZE_PROBABILITIES and task.evaluation_probability is None
    assert task.max_steps == 450 and task.freeze_duration == 5 and task.actor_dim == 17
    settings.save_folder = str(destination)
    settings.max_n_frames, settings.max_n_iters = frames, None
    settings.on_policy_n_minibatch_iters = definition["ppo_epochs"]
    settings.restore_file = settings.restore_map_location = None
    if not checkpoint:
        settings.checkpoint_interval = 0
        settings.checkpoint_at_end = False
        settings.loggers = []
    spec = invariant_spec("e64_t64")
    spec.update(normalize_actor_advantages=definition["normalize_actor_advantages"],
                ppo_epochs=definition["ppo_epochs"], minibatch_size=1024,
                gamma=settings.gamma, gae_lambda=algorithm.lmbda, clip_epsilon=algorithm.clip_epsilon,
                entropy_coef=algorithm.entropy_coef)
    callback_cls = TrialCallback
    if 'success_bonus' in definition:
        from success_bonus_trial import SuccessBonusTrialCallback
        assert audited, 'Success bonus requires an audited training run'
        callback_cls = SuccessBonusTrialCallback
    callback = callback_cls(spec, destination / "progress.json", definition,
                             keep_last_gae=keep_last_gae) if audited else None
    destination.mkdir(parents=True, exist_ok=True)
    experiment = Experiment(task=RobustBalanceTask(task), algorithm_config=algorithm,
                            model_config=model, critic_model_config=critic, seed=training_seed, config=settings,
                            callbacks=([callback, TrainingMetricsCallback()] if audited else
                                       [RequestedNormalization(definition["normalize_actor_advantages"])]))

    initial = {}
    for group, loss in experiment.losses.items():
        for role, parameters in (("actor", loss.actor_network_params), ("critic", loss.critic_network_params)):
            for name, value in parameters.flatten_keys().items():
                tensor = value.detach().cpu().contiguous()
                initial[f"{group}/{role}/{name}"] = dict(shape=list(tensor.shape), dtype=str(tensor.dtype),
                    sha256=hashlib.sha256(tensor.numpy().tobytes()).hexdigest())

    assert sum(__import__('math').prod(v['shape']) for k,v in initial.items() if '/critic/' in k)==7361
    if training_seed == 0: assert initial == json.loads((WORK / "A81_reference_training.json").read_text())["initial_weights"]
    return experiment, callback, definition, initial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--seed", type=int, choices=(1,2), required=True)
    args = parser.parse_args()
    frames=4096 if args.smoke else 4096000
    plan = json.loads((WORK / "plan.json").read_text())
    destination = WORK / (("smoke_seed" if args.smoke else "seed") + str(args.seed))
    if (destination / "training-job.json").exists():
        raise FileExistsError("Refusing a duplicate training trial")
    torch.set_num_threads(4)
    experiment, callback, definition, initial = make_experiment(args.variant, destination, frames=frames, checkpoint=not args.smoke, training_seed=args.seed)
    metadata = dict(status="training", variant=args.variant, definition=definition,
                    started_utc=datetime.now(timezone.utc).isoformat(), pid=__import__("os").getpid(),
                    run=str(experiment.folder_name), task=experiment.task.config,
                    initial_experiment=asdict(experiment.config), algorithm=asdict(experiment.algorithm_config),
                    initial_weights=initial, training_seed=args.seed, fresh_initialization=True, actor_obs_dim=17, critic_obs_dim=48, exact_training_command=[sys.executable, "-B", "-u", "train_B64.py", "--variant", args.variant, "--seed", str(args.seed)],
                    training_probabilities=list(FREEZE_PROBABILITIES), evaluation_probability=.05,
                    target_frames=frames, critic_hidden_widths=[64,64], critic_activation="Tanh", gae_frequency="once_per_collection",
                    expected_updates_per_network=(frames // 4096) * definition["ppo_epochs"] * 4,
                    torch_threads=torch.get_num_threads(),
                    source_sha256={str(p.relative_to(PROJECT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in (PROJECT / "robust_balance").glob("*.py")},
                    runner_sha256={name: hashlib.sha256((WORK / name).read_bytes()).hexdigest()
                                   for name in (("train_B64.py", "trial_callbacks.py", "b_training.py", "training_checks.py", "run_B64.py", "plan.json") + (("success_bonus_trial.py",) if "success_bonus" in definition else ()))})
    path = destination / "training-job.json"
    write_json(path, metadata)

    print(json.dumps({"variant": args.variant, "training_started": True, "definition": definition,
                      "run": metadata["run"]}), flush=True)
    started = time.monotonic()
    try:
        experiment.run()
        assert experiment.total_frames == frames and callback.excluded_agent_steps > 0
        assert callback.totals["actor_optimizer_steps"] == metadata["expected_updates_per_network"]
        assert callback.totals["critic_optimizer_steps"] == metadata["expected_updates_per_network"]
        metadata["status"] = "complete"
    except BaseException as error:
        metadata["status"], metadata["error"] = "failed", repr(error)
        raise
    finally:
        metadata["wall_seconds"] = time.monotonic() - started
        metadata["completed_frames"] = experiment.total_frames
        metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
        metadata["actual_audit"] = callback.audit_state()
        metadata["final_learning_rate"] = callback.spec["learning_rate"]
        write_json(path, metadata)


if __name__ == "__main__":
    main()

