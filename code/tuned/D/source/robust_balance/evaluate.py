"""Evaluate saved actors at fixed p, with matched seeds and no learning."""

import argparse
from collections import defaultdict
from dataclasses import asdict, replace
import json
from math import isfinite
from pathlib import Path
import pickle
from statistics import mean, stdev
from time import perf_counter, sleep

import torch
from tensordict.nn.distributions import NormalParamExtractor
from torchrl.modules import TanhNormal

from .behavior import RecoveryTracker, RecoveryEvent
from .config import BalanceConfig, FREEZE_PROBABILITIES
from .environment import RobustBalanceEnv
from .freeze import FREEZE_RNG_SCHEME
from .logging import append_csv
from .models import ActorBackbone


class SavedActor(torch.nn.Module):
    """Same backbone, scale extractor and TanhNormal rule as training."""

    def __init__(self, backbone, scale_mapping):
        super().__init__()
        self.backbone = backbone
        self.extractor = NormalParamExtractor(scale_mapping=scale_mapping)

    def forward(self, observation):
        loc, scale = self.extractor(self.backbone(observation))
        return TanhNormal(loc, scale, low=-1, high=1).deterministic_sample


def load_saved_actor(checkpoint, device="cpu"):
    """Load the local BenchMARL checkpoint without starting a trainer/collector.

    config.pkl is BenchMARL's pickle format; use checkpoints from this project.
    Callbacks, replay buffers and optimizers are never restored or executed.
    """
    checkpoint = Path(checkpoint).resolve()
    with (checkpoint.parent.parent / "config.pkl").open("rb") as stream:
        task, task_config, algorithm, model, seed, settings, critic = [pickle.load(stream) for _ in range(7)]
    config = BalanceConfig(**task_config)
    if model.associated_class().__name__ != "AnonymousActorModel" or not algorithm.use_tanh_normal:
        raise ValueError("Checkpoint must use this project's anonymous actor and TanhNormal")
    saved = torch.load(checkpoint, map_location=device, weights_only=False)
    backbone = ActorBackbone(config.extended, model.hidden_dim, model.embedding_dim).to(device)
    parameters = {
        key.split(".backbone.", 1)[1]: value
        for key, value in saved["loss_agents"].items()
        if key.startswith("actor_network_params.") and ".backbone." in key
    }
    backbone.load_state_dict(parameters, strict=True)
    policy = SavedActor(backbone, algorithm.scale_mapping).to(device).eval()
    policy.requires_grad_(False)
    signature = {
        "frames": saved["state"]["total_frames"], "algorithm": asdict(algorithm),
        "critic": repr(critic),
        "training_settings": {key: getattr(settings, key) for key in (
            "gamma", "lr", "adam_eps", "adam_extra_kwargs", "clip_grad_norm", "clip_grad_val",
            "on_policy_collected_frames_per_batch", "on_policy_n_envs_per_worker",
            "on_policy_n_minibatch_iters", "on_policy_minibatch_size")},
        "freeze_duration": config.freeze_duration, "package_mass": config.package_mass,
        "n_agents": config.n_agents, "max_steps": config.max_steps,
        "contact_tolerance": config.contact_tolerance, "support_persistence": config.support_persistence,
        "actor_common": {"hidden_dim": model.hidden_dim, "embedding_dim": model.embedding_dim},
    }
    return policy, config, {"checkpoint": str(checkpoint), "training_seed": seed,
                            "method": config.method, "policy_type": "trained",
                            "training_signature": signature}


def untrained_reference(policy, config, metadata, device="cpu"):
    """Reproducible fresh weights with the trained policy's actor architecture.

    This is an untrained reference, not a reconstruction of the exact pre-update
    weights. A private CPU RNG context leaves other policies' randomness intact.
    """
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(metadata["training_seed"])
        backbone = ActorBackbone(
            extended=config.extended,
            hidden_dim=policy.backbone.head[0].out_features,
            embedding_dim=policy.backbone.encoder.embedding_dim if config.extended else 16,
        )
    reference = SavedActor(backbone, metadata["training_signature"]["algorithm"]["scale_mapping"])
    reference = reference.to(device).eval().requires_grad_(False)
    reference_metadata = {
        **metadata, "checkpoint": None, "method": f"{config.method}_untrained",
        "policy_type": "untrained", "initialization_seed": metadata["training_seed"],
        "training_signature": {**metadata["training_signature"], "frames": 0},
    }
    return reference, config, reference_metadata


