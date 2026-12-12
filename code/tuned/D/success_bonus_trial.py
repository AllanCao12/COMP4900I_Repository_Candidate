"""Opt-in Method D success bonus applied only to collected training rewards."""
import math

import torch

from trial_callbacks import TrialCallback


def add_success_bonus(native, success, failure, timeout, bonus):
    assert math.isfinite(bonus) and bonus > 0
    assert native.shape[-2:] == (3, 1)
    assert success.shape == failure.shape == timeout.shape == native.shape[:-2] + (1,)
    success = success.bool()
    assert not (success & (failure.bool() | timeout.bool())).any()
    return native + success.unsqueeze(-2).to(native.dtype) * bonus


class SuccessBonusTrialCallback(TrialCallback):
    def __init__(self, spec, progress_path, definition, keep_last_gae=False):
        super().__init__(spec, progress_path, definition, keep_last_gae=keep_last_gae)
        self.success_bonus = float(definition["success_bonus"])
        assert math.isfinite(self.success_bonus) and self.success_bonus > 0
        self.bonus_events = 0

    def on_batch_collected(self, batch):
        super().on_batch_collected(batch)
        key = ("next", "agents", "reward")
        info = batch["next", "info"]
        batch.set(key, add_success_bonus(batch[key], info["success"], info["failure"],
                                         info["timeout"], self.success_bonus))
        self.bonus_events += int(info["success"].bool().sum())

    def audit_state(self):
        result = super().audit_state()
        result.update(success_bonus=self.success_bonus, success_bonus_events=self.bonus_events)
        return result

    def on_state_dict(self, state_dict):
        super().on_state_dict(state_dict)
        state_dict["optimization_trial"]["success_bonus_events"] = self.bonus_events


if __name__ == "__main__":
    native = torch.arange(18, dtype=torch.float32).reshape(2, 3, 3, 1)
    original = native.clone()
    success = torch.tensor([[[True], [False], [False]], [[False], [False], [True]]])
    failure = torch.tensor([[[False], [False], [True]], [[False], [False], [False]]])
    timeout = torch.tensor([[[False], [True], [False]], [[True], [False], [False]]])
    modified = add_success_bonus(native, success, failure, timeout, 5.0)
    need = torch.zeros_like(native)
    need[0, 0] = need[1, 2] = 5.0
    torch.testing.assert_close(modified - original, need, rtol=0, atol=0)
    torch.testing.assert_close(native, original, rtol=0, atol=0)
    try:
        add_success_bonus(native, success, success, timeout, 5.0)
    except AssertionError:
        pass
    else:
        raise AssertionError("Accepted conflicting outcomes")
    print("Reward unit test passed: two successes, unchanged failures/timeouts and native tensor.")
