from dataclasses import dataclass
import math


FREEZE_PROBABILITIES = (0.0, 0.01, 0.05, 0.10, 0.20)


@dataclass(frozen=True)
class BalanceConfig:
    """A-D share physics; evaluation replaces only the freeze probability."""

    method: str = "A"
    num_envs: int = 1
    device: str = "cpu"
    seed: int = 0
    freeze_seed: int | None = None
    freeze_duration: int = 5
    evaluation_probability: float | None = None
    n_agents: int = 3
    package_mass: float = 5.0
    max_steps: int = 500
    contact_tolerance: float = 0.01
    support_persistence: int = 3
    fixed_training_probability: float | None = None

    def __post_init__(self):
        if self.method not in ("A", "B", "C", "D"):
            raise ValueError("method must be A, B, C, or D")
        for name in ("num_envs", "freeze_duration", "max_steps", "support_persistence"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if self.n_agents != 3 or self.package_mass != 5.0:
            raise ValueError("Main comparison fixes three agents and mass 5")
        if not math.isfinite(self.contact_tolerance) or self.contact_tolerance < 0:
            raise ValueError("contact_tolerance must be finite and nonnegative")
        if self.evaluation_probability is not None:
            p = self.evaluation_probability
            if not math.isfinite(p) or not 0 <= p <= 1:
                raise ValueError("evaluation_probability must be in [0, 1]")

    @property
    def resolved_freeze_seed(self) -> int:
        return self.seed + 10000 if self.freeze_seed is None else self.freeze_seed

    @property
    def extended(self) -> bool:
        return self.method in ("C", "D")

    @property
    def probabilities(self) -> tuple[float, ...]:
        if self.evaluation_probability is not None:
            return (self.evaluation_probability,)
        if self.fixed_training_probability is not None:
            p = self.fixed_training_probability
            if not math.isfinite(p) or not 0 <= p <= 1:
                raise ValueError('fixed_training_probability must be in [0, 1]')
            return (p,)
        return FREEZE_PROBABILITIES if self.method in ("B", "D") else (0.0,)

    @property
    def actor_dim(self) -> int:
        return 25 if self.extended else 17
