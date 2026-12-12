"""Train the ordered team-observation variants from independent fresh seed-0 initializations."""
import argparse
import csv
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys
from datetime import datetime, timezone

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "source"))
import torch
from benchmarl.experiment import Experiment, ExperimentConfig
from benchmarl.models import MlpConfig
from robust_balance.benchmarl_adapter import AnonymousActorConfig, MaskedMappoConfig, RobustBalanceTask
from robust_balance.config import BalanceConfig
from robust_balance.logging import TrainingMetricsCallback
from training_checks import TrainingInvariantCallback, invariant_spec

ap = argparse.ArgumentParser()
ap.add_argument("variant", choices=["clip_010", "lambda_090", "epochs_10"])
ap.add_argument("--seed", type=int, choices=(1,2), required=True)
args = ap.parse_args()
variant = args.variant
method, p = "C", 0.0
lr = 0.0003
entropy = 0.005
advnorm = False
clip = 0.10 if variant == "clip_010" else 0.20
gae_lambda = 0.90 if variant == "lambda_090" else 0.95
epochs = 10 if variant == "epochs_10" else 15
data = json.loads((root / "A_reference.json").read_text(encoding="utf-8-sig"))
exp_config = data["experiment"]
out = root / f"seed{args.seed}"
out.mkdir(exist_ok=False)
frames = 4096000
settings = ExperimentConfig(**(exp_config | {
    "save_folder": str(out), "lr": lr, "max_n_frames": frames, "max_n_iters": None, "on_policy_n_minibatch_iters": epochs,
    "restore_file": None, "restore_map_location": None, "evaluation": False,
}))
task = BalanceConfig(**(data["task"] | {
    "method": method, "seed": args.seed, "freeze_seed": 10000 + args.seed,
    "fixed_training_probability": p, "evaluation_probability": None,
}))
assert task.actor_dim == 25 and task.probabilities == (p,)
torch.set_num_threads(4)
spec = invariant_spec("e64_t64")
spec.update(normalize_actor_advantages=advnorm, learning_rate=lr, entropy_coef=entropy,
            ppo_epochs=epochs, minibatch_size=1024, gae_lambda=gae_lambda, clip_epsilon=clip)
data["algorithm"].update(entropy_coef=entropy, lmbda=gae_lambda, clip_epsilon=clip)

class TeamAudit(TrainingInvariantCallback):
    frozen_count = 0
    def on_batch_collected(self, batch):
        super().on_batch_collected(batch)
        obs = batch["agents", "observation"]
        assert obs.shape[-1] == 25 and batch["state"].shape[-1] == 48
        assert torch.isfinite(obs).all()
        mask = batch["next", "agents", "actor_loss_mask"]
        frozen = batch["next", "agents", "info", "frozen"]
        assert torch.equal(mask, 1 - obs[..., 16:17])
        assert torch.equal(mask.bool(), ~frozen)
        assert torch.equal(batch["next", "agents", "info", "executed_action"],
                           batch["agents", "action"].clamp(-1, 1).masked_fill(frozen, 0))
        self.frozen_count += int(frozen.sum())
        assert (self.frozen_count == 0) == (p == 0)

audit = TeamAudit(spec)
exp = Experiment(
    task=RobustBalanceTask(task), algorithm_config=MaskedMappoConfig(**data["algorithm"]),
    model_config=AnonymousActorConfig(),
    critic_model_config=MlpConfig(num_cells=[64, 64], layer_class=torch.nn.Linear,
                                 activation_class=torch.nn.Tanh),
    seed=args.seed, config=settings, callbacks=[audit, TrainingMetricsCallback()],
)
metadata = {
    "variant": f"C_{variant}", "internal_method": method, "training_seed": args.seed,
    "task": asdict(task), "training_probabilities": [p], "actor_obs_dim": 25,
    "critic_dim": 48, "experiment": asdict(settings), "algorithm": data["algorithm"],
    "invariants": spec, "started_utc": datetime.now(timezone.utc).isoformat(),
    "source_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in
                      sorted((root / "source" / "robust_balance").glob("*.py"))},
}
(out / "training-settings.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
exp.run()
assert exp.total_frames == frames
assert audit.totals["actor_optimizer_steps"] == audit.totals["critic_optimizer_steps"] == (frames // 4096) * epochs * (4096 // 1024)
checkpoint = exp.folder_name / "checkpoints" / f"checkpoint_{frames}.pt"
assert checkpoint.is_file()
metadata.update(completed_frames=exp.total_frames, freeze_samples=audit.frozen_count,
                checkpoint=str(checkpoint), checkpoint_sha256=hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
                audit=audit.audit_state(), finished_utc=datetime.now(timezone.utc).isoformat())
(out / "completed.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")


