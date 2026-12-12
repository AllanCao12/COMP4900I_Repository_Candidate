"""BenchMARL extension points: task specs, shared actor, and masked PPO loss.

The learning algorithm, bounded TanhNormal, GAE, and centralized value network
remain BenchMARL/TorchRL implementations. No replacement PPO trainer is used.
"""

from dataclasses import dataclass, asdict, replace
from pathlib import Path

import torch
from torchrl.data import Composite
from torchrl.objectives import ClipPPOLoss, ValueEstimators
from benchmarl.algorithms import Mappo, MappoConfig
from benchmarl.environments.vmas.common import VmasClass
from benchmarl.models.common import Model, ModelConfig

from .config import BalanceConfig
from .masking import masked_mean, normalize_actor_advantage
from .models import ActorBackbone
from .torchrl_env import BalanceTorchRLEnv


class RobustBalanceTask(VmasClass):
    def __init__(self, config: BalanceConfig):
        super().__init__(name="balance", config=asdict(config))

    def get_env_fun(self, num_envs, continuous_actions, seed, device):
        if not continuous_actions:
            raise ValueError("This project uses continuous actions only")
        config = BalanceConfig(**self.config)
        config = replace(config, num_envs=num_envs, device=str(device),
                         seed=config.seed if seed is None else seed)
        return lambda: BalanceTorchRLEnv(config)

    def supports_discrete_actions(self):
        return False

    def observation_spec(self, env):
        # Select explicitly: neither `state` nor diagnostic info enters an actor.
        spec = env.full_observation_spec_unbatched
        return Composite(agents=Composite(
            observation=spec["agents", "observation"].clone(), shape=(3,),
        ))

    def state_spec(self, env):
        return Composite(state=env.full_observation_spec_unbatched["state"].clone())

    def info_spec(self, env):
        spec = env.full_observation_spec_unbatched
        return Composite(info=spec["info"].clone(),
                         agents=Composite(info=spec["agents", "info"].clone(), shape=(3,)))


class AnonymousActorModel(Model):
    def __init__(self, hidden_dim=64, embedding_dim=16, **kwargs):
        super().__init__(**kwargs)
        if self.centralised or not self.share_params or not self.input_has_agent_dim:
            raise ValueError("Actor must be decentralized and parameter-shared")
        width = self.input_leaf_spec.shape[-1]
        if width not in (17, 25):
            raise ValueError("Actor width must be 17 for A/B or 25 for C/D")
        self.backbone = ActorBackbone(
            extended=width == 25, hidden_dim=hidden_dim,
            embedding_dim=embedding_dim, output_dim=self.output_leaf_spec.shape[-1],
        ).to(self.device)

    def _forward(self, tensordict):
        tensordict[self.out_key] = self.backbone(tensordict[self.in_key])
        return tensordict


@dataclass
class AnonymousActorConfig(ModelConfig):
    hidden_dim: int = 64
    embedding_dim: int = 16

    @staticmethod
    def associated_class():
        return AnonymousActorModel


class MaskedClipPPOLoss(ClipPPOLoss):
    """Retain every critic term; reduce actor and entropy over executed samples.

    The mask lives in NEXT agent metadata, describing the action just executed.
    It stays outside `info`, which BenchMARL drops before optimization. Explicit
    task observation/state specs keep this training metadata out of both networks.
    Next observation's own freeze flag describes the NEXT action and is not used.
    Default advantage normalization is disabled, matching BenchMARL; optional
    normalization uses only included actor samples without modifying GAE targets.
    """

    actor_network: torch.nn.Module
    critic_network: torch.nn.Module
    actor_network_params: object
    critic_network_params: object
    target_actor_network_params: object
    target_critic_network_params: object

    def __init__(self, *args, normalize_actor_advantages=False, group="agents", **kwargs):
        kwargs["reduction"] = "none"
        kwargs["normalize_advantage"] = False
        super().__init__(*args, **kwargs)
        self.normalize_actor_advantages = normalize_actor_advantages
        self.executed_mask_key = ("next", group, "actor_loss_mask")

    def forward(self, tensordict):
        mask = tensordict.get(self.executed_mask_key)
        if mask is None:
            raise KeyError("Executed freeze mask is required; refusing unmasked actor training")
        if self.normalize_actor_advantages:
            tensordict = tensordict.clone(False)
            advantage_key = self.tensor_keys.advantage
            advantage = tensordict.get(advantage_key)
            if advantage is None:
                raise ValueError("Compute GAE over the full trajectory before actor normalization")
            tensordict[advantage_key] = normalize_actor_advantage(advantage, mask)
        losses = super().forward(tensordict)
        for key in list(losses.keys()):
            if key.startswith("loss_"):
                value = losses.get(key)
                actor_mask = mask.squeeze(-1) if value.ndim == mask.ndim - 1 else mask
                losses[key] = masked_mean(value, actor_mask) if key in (
                    "loss_objective", "loss_entropy",
                ) else value.mean()
        return losses


