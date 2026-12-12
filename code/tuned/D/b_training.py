"""Read-only validation of executed B freezes, full-trajectory GAE and real updates."""

from collections import deque
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

import torch

from training_checks import TrainingInvariantCallback
from robust_balance.logging import append_csv


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2) + "\n"
    temporary = path.with_name(path.name + f".{os.getpid()}.partial.json")
    temporary.write_text(payload, encoding="utf-8")
    for attempt in range(50):
        try:
            temporary.replace(path)
            return
        except PermissionError:
            try:
                # A Windows reader may allow writes while denying rename/delete.
                path.write_text(payload, encoding="utf-8")
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
                return
            except PermissionError:
                pass
            if attempt == 49:
                if path.name == "progress.json":
                    path.with_name(f"progress_snapshot_{time.time_ns()}.json").write_text(payload, encoding="utf-8")
                    return
                raise
            time.sleep(.05)


class BTrainingCallback(TrainingInvariantCallback):
    def __init__(self, spec, progress_path, keep_last_gae=False):
        super().__init__(spec, keep_last_gae=keep_last_gae)
        self.progress_path = str(progress_path)
        self.started = time.monotonic()
        self.excluded_agent_steps = 0
        self.frozen_team_steps = 0
        self.checked_team_steps = 0
        self.recent = deque(maxlen=100)

    def on_batch_collected(self, batch):
        super().on_batch_collected(batch)
        observations = batch["agents", "observation"]
        mask = batch["next", "agents", "actor_loss_mask"]
        frozen = batch["next", "agents", "info", "frozen"]
        executed = batch["next", "agents", "info", "executed_action"]
        requested = batch["agents", "action"]
        assert observations.shape[-1] == 25 and batch["state"].shape[-1] == 48
        assert torch.equal(mask, 1 - observations[..., 16:17])
        assert torch.equal(mask.bool(), ~frozen)
        assert int(frozen.squeeze(-1).sum(-1).max()) <= 1
        assert torch.equal(executed, requested.clamp(-1, 1).masked_fill(frozen, 0))
        assert torch.isfinite(batch["agents", "log_prob"]).all()
        excluded = int(frozen.sum())
        team_steps = int(frozen.any(-2).sum())
        self.excluded_agent_steps += excluded
        self.frozen_team_steps += team_steps
        self.checked_team_steps += batch.numel()
        row = dict(environment_steps=self.experiment.total_frames,
                   excluded_agent_steps=excluded, included_agent_steps=mask.numel() - excluded,
                   frozen_team_steps=team_steps, team_steps=batch.numel(),
                   team_frozen_fraction=team_steps / batch.numel(),
                   excluded_agent_fraction=excluded / mask.numel(),
                   own_observation_matches_executed_mask=True, zero_override_verified=True,
                   requested_actions_and_log_probs_retained=True)
        append_csv(self.experiment.folder_name / "freeze_audit.csv", [row], list(row))
        done = batch["next", "done"].squeeze(-1).bool()
        info = batch["next", "info"]
        for success, failure, timeout in zip(*(info[name].squeeze(-1)[done].tolist()
                                               for name in ("success", "failure", "timeout"))):
            self.recent.append("success" if success else "failure" if failure else "timeout")

    def on_train_end(self, training_td, group):
        for value in training_td.values():
            if isinstance(value, torch.Tensor):
                assert torch.isfinite(value).all(), "Non-finite PPO output"
        super().on_train_end(training_td, group)
        exp = self.experiment
        elapsed = time.monotonic() - self.started
        frames = exp.total_frames
        state = dict(status="training", updated_utc=datetime.now(timezone.utc).isoformat(),
                     run=str(exp.folder_name), total_frames=frames, target_frames=exp.config.max_n_frames,
                     completed_batches=self.totals["completed_batches"],
                     actor_optimizer_steps=self.totals["actor_optimizer_steps"],
                     critic_optimizer_steps=self.totals["critic_optimizer_steps"],
                     elapsed_seconds=elapsed, eta_seconds=elapsed / frames * (exp.config.max_n_frames - frames),
                     recent_episodes=len(self.recent),
                     recent_outcomes={name: self.recent.count(name) for name in ("success", "failure", "timeout")},
                     excluded_agent_steps=self.excluded_agent_steps,
                     frozen_team_fraction=self.frozen_team_steps / self.checked_team_steps)
        write_json(self.progress_path, state)
        if self.totals["completed_batches"] % 25 == 0 or frames == exp.config.max_n_frames:
            print(json.dumps(state), flush=True)

    def on_state_dict(self, state_dict):
        super().on_state_dict(state_dict)
        state_dict["B_freeze_audit"] = dict(excluded_agent_steps=self.excluded_agent_steps,
                                            frozen_team_steps=self.frozen_team_steps,
                                            checked_team_steps=self.checked_team_steps)
        # Preserve the actual Adam state as well as its read-only step-count audit.
        state_dict["B_optimizer_states"] = {
            group: {name: optimizer.state_dict() for name, optimizer in optimizers.items()}
            for group, optimizers in self.experiment.optimizers.items()
        }

