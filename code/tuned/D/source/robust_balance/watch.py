"""Watch the saved A81 actor for a chosen number of evaluation episodes."""

import argparse
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
import secrets

from .evaluate import evaluate_checkpoints


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episodes", nargs="?", type=int, default=1,
                        help="Total episodes to run, including animated episodes (default: 1)")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--first-only", action="store_true",
                       help="Animate the first episode, then run the remaining episodes without a window")
    modes.add_argument("--headless", action="store_true",
                       help="Run all episodes without animation")
    parser.add_argument("--seed", type=int,
                        help="First scene seed, 2000000..2099999; omitted: choose a random start")
    parser.add_argument("--fps", type=float, default=30,
                        help="Animation frame limit, 1..240 (default: 30)")
    parser.add_argument("--checkpoint", type=Path, required=True, help=argparse.SUPPRESS)
    parser.add_argument("--output-root", type=Path, required=True, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 1 <= args.episodes <= 100000:
        parser.error("episodes must be between 1 and 100000")
    if not isfinite(args.fps) or not 1 <= args.fps <= 240:
        parser.error("fps must be finite and between 1 and 240")
    if not args.checkpoint.is_file():
        parser.error(f"checkpoint does not exist: {args.checkpoint}")
    base = 2000000
    if args.seed is None:
        first_seed = base + secrets.randbelow(100000 - args.episodes + 1)
        seed_kind = "random start"
    else:
        first_seed, seed_kind = args.seed, "fixed start"
        if not base <= first_seed <= base + 100000 - args.episodes:
            parser.error("seed and episode count must keep every scene seed within 2000000..2099999")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output = args.output_root.resolve() / f"watch_{stamp}_{secrets.token_hex(3)}"
    mode = "headless" if args.headless else "animate first episode" if args.first_only else "animate every episode"
    print(f"A81 checkpoint: {args.checkpoint.resolve()}", flush=True)
    print(f"Episodes: {args.episodes}; mode: {mode}; CPU; freeze probability: 0", flush=True)
    print(f"Scene seeds: {first_seed}..{first_seed + args.episodes - 1} ({seed_kind})", flush=True)
    print(f"Output: {output}", flush=True)
    result = evaluate_checkpoints(
        [args.checkpoint], output, episodes=args.episodes, probabilities=(0.0,),
        split="validation", episode_seed=first_seed - base, freeze_seed=first_seed - base,
        device="cpu", render_first=args.first_only,
        render_all=not args.first_only and not args.headless,
        render_fps=None if args.headless else args.fps, progress=True,
    )
    row = result["per_run_summary"][0]
    print(f"Finished: {row['episodes']} episodes; "
          f"success={round(row['success_rate'] * row['episodes'])} "
          f"failure={round(row['failure_rate'] * row['episodes'])} "
          f"timeout={round(row['timeout_rate'] * row['episodes'])}; "
          f"success_rate={row['success_rate']:.1%}", flush=True)
    print(f"Results: {Path(result['output_dir']) / 'per_run_summary.csv'}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        raise SystemExit(130)
