"""Physical reset reproducibility across distinct VMAS environment instances."""

import random

import numpy as np
import pytest
import torch

from robust_balance import BalanceConfig, RobustBalanceEnv


def test_unrelated_environment_creation_does_not_change_reset_layout():
    config = BalanceConfig(num_envs=3, seed=17)
    reference = RobustBalanceEnv(config)
    try:
        expected = reference.reset([1]).critic_state
    finally:
        reference.close()
    tested = RobustBalanceEnv(config)
    unrelated = RobustBalanceEnv(BalanceConfig(seed=999))
    try:
        actual = tested.reset([1]).critic_state
        assert torch.equal(actual, expected)
    finally:
        tested.close()
        unrelated.close()


def test_interleaved_partial_resets_keep_matching_instances_reproducible():
    config = BalanceConfig(num_envs=3, seed=23)
    first = RobustBalanceEnv(config)
    second = RobustBalanceEnv(config)
    try:
        for rows in ([0], [2], [0, 1], [1]):
            a = first.reset(rows)
            b = second.reset(rows)
            assert torch.equal(a.critic_state, b.critic_state)
    finally:
        first.close()
        second.close()


def test_physical_rng_isolation_preserves_learning_randomness():
    torch.manual_seed(719)
    np.random.seed(719)
    random.seed(719)
    before_torch = torch.random.get_rng_state().clone()
    before_numpy = np.random.get_state()
    before_python = random.getstate()
    env = RobustBalanceEnv(BalanceConfig(seed=17))
    try:
        env.reset([0])
        env.step(torch.zeros(1, 3, 2))
        assert torch.equal(torch.random.get_rng_state(), before_torch)
        after_numpy = np.random.get_state()
        assert after_numpy[0] == before_numpy[0]
        assert np.array_equal(after_numpy[1], before_numpy[1])
        assert after_numpy[2:] == before_numpy[2:]
        assert random.getstate() == before_python
    finally:
        env.close()


def test_failed_physics_call_restores_learning_randomness(monkeypatch):
    env = RobustBalanceEnv(BalanceConfig())
    before_torch = torch.random.get_rng_state().clone()
    before_numpy = np.random.get_state()
    before_python = random.getstate()
    def failing_step(actions):
        torch.rand(1)
        np.random.rand()
        random.random()
        raise RuntimeError("injected physics failure")
    monkeypatch.setattr(env.vmas, "step", failing_step)
    try:
        with pytest.raises(RuntimeError, match="injected physics failure"):
            env.step(torch.zeros(1, 3, 2))
        assert torch.equal(torch.random.get_rng_state(), before_torch)
        after_numpy = np.random.get_state()
        assert np.array_equal(after_numpy[1], before_numpy[1])
        assert after_numpy[2:] == before_numpy[2:]
        assert random.getstate() == before_python
    finally:
        env.close()
