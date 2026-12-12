"""Mask only direct actor terms; never mask critic targets or GAE sequences."""

import torch


def masked_mean(values, mask):
    mask = torch.broadcast_to(mask.to(torch.bool), values.shape)
    included = torch.where(mask, values, torch.zeros_like(values))
    return included.sum() / mask.sum().clamp_min(1)


def normalize_actor_advantage(advantage, mask, eps=1e-8):
    mask = torch.broadcast_to(mask.to(torch.bool), advantage.shape)
    mean = masked_mean(advantage, mask)
    variance = masked_mean((advantage - mean).square(), mask)
    return torch.where(mask, (advantage - mean) / (variance.sqrt() + eps), 0)
