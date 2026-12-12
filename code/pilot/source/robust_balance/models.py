"""One decentralized actor shared by all agents; no agent-axis mixing."""

import torch
from torch import nn, Tensor


class TeammateEncoder(nn.Module):
    def __init__(self, hidden_dim=32, embedding_dim=16):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(4, hidden_dim), nn.Tanh(),
            nn.Linear(hidden_dim, embedding_dim), nn.Tanh(),
        )
        self.embedding_dim = embedding_dim

    def forward(self, teammates: Tensor) -> Tensor:
        if teammates.shape[-2:] != (2, 4):
            raise ValueError("Expected two anonymous four-component teammate vectors")
        return self.network(teammates).mean(dim=-2)


class ActorBackbone(nn.Module):
    """Returns distribution logits; BenchMARL extracts loc and positive scale.

    The same module operates on every agent independently, including an input
    containing only one agent. The centralized critic is a separate network.
    """

    def __init__(self, extended=False, hidden_dim=64, embedding_dim=16, output_dim=4):
        super().__init__()
        self.extended = extended
        self.encoder = TeammateEncoder(32, embedding_dim) if extended else None
        input_dim = 17 + (embedding_dim if extended else 0)
        self.head = nn.Sequential(
            nn.Linear(input_dim, hidden_dim), nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim), nn.Tanh(),
            nn.Linear(hidden_dim, output_dim),
        )

    def forward(self, observation: Tensor) -> Tensor:
        expected = 25 if self.extended else 17
        if observation.shape[-1] != expected:
            raise ValueError(f"Expected actor observation width {expected}")
        features = observation[..., :17]
        if self.extended:
            teammates = observation[..., 17:].reshape(*observation.shape[:-1], 2, 4)
            features = torch.cat((features, self.encoder(teammates)), dim=-1)
        return self.head(features)
