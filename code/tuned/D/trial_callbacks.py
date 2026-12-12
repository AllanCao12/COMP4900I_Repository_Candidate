"""Apply the declared optimizer schedule and retain the existing B freeze/GAE audit."""
from b_training import BTrainingCallback


def rate_at(definition, frames, budget=4096000):
    if definition["learning_rate_schedule"] == "fixed":
        return .0003
    start = float(definition.get("decay_start_fraction", .4))
    if not 0 <= start < 1:
        raise ValueError("decay_start_fraction must be in [0, 1)")
    progress = max(0., min(1., (frames / budget - start) / (1. - start)))
    return .0003 + (definition["final_lr"] - .0003) * progress


class TrialCallback(BTrainingCallback):
    def __init__(self, spec, progress_path, definition, keep_last_gae=False):
        super().__init__(spec, progress_path, keep_last_gae=keep_last_gae)
        self.definition = dict(definition)

    def apply_rate(self, frames):
        rate = rate_at(self.definition, frames)
        self.spec["learning_rate"] = rate
        self.experiment.config.lr = rate
        for optimizers in self.experiment.optimizers.values():
            for optimizer in optimizers.values():
                for group in optimizer.param_groups:
                    group["lr"] = rate
        return rate

    def on_batch_collected(self, batch):
        self.apply_rate(self.experiment.total_frames)
        super().on_batch_collected(batch)

    def on_state_dict(self, state_dict):
        super().on_state_dict(state_dict)
        state_dict["optimization_trial"] = dict(definition=self.definition,
                                                actual_learning_rate=self.spec["learning_rate"],
                                                target_probability=.05)
