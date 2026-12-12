"""Exogenous, per-environment action overrides with independent RNG streams."""

import hashlib

import torch
from torch import Tensor


FREEZE_RNG_SCHEME = "sha256-run-row-domain-v1"


def _stream_seed(seed, row, domain):
    """Stable separate seeds for a run, vectorized row and randomness domain.

    Adding the row to a run seed reuses almost every stream in adjacent runs.
    Python's hash is process-randomized, so use a versioned stable digest.
    """
    payload = f"{FREEZE_RNG_SCHEME}:{seed}:{row}:{domain}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


class FreezeScheduler:
    """`remaining` includes the action for the currently published observation.

    Reset prepares step zero. `advance` consumes one step and prepares the next.
    Reading flags never samples randomness. Resetting one row never changes any
    other row's freeze or probability RNG. CPU generators also support CUDA worlds.
    """

    def __init__(self, num_envs, n_agents, duration, probabilities, seed, device):
        if num_envs < 1 or n_agents < 2 or not isinstance(duration, int) or duration < 1:
            raise ValueError("Invalid freeze dimensions or duration")
        if not probabilities or any(not 0 <= p <= 1 for p in probabilities):
            raise ValueError("Probabilities must be a nonempty sequence in [0, 1]")
        self.num_envs = num_envs
        self.n_agents = n_agents
        self.duration = duration
        self.probabilities = tuple(probabilities)
        self.device = torch.device(device)
        self.selected = torch.full((num_envs,), -1, dtype=torch.long, device=device)
        self.remaining = torch.zeros(num_envs, dtype=torch.long, device=device)
        self.probability = torch.zeros(num_envs, device=device)
        self._event_rng = [torch.Generator().manual_seed(_stream_seed(seed, i, "event"))
                           for i in range(num_envs)]
        self._prob_rng = [torch.Generator().manual_seed(_stream_seed(seed, i, "probability"))
                          for i in range(num_envs)]

    def reset(self, indices=None, seed=None):
        rows = list(range(self.num_envs)) if indices is None else list(indices)
        for i in rows:
            if seed is not None:
                self._event_rng[i].manual_seed(_stream_seed(seed, i, "event"))
                self._prob_rng[i].manual_seed(_stream_seed(seed, i, "probability"))
            self.remaining[i] = 0
            self.selected[i] = -1
            choice = int(torch.randint(len(self.probabilities), (), generator=self._prob_rng[i]))
            self.probability[i] = self.probabilities[choice]
        self._prepare(rows)

    def _prepare(self, rows):
        for i in rows:
            # Draw at every simulated step, even during an existing event, so
            # matched seeds define time-indexed candidates independently of p.
            trigger = float(torch.rand((), generator=self._event_rng[i]))
            candidate = int(torch.randint(self.n_agents, (), generator=self._event_rng[i]))
            if self.remaining[i] == 0 and trigger < float(self.probability[i]):
                self.selected[i] = candidate
                self.remaining[i] = self.duration

    @property
    def flags(self) -> Tensor:
        ids = torch.arange(self.n_agents, device=self.device)
        return (self.selected[:, None] == ids) & (self.remaining[:, None] > 0)

    def execute(self, requested: Tensor) -> Tensor:
        if requested.shape != (self.num_envs, self.n_agents, 2):
            raise ValueError("Expected [num_envs, three agents, two action axes]")
        if not torch.isfinite(requested).all():
            raise ValueError("Requested actions must be finite")
        # Out-of-place: PPO must retain requested actions and their log probs.
        return requested.clamp(-1, 1).masked_fill(self.flags.unsqueeze(-1), 0)

    def advance(self, active: Tensor):
        if active.shape != (self.num_envs,):
            raise ValueError("active must have one boolean per environment")
        self.remaining.sub_(1).clamp_(min=0)
        self.remaining[~active] = 0
        self.selected[self.remaining == 0] = -1
        self._prepare(active.nonzero(as_tuple=False).flatten().tolist())
