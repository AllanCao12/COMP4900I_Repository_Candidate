"""TensorDict interface, with actor sensing and critic state kept separate."""

import torch
from tensordict import TensorDict
from torchrl.data import Binary, Bounded, Composite, Unbounded
from torchrl.envs import EnvBase

from .config import BalanceConfig
from .environment import RobustBalanceEnv


class BalanceTorchRLEnv(EnvBase):
    def __init__(self, config: BalanceConfig):
        super().__init__(device=config.device, batch_size=[config.num_envs])
        self.core = RobustBalanceEnv(config)
        self.group_map = {"agents": ["agent_0", "agent_1", "agent_2"]}
        b, n = config.num_envs, 3
        telemetry = self.core.metrics()
        team_info = Composite({
            key: (Binary(shape=value.shape, dtype=torch.bool, device=self.device)
                  if value.dtype == torch.bool else Unbounded(shape=value.shape, device=self.device))
            for key, value in telemetry.items()
        }, shape=(b,), device=self.device)
        info = Composite(
            frozen=Binary(shape=(b, n, 1), dtype=torch.bool, device=self.device),
            executed_action=Bounded(-1, 1, shape=(b, n, 2), device=self.device),
            shape=(b, n), device=self.device,
        )
        self.observation_spec = Composite(
            agents=Composite(
                observation=Unbounded(shape=(b, n, config.actor_dim), device=self.device),
                actor_loss_mask=Bounded(0, 1, shape=(b, n, 1), device=self.device),
                info=info, shape=(b, n), device=self.device,
            ),
            state=Unbounded(shape=(b, 48), device=self.device),
            info=team_info,
            shape=(b,), device=self.device,
        )
        self.action_spec = Composite(
            agents=Composite(
                action=Bounded(-1, 1, shape=(b, n, 2), device=self.device),
                shape=(b, n), device=self.device,
            ), shape=(b,), device=self.device,
        )
        self.reward_spec = Composite(
            agents=Composite(
                reward=Unbounded(shape=(b, n, 1), device=self.device),
                shape=(b, n), device=self.device,
            ), shape=(b,), device=self.device,
        )
        self.done_spec = Composite({
            key: Binary(shape=(b, 1), dtype=torch.bool, device=self.device)
            for key in ("done", "terminated", "truncated")
        }, shape=(b,), device=self.device)

    def _pack(self, observation, *, transition=None):
        b, n = self.core.config.num_envs, 3
        if transition is None:
            mask = torch.ones(b, n, 1, device=self.device)
            frozen = torch.zeros(b, n, 1, dtype=torch.bool, device=self.device)
            executed = torch.zeros(b, n, 2, device=self.device)
        else:
            mask = transition.actor_loss_mask
            frozen = transition.frozen.unsqueeze(-1)
            executed = transition.executed_action
        output = TensorDict({
            "agents": TensorDict({
                "observation": observation.actor,
                "actor_loss_mask": mask,
                "info": TensorDict({
                    "frozen": frozen,
                    "executed_action": executed,
                }, batch_size=[b, n]),
            }, batch_size=[b, n]),
            "state": observation.critic_state,
            "info": TensorDict(self.core.metrics(transition), batch_size=[b]),
        }, batch_size=[b], device=self.device)
        if transition is not None:
            output["agents", "reward"] = transition.team_reward[:, None, None].expand(b, n, 1)
            output["done"] = transition.done.unsqueeze(-1)
            output["terminated"] = transition.terminated.unsqueeze(-1)
            output["truncated"] = transition.truncated.unsqueeze(-1)
        return output

    def _reset(self, tensordict=None, **kwargs):
        if tensordict is None or tensordict.get("_reset", None) is None:
            obs = self.core.reset()
        else:
            mask = tensordict["_reset"].reshape(self.core.config.num_envs, -1).any(-1)
            rows = mask.nonzero(as_tuple=False).flatten().tolist()
            obs = self.core.reset(rows) if rows else self.core.observe()
        return self._pack(obs)

    def _step(self, tensordict):
        transition = self.core.step(tensordict["agents", "action"])
        return self._pack(transition.observation, transition=transition)

    def _set_seed(self, seed):
        if seed is not None:
            # Physical layouts and actuator interruptions have distinct seed
            # controls. Collector seeding must honor the configured freeze RNG.
            freeze_seed = self.core.config.freeze_seed
            self.core.reset(seed=seed, freeze_seed=seed + 10000 if freeze_seed is None else freeze_seed)

    def render(self, *args, **kwargs):
        return self.core.render(*args, **kwargs)

    def close(self, *, raise_if_closed=True):
        self.core.close()
        return super().close(raise_if_closed=raise_if_closed)
