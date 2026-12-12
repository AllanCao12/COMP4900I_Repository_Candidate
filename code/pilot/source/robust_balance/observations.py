"""Actor-only sensing extension; critic receives native observations only."""

import torch
from torch import Tensor


NATIVE_DIM = 16
BASE_DIM = 17
TEAMMATE_DIM = 4
CRITIC_DIM = 48


def relative_teammates(positions: Tensor, velocities: Tensor) -> Tensor:
    """Return [..., i, teammates, (p_j-p_i, v_j-v_i)]. No IDs or flags.

    A temporary tensor order is required for storage. The actor applies the same
    nonlinear map to every row and mean-pools, so storage order has no meaning.
    """
    if positions.shape != velocities.shape or positions.shape[-2:] != (3, 2):
        raise ValueError("Positions and velocities must both end in [3, 2]")
    delta_p = positions.unsqueeze(-3) - positions.unsqueeze(-2)
    delta_v = velocities.unsqueeze(-3) - velocities.unsqueeze(-2)
    pairwise = torch.cat((delta_p, delta_v), dim=-1)
    others = ~torch.eye(3, dtype=torch.bool, device=positions.device)
    return pairwise[..., others, :].reshape(*positions.shape[:-2], 3, 2, 4)


def build_observations(native, flags, positions, velocities, extended):
    if native.shape[-2:] != (3, NATIVE_DIM) or flags.shape != native.shape[:-1]:
        raise ValueError("Expected native [...,3,16] and own flags [...,3]")
    base = torch.cat((native, flags.to(native.dtype).unsqueeze(-1)), dim=-1)
    actor = base
    if extended:
        teammates = relative_teammates(positions, velocities)
        actor = torch.cat((base, teammates.flatten(-2)), dim=-1)
    # A new tensor excludes both status flags and teammate-encoder features.
    critic_state = native.flatten(-2).clone()
    return actor, critic_state
