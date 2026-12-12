"""Short untrained rollout for checking installation and component wiring."""

import argparse
import json

import torch

from .config import BalanceConfig
from .environment import RobustBalanceEnv
from .models import ActorBackbone


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=list("ABCD"), default="D")
    parser.add_argument("--probability", type=float, default=0.2)
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")
    torch.manual_seed(args.seed)
    config = BalanceConfig(method=args.method, evaluation_probability=args.probability,
                           seed=args.seed, freeze_seed=args.seed + 10000)
    env = RobustBalanceEnv(config)
    actor = ActorBackbone(extended=config.extended).eval()
    episodes = []
    for _ in range(args.steps):
        observation = env.observe()
        with torch.no_grad():
            # A deterministic untrained control for installation checks only.
            requested = actor(observation.actor)[..., :2].tanh()
        result = env.step(requested)
        if result.done.item():
            outcome = "success" if result.success.item() else (
                "failure" if result.failure.item() else "timeout")
            episodes.append({"outcome": outcome, "steps": int(env.steps.item()),
                             "team_return": float(env.episode_return.item()),
                             "frozen_fraction": float(env.frozen_fraction.item())})
            env.reset()
    print(json.dumps({"check": "untrained component smoke test", "method": args.method,
                      "actor_dim": config.actor_dim, "critic_dim": 48,
                      "completed_episodes": episodes}, indent=2))
    env.close()


if __name__ == "__main__":
    main()