class MaskedMappo(Mappo):
    def _get_loss(self, group, policy_for_loss, continuous):
        if self.state_spec is None or self.state_spec["state"].shape[-1] != 48:
            raise ValueError("MAPPO critic requires the separate 48-value physical state")
        if not self.share_param_critic or not self.use_tanh_normal:
            raise ValueError("Use one shared critic and bounded TanhNormal actions")
        loss = MaskedClipPPOLoss(
            actor=policy_for_loss, critic=self.get_critic(group),
            clip_epsilon=self.clip_epsilon, entropy_coeff=self.entropy_coef,
            critic_coeff=self.critic_coef, loss_critic_type=self.loss_critic_type,
            group=group,
        )
        loss.set_keys(
            reward=(group, "reward"), action=(group, "action"),
            done=(group, "done"), terminated=(group, "terminated"),
            advantage=(group, "advantage"), value_target=(group, "value_target"),
            value=(group, "state_value"), sample_log_prob=(group, "log_prob"),
        )
        loss.make_value_estimator(ValueEstimators.GAE,
                                 gamma=self.experiment_config.gamma, lmbda=self.lmbda)
        return loss, False


@dataclass
class MaskedMappoConfig(MappoConfig):
    @staticmethod
    def associated_class():
        return MaskedMappo


def make_experiment(config: BalanceConfig, experiment_config):
    """Caller fixes the SAME pilot-selected training budget across A-D."""
    from benchmarl.experiment import Experiment
    from benchmarl.models import MlpConfig
    from .logging import TrainingMetricsCallback

    if config.evaluation_probability is not None:
        raise ValueError("Use a training config for make_experiment")
    batch_frames = experiment_config.on_policy_collected_frames_per_batch
    num_envs = experiment_config.on_policy_n_envs_per_worker
    for name, count in (("batch frames", batch_frames), ("environment count", num_envs)):
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            raise ValueError(f"{name} must be a positive integer")
    if batch_frames % num_envs:
        raise ValueError("Batch frames must be divisible by the environment count")
    for name in ("max_n_frames", "max_n_iters"):
        count = getattr(experiment_config, name)
        if count is not None and (not isinstance(count, int) or isinstance(count, bool) or count < 1):
            raise ValueError(f"Training budget {name} must be a positive integer")
    if experiment_config.max_n_frames is None and experiment_config.max_n_iters is None:
        raise ValueError("A training frame or iteration budget is required")
    if experiment_config.get_max_n_frames(True) % batch_frames:
        raise ValueError("Training frame budget must be divisible by batch frames; rounding up is forbidden")
    algorithm = MaskedMappoConfig(**asdict(MappoConfig.get_from_yaml()))
    algorithm.share_param_critic = True
    algorithm.use_tanh_normal = True
    experiment_config.share_policy_params = True
    experiment_config.prefer_continuous_actions = True
    experiment_config.collect_with_grad = False
    # Built-in evaluation would inherit training's per-episode p mixture.
    # Final evaluation must explicitly select each fixed p and matched seeds.
    experiment_config.evaluation = False
    if experiment_config.save_folder is not None:
        Path(experiment_config.save_folder).mkdir(parents=True, exist_ok=True)
    critic = MlpConfig(num_cells=[64, 64], layer_class=torch.nn.Linear,
                       activation_class=torch.nn.Tanh)
    return Experiment(
        task=RobustBalanceTask(config), algorithm_config=algorithm,
        model_config=AnonymousActorConfig(), critic_model_config=critic,
        seed=config.seed, config=experiment_config, callbacks=[TrainingMetricsCallback()],
    )
