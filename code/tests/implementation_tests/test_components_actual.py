import pytest
import torch

from robust_balance.config import BalanceConfig, FREEZE_PROBABILITIES
from robust_balance.freeze import FreezeScheduler
from robust_balance.masking import masked_mean, normalize_actor_advantage
from robust_balance.models import ActorBackbone, TeammateEncoder
from robust_balance.observations import relative_teammates, build_observations


def scheduler(p=1.0, k=5, batch=3, seed=7):
    result = FreezeScheduler(batch, 3, k, (p,), seed, "cpu")
    result.reset()
    return result


@pytest.mark.parametrize("method,extended,mixture", [
    ("A", False, False), ("B", False, True), ("C", True, False), ("D", True, True),
])
def test_four_configurations(method, extended, mixture):
    config = BalanceConfig(method=method)
    assert config.extended == extended
    assert config.probabilities == (FREEZE_PROBABILITIES if mixture else (0.0,))
    assert config.actor_dim == (25 if extended else 17)
    assert BalanceConfig(method=method, evaluation_probability=0.1).probabilities == (0.1,)


@pytest.mark.parametrize("kwargs", [
    {"method": "E"}, {"num_envs": 0}, {"freeze_duration": 0},
    {"freeze_duration": 1.5}, {"freeze_duration": True},
    {"n_agents": 4}, {"package_mass": 6}, {"max_steps": 0},
    {"evaluation_probability": float("nan")}, {"evaluation_probability": -0.1},
])
def test_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        BalanceConfig(**kwargs)


@pytest.mark.parametrize("k", [1, 5, 10])
def test_freeze_lasts_exactly_k_steps_including_trigger(k):
    freeze = scheduler(k=k)
    initial = freeze.flags.clone()
    freeze.probability.zero_()  # isolate the already triggered event
    for _ in range(k):
        assert torch.equal(freeze.flags, initial)
        freeze.advance(torch.ones(3, dtype=torch.bool))
    assert not freeze.flags.any()


def test_events_may_restart_immediately():
    freeze = scheduler(k=5)
    for _ in range(5):
        freeze.advance(torch.ones(3, dtype=torch.bool))
    assert torch.equal(freeze.remaining, torch.full((3,), 5))
    assert (freeze.flags.sum(-1) == 1).all()


def test_override_preserves_request_and_other_agents():
    freeze = scheduler()
    requested = torch.arange(18).reshape(3, 3, 2).float() / 10 - 0.8
    original = requested.clone()
    executed = freeze.execute(requested)
    assert torch.equal(requested, original)
    assert (executed[freeze.flags] == 0).all()
    assert torch.equal(executed[~freeze.flags], requested.clamp(-1, 1)[~freeze.flags])


def test_p_zero_never_freezes():
    freeze = scheduler(p=0)
    for _ in range(100):
        assert not freeze.flags.any()
        freeze.advance(torch.ones(3, dtype=torch.bool))


def test_reset_clears_old_event_and_does_not_change_other_rows():
    freeze = scheduler()
    control = scheduler()
    freeze.probabilities = (0.0,)
    freeze.reset([1])
    assert freeze.remaining[1] == 0
    assert freeze.selected[1] == -1
    for _ in range(20):
        freeze.advance(torch.ones(3, dtype=torch.bool))
        control.advance(torch.ones(3, dtype=torch.bool))
        assert torch.equal(freeze.flags[[0, 2]], control.flags[[0, 2]])


def test_uniform_episode_probability_stays_fixed_during_episode():
    freeze = FreezeScheduler(128, 3, 5, FREEZE_PROBABILITIES, 1, "cpu")
    freeze.reset()
    p = freeze.probability.clone()
    assert len(p.unique()) == 5
    for _ in range(8):
        freeze.advance(torch.ones(128, dtype=torch.bool))
        assert torch.equal(p, freeze.probability)


def test_observation_reads_do_not_advance_failure_randomness():
    freeze, control = scheduler(), scheduler()
    for _ in range(20):
        for _ in range(7):
            _ = freeze.flags
        freeze.advance(torch.ones(3, dtype=torch.bool))
        control.advance(torch.ones(3, dtype=torch.bool))
        assert torch.equal(freeze.flags, control.flags)


def test_relative_vectors_have_correct_direction_and_exclude_self():
    positions = torch.tensor([[[1., 2.], [4., 6.], [-2., 3.]]])
    velocity = torch.tensor([[[2., 1.], [0., 3.], [1., -1.]]])
    features = relative_teammates(positions, velocity)
    assert features.shape == (1, 3, 2, 4)
    assert torch.equal(features[0, 0], torch.tensor([[3., 4., -2., 2.], [-3., 1., -1., -2.]]))
    assert torch.equal(features[0, 1, 0], -features[0, 0, 0])


def test_critic_state_excludes_status_and_extension():
    native = torch.randn(4, 3, 16)
    positions, velocities = torch.randn(4, 3, 2), torch.randn(4, 3, 2)
    a, state_a = build_observations(native, torch.zeros(4, 3).bool(), positions, velocities, False)
    d, state_d = build_observations(native, torch.ones(4, 3).bool(), positions, velocities, True)
    assert a.shape == (4, 3, 17) and d.shape == (4, 3, 25)
    assert torch.equal(state_a, native.flatten(-2))
    assert torch.equal(state_a, state_d)


def test_encoder_and_distribution_logits_are_permutation_invariant():
    torch.manual_seed(3)
    encoder = TeammateEncoder()
    teammates = torch.randn(4, 3, 2, 4)
    assert torch.allclose(encoder(teammates), encoder(teammates.flip(-2)), atol=1e-7)
    actor = ActorBackbone(extended=True)
    base = torch.randn(4, 3, 17)
    normal = torch.cat((base, teammates.flatten(-2)), dim=-1)
    swapped = torch.cat((base, teammates.flip(-2).flatten(-2)), dim=-1)
    assert torch.allclose(actor(normal), actor(swapped), atol=1e-7)


@pytest.mark.parametrize("extended", [False, True])
def test_actor_has_no_cross_agent_input_dependence(extended):
    actor = ActorBackbone(extended=extended)
    observation = torch.randn(2, 3, 25 if extended else 17, requires_grad=True)
    actor(observation)[:, 0].sum().backward()
    assert torch.count_nonzero(observation.grad[:, 1:]) == 0
    assert torch.allclose(actor(observation)[:, 0], actor(observation[:, 0]), atol=1e-7)


def test_encoder_receives_training_gradients():
    actor = ActorBackbone(extended=True)
    actor(torch.randn(5, 3, 25)).square().mean().backward()
    assert all(p.grad is not None for p in actor.encoder.parameters())
    assert sum(p.grad.abs().sum() for p in actor.encoder.parameters()) > 0


def test_masked_actor_terms_ignore_excluded_samples_and_normalize_included():
    values = torch.tensor([2., 100., 6.], requires_grad=True)
    mask = torch.tensor([1, 0, 1])
    loss = masked_mean(values, mask)
    loss.backward()
    assert loss == 4
    assert torch.equal(values.grad, torch.tensor([0.5, 0., 0.5]))
    normalized = normalize_actor_advantage(values.detach(), mask)
    assert torch.allclose(normalized, torch.tensor([-1., 0., 1.]))


def test_all_masked_actor_loss_is_finite_zero_with_zero_gradients():
    values = torch.randn(7, requires_grad=True)
    loss = masked_mean(values, torch.zeros(7))
    loss.backward()
    assert loss == 0
    assert torch.count_nonzero(values.grad) == 0

