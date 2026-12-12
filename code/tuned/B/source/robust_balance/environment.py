"""VMAS adapter preserving native Balance physics, rewards and overlap checks."""

from dataclasses import dataclass

import torch
from torch import Tensor

from .config import BalanceConfig
from .freeze import FreezeScheduler
from .observations import build_observations
from .behavior import beam_geometry
from .physics_rng import VmasRandomState


@dataclass
class Observation:
    actor: Tensor  # [batch, agents, 17 or 25]
    critic_state: Tensor  # [batch, 48], physical observations only


@dataclass
class Transition:
    observation: Observation
    team_reward: Tensor  # [batch], duplicate shared rewards counted once
    terminated: Tensor
    truncated: Tensor
    success: Tensor
    failure: Tensor
    timeout: Tensor
    actor_loss_mask: Tensor  # [batch, agents, 1], executed step, not next flag
    requested_action: Tensor
    executed_action: Tensor  # normalized controls, before VMAS's 0.7 scaling
    frozen: Tensor

    @property
    def done(self):
        return self.terminated | self.truncated


class RobustBalanceEnv:
    def __init__(self, config: BalanceConfig):
        import vmas

        self.config = config
        self.device = torch.device(config.device)
        if self.device.type == "cuda" and self.device.index is None:
            self.device = torch.device("cuda", torch.cuda.current_device())
        self._physics_rng = VmasRandomState()
        with self._physics_rng.activate():
            self.vmas = vmas.make_env(
                scenario="balance", num_envs=config.num_envs, device=self.device,
                continuous_actions=True, max_steps=config.max_steps,
                seed=config.seed, n_agents=3, package_mass=5,
                random_package_pos_on_line=True, clamp_actions=True,
                terminated_truncated=True,
            )
        self.freeze = FreezeScheduler(
            config.num_envs, 3, config.freeze_duration, config.probabilities,
            config.resolved_freeze_seed, self.device,
        )
        self.steps = torch.zeros(config.num_envs, dtype=torch.long, device=self.device)
        self.frozen_steps = self.steps.clone()
        self.episode_return = torch.zeros(config.num_envs, device=self.device)
        self.needs_reset = torch.ones(config.num_envs, dtype=torch.bool, device=self.device)
        self._native = None
        self.reset(seed=config.seed, freeze_seed=config.resolved_freeze_seed)

    def reset(self, indices=None, *, seed=None, freeze_seed=None) -> Observation:
        rows = list(range(self.config.num_envs)) if indices is None else list(indices)
        if not rows or len(set(rows)) != len(rows):
            raise ValueError("Reset rows must be nonempty and distinct")
        if any(i < 0 or i >= self.config.num_envs for i in rows):
            raise IndexError("Reset environment index out of range")
        # Keep VMAS's shared physical RNG scope private to this instance while
        # using its public reset/seed APIs and the standard initial layouts.
        with self._physics_rng.activate():
            self._reset_physics(rows, indices is None, seed)
        self.freeze.reset(rows, seed=freeze_seed)
        self.steps[rows] = 0
        self.frozen_steps[rows] = 0
        self.episode_return[rows] = 0
        self.needs_reset[rows] = False
        return self.observe()

    def _reset_physics(self, rows, full, seed):
        if full:
            observations = self.vmas.reset(seed=seed)
            self._native = torch.stack(observations, dim=1).clone()
        else:
            if seed is not None:
                self.vmas.seed(seed)
            for index in rows:
                # VMAS reset_at returns this row only; query all native values
                # directly afterward without advancing physics or reward shaping.
                self.vmas.reset_at(index)
            self._native = torch.stack(
                [self.vmas.scenario.observation(a) for a in self.vmas.agents], dim=1
            ).clone()
        if self._native.shape != (self.config.num_envs, 3, 16):
            raise RuntimeError("Unsupported VMAS Balance observation layout; expected 16 scalars")

    def observe(self) -> Observation:
        positions = torch.stack([a.state.pos for a in self.vmas.agents], dim=1)
        velocities = torch.stack([a.state.vel for a in self.vmas.agents], dim=1)
        actor, state = build_observations(
            self._native, self.freeze.flags, positions, velocities, self.config.extended,
        )
        return Observation(actor, state)

    def step(self, requested_action: Tensor) -> Transition:
        if self.needs_reset.any():
            raise RuntimeError("Reset completed rows before stepping the vectorized world")
        if requested_action.device != self.device:
            raise ValueError(f"Actions must be on {self.device}")
        frozen = self.freeze.flags.clone()
        requested = requested_action.detach().clone()
        executed = self.freeze.execute(requested)
        # VMAS scales its input in place. Pass clones to preserve both records.
        with self._physics_rng.activate():
            observations, rewards, _, _, _ = self.vmas.step(
                [executed[:, i].clone() for i in range(3)]
            )
        self._native = torch.stack(observations, dim=1).clone()
        team_reward = rewards[0].clone()
        if not all(torch.allclose(team_reward, r) for r in rewards[1:]):
            raise RuntimeError("Balance reward must be shared")
        self.steps += 1
        self.frozen_steps += frozen.any(dim=-1)
        self.episode_return += team_reward
        scenario = self.vmas.scenario
        world = self.vmas.world
        failure = world.is_overlapping(scenario.line, scenario.floor).bool() | world.is_overlapping(
            scenario.package, scenario.floor
        ).bool()
        at_goal = world.is_overlapping(scenario.package, scenario.package.goal).bool()
        success = at_goal & ~failure
        terminated = failure | success
        timeout = (self.steps >= self.config.max_steps) & ~terminated
        self.needs_reset = terminated | timeout
        self.freeze.advance(~self.needs_reset)
        return Transition(
            self.observe(), team_reward, terminated, timeout, success, failure, timeout,
            (~frozen).to(team_reward.dtype).unsqueeze(-1), requested, executed, frozen,
        )

    @property
    def frozen_fraction(self):
        return self.frozen_steps / self.steps.clamp_min(1)

    def metrics(self, transition=None):
        """Team-level telemetry; separate from all actor and critic inputs."""
        scenario = self.vmas.scenario
        agents = self.vmas.agents
        geometry = beam_geometry(
            torch.stack([a.state.pos for a in agents], 1),
            scenario.line.state.pos, scenario.line.state.rot, scenario.package.state.pos,
            torch.stack([self.vmas.world.get_distance(a, scenario.line) for a in agents], 1),
            self.config.contact_tolerance,
        )
        zero = torch.zeros(self.config.num_envs, 1, device=self.device)
        flags = {key: zero.bool() if transition is None else getattr(transition, key).unsqueeze(-1)
                 for key in ("success", "failure", "timeout")}
        return {
            **geometry, **flags,
            "team_reward": zero if transition is None else transition.team_reward.unsqueeze(-1),
            "team_frozen": zero.bool() if transition is None else transition.frozen.any(-1, keepdim=True),
            "episode_return": self.episode_return.unsqueeze(-1).clone(),
            "episode_steps": self.steps.unsqueeze(-1).float(),
            "frozen_steps": self.frozen_steps.unsqueeze(-1).float(),
            "frozen_fraction": self.frozen_fraction.unsqueeze(-1),
        }

    def render(self, *args, **kwargs):
        caption = kwargs.pop("caption", None)
        with self._physics_rng.activate():
            result = self.vmas.render(*args, **kwargs)
        viewer = getattr(self.vmas, "viewer", None)
        if viewer is not None:
            viewer.window.on_close = self._viewer_closed
            if caption is not None and viewer.window.caption != caption:
                viewer.window.set_caption(caption)
        return result

    @staticmethod
    def _viewer_closed():
        # Closing the animation is a user interrupt, with partial results kept.
        raise KeyboardInterrupt

    def close_viewer(self):
        viewer = getattr(self.vmas, "viewer", None)
        if viewer is not None:
            viewer.close()
            self.vmas.viewer = None
            self.vmas.visible_display = None
            self.vmas.headless = None
            self.vmas.text_lines = None

    def close(self):
        # VMAS versions differ in whether they expose close().
        close = getattr(self.vmas, "close", None)
        if close is not None:
            close()
        else:
            self.close_viewer()
