"""Run the BenchMARL adapter with an explicitly supplied pilot/training budget."""

import argparse

from .config import BalanceConfig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=list("ABCD"), required=True)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--num-envs", type=int, default=16)
    parser.add_argument("--batch-frames", type=int, default=1024)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--freeze-duration", type=int, default=5)
    parser.add_argument("--max-steps", type=int, default=BalanceConfig().max_steps)
    parser.add_argument("--save-folder", default="runs")
    args = parser.parse_args()
    if args.frames < 1 or args.num_envs < 1 or args.batch_frames < 1 or args.max_steps < 1:
        parser.error("frame counts, environment count and episode horizon must be positive")
    if args.batch_frames % args.num_envs or args.frames % args.batch_frames:
        parser.error("batch frames must divide total frames and be divisible by num-envs")
    from benchmarl.experiment import ExperimentConfig
    from .benchmarl_adapter import make_experiment

    settings = ExperimentConfig.get_from_yaml()
    settings.sampling_device = settings.train_device = settings.buffer_device = args.device
    settings.max_n_frames = args.frames
    settings.max_n_iters = None
    settings.on_policy_n_envs_per_worker = args.num_envs
    settings.on_policy_collected_frames_per_batch = args.batch_frames
    settings.on_policy_minibatch_size = min(256, args.batch_frames)
    settings.loggers = ["csv"]
    settings.create_json = False  # Standalone evaluation owns its JSON outputs.
    settings.render = False
    settings.save_folder = args.save_folder
    settings.checkpoint_at_end = True
    config = BalanceConfig(method=args.method, device=args.device, seed=args.seed,
                           freeze_seed=args.seed + 10000, num_envs=args.num_envs,
                           freeze_duration=args.freeze_duration, max_steps=args.max_steps)
    make_experiment(config, settings).run()


if __name__ == "__main__":
    main()