def _average(values):
    values = [float(v) for v in values if v is not None]
    return mean(values) if values else None


def summarize(episodes, recovery_events):
    by_run = defaultdict(list)
    for row in episodes:
        by_run[(row["method"], row["training_seed"], row["probability"])].append(row)
    run_rows = []
    metrics = ("mean_return", "success_rate", "failure_rate", "timeout_rate",
               "mean_frozen_fraction", "weighted_frozen_fraction", "completion_steps",
               "mean_abs_beam_tilt", "mean_spacing_imbalance", "mean_support_package_offset",
               "mean_recovery_steps")
    for (method, seed, probability), rows in sorted(by_run.items()):
        events = [event for event in recovery_events if
                  (event["method"], event["training_seed"], event["probability"]) == (method, seed, probability)]
        row = {
            "method": method, "training_seed": seed, "probability": probability, "episodes": len(rows),
            "mean_return": mean(r["team_return"] for r in rows),
            "success_rate": mean(r["outcome"] == "success" for r in rows),
            "failure_rate": mean(r["outcome"] == "failure" for r in rows),
            "timeout_rate": mean(r["outcome"] == "timeout" for r in rows),
            "mean_frozen_fraction": mean(r["frozen_fraction"] for r in rows),
            "weighted_frozen_fraction": sum(r["frozen_steps"] for r in rows) / sum(r["steps"] for r in rows),
            "completion_steps": _average(r["steps"] for r in rows if r["outcome"] == "success"),
            "mean_abs_beam_tilt": _average(r["mean_abs_beam_tilt"] for r in rows),
            "mean_spacing_imbalance": _average(r["mean_spacing_imbalance"] for r in rows),
            "mean_support_package_offset": _average(r["mean_support_package_offset"] for r in rows),
            "mean_recovery_steps": _average(e["recovery_steps"] for e in events if e["status"] == "recovered"),
            "recovery_events": len(events),
        }
        for status in ("recovered", "new_freeze", "failure", "episode_end"):
            row[f"recovery_{status}"] = sum(event["status"] == status for event in events)
        run_rows.append(row)
    by_method = defaultdict(list)
    for row in run_rows:
        by_method[(row["method"], row["probability"])].append(row)
    seed_rows = []
    for (method, probability), rows in sorted(by_method.items()):
        result = {"method": method, "probability": probability, "training_seeds": len(rows)}
        for metric in metrics:
            values = [r[metric] for r in rows if r[metric] is not None]
            result[f"{metric}_mean"] = mean(values) if values else None
            result[f"{metric}_std"] = stdev(values) if len(values) > 1 else None
            result[f"{metric}_seeds"] = len(values)
        seed_rows.append(result)
    return run_rows, seed_rows


