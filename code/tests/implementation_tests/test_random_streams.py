"""Independent run/row RNG domains and reproducible matched evaluations."""

import torch

from robust_balance.config import BalanceConfig, FREEZE_PROBABILITIES
from robust_balance.freeze import FreezeScheduler


def make_scheduler(seed, batch=16):
    return FreezeScheduler(batch, 3, 5, FREEZE_PROBABILITIES, seed, "cpu")


def test_adjacent_training_seeds_do_not_reuse_other_environment_streams():
    generators = []
    for seed in (10000, 10001, 10002):
        scheduler = make_scheduler(seed)
        generators.extend([*scheduler._event_rng, *scheduler._prob_rng])
    seeds = [rng.initial_seed() for rng in generators]
    assert len(seeds) == len(set(seeds))
    states = [bytes(rng.get_state().tolist()) for rng in generators]
    assert len(states) == len(set(states))


def test_probability_and_event_rng_domains_do_not_collide_across_runs():
    first = make_scheduler(7)
    second = make_scheduler(7 + 1000003)
    event_states = {bytes(rng.get_state().tolist()) for rng in second._event_rng}
    probability_states = {bytes(rng.get_state().tolist()) for rng in first._prob_rng}
    assert event_states.isdisjoint(probability_states)


def test_explicit_reset_seed_reproduces_a_fresh_scheduler():
    fresh, reseeded = make_scheduler(17), make_scheduler(55)
    fresh.reset()
    reseeded.reset(seed=17)
    for _ in range(30):
        assert torch.equal(fresh.probability, reseeded.probability)
        assert torch.equal(fresh.flags, reseeded.flags)
        assert torch.equal(fresh.remaining, reseeded.remaining)
        fresh.advance(torch.ones(16, dtype=torch.bool))
        reseeded.advance(torch.ones(16, dtype=torch.bool))


def test_partial_reseed_does_not_change_other_rows_random_states():
    scheduler = make_scheduler(23, batch=3)
    scheduler.reset()
    before = [(rng.get_state().clone(), other.get_state().clone())
              for rng, other in zip(scheduler._event_rng, scheduler._prob_rng)]
    scheduler.reset([1], seed=99)
    for row in (0, 2):
        assert torch.equal(scheduler._event_rng[row].get_state(), before[row][0])
        assert torch.equal(scheduler._prob_rng[row].get_state(), before[row][1])


def test_default_freeze_seed_tracks_the_training_seed():
    from robust_balance.environment import RobustBalanceEnv
    states = []
    for seed in (0, 1, 2):
        env = RobustBalanceEnv(BalanceConfig(method="D", seed=seed))
        try:
            states.append(bytes(env.freeze._event_rng[0].get_state().tolist()))
        finally:
            env.close()
    assert len(states) == len(set(states))
