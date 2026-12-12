"""Verify a clean actor-only mask at collection and before every PPO epoch."""

import torch
from benchmarl.experiment.callback import Callback
from epoch_gae import EpochGAEExperiment
from robust_balance.logging import append_csv


MASK = ("next", "agents", "actor_loss_mask")


class ActorMaskCount(Callback):
    def __init__(self, counts, mask_seed, batch_frames, agents):
        super().__init__()
        self.counts = counts
        self.generator = torch.Generator(device="cpu").manual_seed(mask_seed)
        self.batch_frames = batch_frames
        self.agents = agents
        self.batch = 0
        self.total_dropped = 0
        self.epochs_verified = 0
        self.latest_mask = None

    def on_batch_collected(self, batch):
        original = batch.get(MASK)
        assert original.device.type == "cpu" and original.numel() == self.batch_frames * self.agents
        assert torch.all(original == 1), "The clean environment must not override any action"
        assert self.experiment.total_frames == self.batch_frames * (self.batch + 1)
        target = self.counts[self.batch]
        updated = original.contiguous().clone()
        dropped = torch.randperm(updated.numel(), generator=self.generator)[:target]
        updated.view(-1)[dropped] = 0
        actual = updated.numel() - int(updated.sum().item())
        assert actual == target
        batch.set(MASK, updated)
        self.latest_mask = updated.reshape(self.batch_frames, self.agents, 1).clone()
        self.total_dropped += actual
        self.batch += 1
        record = dict(batch_index=self.batch - 1, environment_steps=self.experiment.total_frames,
                      original_B_excluded=target, A_control_excluded=actual,
                      A_control_retained=updated.numel() - actual)
        append_csv(self.experiment.folder_name / "actor_mask_counts.csv", [record], list(record))


class ActorThinningExperiment(EpochGAEExperiment):
    def __init__(self, *args, mask_control, **kwargs):
        self.mask_control = mask_control
        super().__init__(*args, **kwargs)

    def _before_epoch(self, group, state):
        retained = self.replay_buffers[group][:].get(MASK)
        assert torch.equal(retained, self.mask_control.latest_mask), "The same mask must reach each PPO epoch"
        self.mask_control.epochs_verified += 1
        return super()._before_epoch(group, state)
