"""Persistent learning curves, episode outcomes and optimizer diagnostics."""

import csv
from pathlib import Path

import torch
from benchmarl.experiment.callback import Callback


def append_csv(path, records, fieldnames):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        if header:
            writer.writeheader()
        writer.writerows(records)


class TrainingMetricsCallback(Callback):
    def on_batch_collected(self, batch):
        exp = self.experiment
        info = batch["next", "info"]
        done = batch["next", "done"].squeeze(-1).bool()
        count = int(done.sum())
        def completed_mean(key):
            return float(info[key].squeeze(-1)[done].float().mean()) if count else None
        success_mask = info["success"].squeeze(-1).bool() & done
        success_time = (float(info["episode_steps"].squeeze(-1)[success_mask].mean())
                        if success_mask.any() else None)
        record = {
            "iteration": exp.n_iters_performed, "environment_steps": exp.total_frames,
            "completed_episodes": count, "mean_episode_return": completed_mean("episode_return"),
            "success_rate": completed_mean("success"), "failure_rate": completed_mean("failure"),
            "timeout_rate": completed_mean("timeout"),
            "success_completion_steps": success_time,
            "step_frozen_fraction": float(info["team_frozen"].float().mean()),
            "mean_episode_frozen_fraction": completed_mean("frozen_fraction"),
            "mean_abs_beam_tilt": float(info["beam_tilt"].mean()),
            "mean_spacing_imbalance": float(info["spacing_imbalance"].mean()),
        }
        append_csv(exp.folder_name / "learning_curve.csv", [record], list(record))
        rows = []
        for index in done.nonzero(as_tuple=False).tolist():
            idx = tuple(index)
            row = {"iteration": exp.n_iters_performed, "environment_steps": exp.total_frames,
                   "environment_index": index[0], "time_index": index[-1]}
            for key in ("episode_return", "episode_steps", "success", "failure", "timeout",
                        "frozen_steps", "frozen_fraction"):
                row[key] = info[key][idx].item()
            rows.append(row)
        if rows:
            append_csv(exp.folder_name / "training_episodes.csv", rows, list(rows[0]))

    def on_train_end(self, training_td, group):
        records = [{"iteration": self.experiment.n_iters_performed,
                    "environment_steps": self.experiment.total_frames,
                    "group": group, "metric": key, "value": float(value.detach().float().mean())}
                   for key, value in training_td.items() if isinstance(value, torch.Tensor)]
        append_csv(self.experiment.folder_name / "optimization.csv", records,
                   ["iteration", "environment_steps", "group", "metric", "value"])