def evaluate_checkpoints(checkpoints, output_dir, *, episodes=100, probabilities=FREEZE_PROBABILITIES,
                         split="test", episode_seed=0, freeze_seed=0, device="cpu",
                         freeze_duration=None, save_trajectories=False, render_first=False,
                         include_untrained=False, progress=False, render_all=False, render_fps=None):
    if split not in ("pilot", "validation", "test"):
        raise ValueError("split must be pilot, validation, or test")
    if not 1 <= episodes <= 100000 or not 0 <= episode_seed < 100000 or not 0 <= freeze_seed < 100000:
        raise ValueError("Episode count must be 1..100000 and seed offsets 0..99999")
    probabilities = tuple(probabilities)
    if not probabilities or len(set(probabilities)) != len(probabilities):
        raise ValueError("Supply distinct fixed probabilities")
    if not checkpoints:
        raise ValueError("At least one checkpoint is required")
    if render_first and render_all:
        raise ValueError("Choose either render_first or render_all")
    if render_fps is not None and (not isfinite(render_fps) or not 1 <= render_fps <= 240):
        raise ValueError("Render FPS must be finite and between 1 and 240")
    if progress:
        print(f"Loading {len(checkpoints)} checkpoint(s) on {device}...", flush=True)
    loaded = [load_saved_actor(path, device) for path in checkpoints]
    identifiers = [(metadata["method"], metadata["training_seed"]) for _, _, metadata in loaded]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Multiple checkpoints from the same method and training seed are not independent runs")
    signature = loaded[0][2]["training_signature"]
    if any(meta["training_signature"] != signature for _, _, meta in loaded[1:]):
        raise ValueError("Main comparisons require matched training budgets, physics and PPO settings")
    if include_untrained:
        loaded += [untrained_reference(policy, config, metadata, device)
                   for policy, config, metadata in loaded]
    for _, config, _ in loaded:
        for probability in probabilities:
            replace(config, evaluation_probability=probability,
                    freeze_duration=config.freeze_duration if freeze_duration is None else freeze_duration)
    output = Path(output_dir).resolve() / split
    output.mkdir(parents=True, exist_ok=True)
    if (output / "manifest.json").exists():
        raise FileExistsError("Evaluation output already exists; use a new directory to keep datasets separate")
    base = {"pilot": 1000000, "validation": 2000000, "test": 3000000}[split]
    seeds = [{"episode_seed": base + episode_seed + i, "freeze_seed": base + 500000 + freeze_seed + i}
             for i in range(episodes)]
    manifest = {"status": "running", "split": split, "episodes_per_condition": episodes,
                "evaluation_freeze_rng_scheme": FREEZE_RNG_SCHEME,
                "probabilities": probabilities, "seeds": seeds,
                "policies": [metadata for _, _, metadata in loaded],
                "render_first": render_first, "render_all": render_all, "render_fps": render_fps,
                "deterministic_action": "TanhNormal.deterministic_sample", "learning": False,
                "freeze_duration_override": freeze_duration,
                "recovery_definition": "consecutive geometric supporting contacts after control resumes",
                "support_settings": [{"method": meta["method"], "contact_tolerance": cfg.contact_tolerance,
                                      "support_persistence": cfg.support_persistence} for _, cfg, meta in loaded]}
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    append_csv(output / "recoveries.csv", [],
               ["method", "training_seed", "probability", "episode", "episode_seed", "freeze_seed",
                *asdict(RecoveryEvent(agent=0, start_step=0))])
    episode_rows, recovery_rows = [], []
    total_episodes = len(loaded) * len(probabilities) * episodes
    outcome_counts = defaultdict(int)
    started = perf_counter()
    try:
        for policy, training_config, metadata in loaded:
            for probability in probabilities:
                config = replace(training_config, num_envs=1, device=device, evaluation_probability=probability,
                                 freeze_duration=training_config.freeze_duration if freeze_duration is None else freeze_duration)
                if progress:
                    print(f"Evaluating {metadata['method']} training_seed={metadata['training_seed']} "
                          f"p={probability:g}: {episodes} episodes, limit={config.max_steps} steps", flush=True)
                env = RobustBalanceEnv(config)
                try:
                    for index, seed_pair in enumerate(seeds):
                        observation = env.reset(seed=seed_pair["episode_seed"], freeze_seed=seed_pair["freeze_seed"])
                        show_episode = render_all or (render_first and index == 0)
                        tracker = RecoveryTracker(config.support_persistence)
                        tilt_values, spacing_values, support_offsets, trajectory = [], [], [], []
                        common = {"method": metadata["method"], "training_seed": metadata["training_seed"],
                                  "probability": probability, "episode": index, **seed_pair}
                        for step in range(1, config.max_steps + 1):
                            frame_started = perf_counter() if show_episode else None
                            flags = env.freeze.flags[0]
                            remaining = int(env.freeze.remaining.item())
                            agent = int(env.freeze.selected.item()) if flags.any() else None
                            new_agent = agent if remaining == config.freeze_duration else None
                            with torch.inference_mode():
                                requested = policy(observation.actor)
                            transition = env.step(requested)
                            info = env.metrics(transition)
                            outcome = None
                            if transition.done.item():
                                outcome = "failure" if transition.failure.item() else (
                                    "success" if transition.success.item() else "timeout")
                            tracker.update(step=step, new_agent=new_agent, frozen_agent=agent, remaining=remaining,
                                           supporting=info["supporting"][0].tolist(), outcome=outcome)
                            tilt_values.append(info["beam_tilt"].item())
                            spacing_values.append(info["spacing_imbalance"].item())
                            if info["support_count"].item() > 0:
                                support_offsets.append(info["support_package_offset"].item())
                            if save_trajectories:
                                row = {**common, "step": step, "beam_tilt": tilt_values[-1],
                                       "spacing_imbalance": spacing_values[-1],
                                       "package_projection": info["package_projection"].item(),
                                       "support_count": info["support_count"].item(),
                                       "support_package_offset": info["support_package_offset"].item() if support_offsets and info["support_count"].item() else None,
                                       "frozen_agent": agent}
                                for i in range(3):
                                    row[f"agent_projection_{i}"] = info["agent_projection"][0, i].item()
                                    row[f"supporting_{i}"] = info["supporting"][0, i].item()
                                trajectory.append(row)
                            if show_episode:
                                env.render(mode="human", caption=(
                                    f"Method {metadata['method']} | Episode {index + 1}/{episodes} | "
                                    f"seed {seed_pair['episode_seed']}"))
                                if render_fps is not None:
                                    delay = 1 / render_fps - (perf_counter() - frame_started)
                                    if delay > 0:
                                        sleep(delay)
                            if outcome is not None:
                                row = {**common, "outcome": outcome, "steps": int(env.steps.item()),
                                       "team_return": float(env.episode_return.item()),
                                       "frozen_steps": int(env.frozen_steps.item()),
                                       "frozen_fraction": float(env.frozen_fraction.item()),
                                       "mean_abs_beam_tilt": mean(tilt_values),
                                       "mean_spacing_imbalance": mean(spacing_values),
                                       "mean_support_package_offset": _average(support_offsets)}
                                episode_rows.append(row)
                                append_csv(output / "episodes.csv", [row], list(row))
                                events = [{**common, **event} for event in tracker.records()]
                                recovery_rows.extend(events)
                                if events:
                                    append_csv(output / "recoveries.csv", events, list(events[0]))
                                if trajectory:
                                    append_csv(output / "trajectories.csv", trajectory, list(trajectory[0]))
                                if progress:
                                    outcome_counts[outcome] += 1
                                    completed = len(episode_rows)
                                    elapsed = perf_counter() - started
                                    eta = elapsed / completed * (total_episodes - completed)
                                    print(f"[{completed}/{total_episodes}] {metadata['method']} "
                                          f"p={probability:g} episode_seed={seed_pair['episode_seed']} "
                                          f"{outcome} steps={row['steps']} | "
                                          f"success={outcome_counts['success']} "
                                          f"failure={outcome_counts['failure']} "
                                          f"timeout={outcome_counts['timeout']} | "
                                          f"elapsed={elapsed:.1f}s ETA={eta:.1f}s", flush=True)
                                if render_first and index == 0:
                                    env.close_viewer()
                                break
                            observation = transition.observation
                finally:
                    env.close()
        run_rows, seed_rows = summarize(episode_rows, recovery_rows)
        if progress:
            print("All episodes evaluated; saving summaries and plots...", flush=True)
        append_csv(output / "per_run_summary.csv", run_rows, list(run_rows[0]))
        append_csv(output / "across_seed_summary.csv", seed_rows, list(seed_rows[0]))
        from .plot import plot_summaries
        plot_summaries(seed_rows, output)
        manifest["status"] = "complete"
        manifest["completed_episodes"] = len(episode_rows)
    except KeyboardInterrupt:
        manifest["status"] = "interrupted"
        manifest["completed_episodes"] = len(episode_rows)
        if progress:
            print(f"Evaluation interrupted after {len(episode_rows)}/{total_episodes} episodes.", flush=True)
        raise
    except Exception as error:
        manifest["status"] = "failed"
        manifest["completed_episodes"] = len(episode_rows)
        manifest["error"] = str(error)
        raise
    finally:
        manifest_path.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {"output_dir": str(output), "episodes": episode_rows, "recoveries": recovery_rows,
            "per_run_summary": run_rows, "across_seed_summary": seed_rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoints", nargs="+", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--probabilities", nargs="+", type=float, default=FREEZE_PROBABILITIES)
    parser.add_argument("--split", choices=["pilot", "validation", "test"], default="test")
    parser.add_argument("--episode-seed", type=int, default=0)
    parser.add_argument("--freeze-seed", type=int, default=0)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--freeze-duration", type=int)
    parser.add_argument("--save-trajectories", action="store_true")
    rendering = parser.add_mutually_exclusive_group()
    rendering.add_argument("--render-first", action="store_true")
    rendering.add_argument("--render-all", action="store_true")
    parser.add_argument("--render-fps", type=float,
                        help="Limit animation to 1..240 frames per second; physics steps are unchanged")
    parser.add_argument("--progress", action="store_true",
                        help="Print each completed episode, outcome counts, elapsed time and estimated time remaining")
    parser.add_argument("--include-untrained", action="store_true",
                        help="Evaluate fresh actors with matched architecture and episode/freeze seeds")
    args = parser.parse_args()
    result = evaluate_checkpoints(**vars(args))
    print(json.dumps({"output_dir": result["output_dir"], "completed_episodes": len(result["episodes"])}), flush=True)


if __name__ == "__main__":
    main()
