import pytest
import torch
import vmas

from robust_balance import BalanceConfig, RobustBalanceEnv


def test_clean_environment_matches_native_balance_rewards_and_physics():
    config = BalanceConfig(num_envs=4, seed=17)
    env = RobustBalanceEnv(config)
    native = vmas.make_env("balance", num_envs=4, device="cpu", continuous_actions=True,
                           n_agents=3, package_mass=5, max_steps=200,
                           random_package_pos_on_line=True, clamp_actions=True,
                           terminated_truncated=True)
    original = native.reset(seed=17)
    assert torch.equal(env.observe().actor[..., :16], torch.stack(original, 1))
    action = torch.tensor([0.2, 0.8]).expand(4, 3, 2).clone()
    for _ in range(12):
        result = env.step(action)
        obs, reward, terminated, truncated, _ = native.step([action[:, i].clone() for i in range(3)])
        assert torch.equal(result.observation.actor[..., :16], torch.stack(obs, 1))
        assert torch.equal(result.team_reward, reward[0])
        assert torch.equal(result.terminated, terminated.bool())
        assert torch.equal(result.truncated, truncated.bool() & ~terminated.bool())
        assert (result.actor_loss_mask == 1).all()
        if result.done.any():
            break


def test_zero_control_still_allows_gravity_and_motion():
    env = RobustBalanceEnv(BalanceConfig(evaluation_probability=1.0))
    obs = env.observe()
    selected = int(env.freeze.selected[0])
    initial_position = env.vmas.agents[selected].state.pos.clone()
    action = torch.ones(1, 3, 2)
    original = action.clone()
    result = env.step(action)
    assert obs.actor[0, selected, 16] == 1
    assert torch.equal(action, original)
    assert (result.executed_action[0, selected] == 0).all()
    assert not torch.equal(initial_position, env.vmas.agents[selected].state.pos)
    assert torch.equal(result.actor_loss_mask.squeeze(-1).bool(), ~result.frozen)
    for i in range(3):
        assert torch.allclose(env.vmas.agents[i].action.u, result.executed_action[:, i] * 0.7)


def test_flags_refer_to_executed_step_not_next_step():
    env = RobustBalanceEnv(BalanceConfig(evaluation_probability=1.0, freeze_duration=1))
    for _ in range(4):
        obs = env.observe()
        result = env.step(torch.zeros(1, 3, 2))
        assert torch.equal(obs.actor[..., 16].bool(), result.frozen)
        if result.done.any():
            env.reset()


def test_partial_reset_preserves_other_physical_and_freeze_states():
    env = RobustBalanceEnv(BalanceConfig(num_envs=3, evaluation_probability=1.0))
    env.step(torch.ones(3, 3, 2) * 0.5)
    obs, flags = env.observe(), env.freeze.flags.clone()
    steps = env.steps.clone()
    remaining = env.freeze.remaining.clone()
    env.reset([1], seed=12)
    assert torch.equal(env.observe().actor[[0, 2]], obs.actor[[0, 2]])
    assert torch.equal(env.freeze.flags[[0, 2]], flags[[0, 2]])
    assert torch.equal(env.freeze.remaining[[0, 2]], remaining[[0, 2]])
    assert torch.equal(env.steps[[0, 2]], steps[[0, 2]])
    assert env.steps[1] == 0 and env.freeze.remaining[1] == 5


def test_matched_physics_and_freeze_streams_across_methods():
    a = RobustBalanceEnv(BalanceConfig(num_envs=3, evaluation_probability=0.2))
    d = RobustBalanceEnv(BalanceConfig(method="D", num_envs=3, evaluation_probability=0.2))
    for _ in range(12):
        assert torch.equal(a.observe().critic_state, d.observe().critic_state)
        assert torch.equal(a.freeze.flags, d.freeze.flags)
        action = torch.ones(3, 3, 2) * 0.5
        first, second = a.step(action), d.step(action)
        assert torch.equal(first.team_reward, second.team_reward)
        if first.done.any():
            rows = first.done.nonzero().flatten().tolist()
            a.reset(rows, seed=42, freeze_seed=99)
            d.reset(rows, seed=42, freeze_seed=99)


@pytest.mark.parametrize("ground,target,last,expected", [
    (False, True, False, "success"), (True, False, False, "failure"),
    (True, True, False, "failure"), (False, False, True, "timeout"),
    (False, True, True, "success"), (True, True, True, "failure"),
])
def test_outcome_precedence_uses_simulator_overlap_checks(monkeypatch, ground, target, last, expected):
    env = RobustBalanceEnv(BalanceConfig(max_steps=450))
    world, scenario = env.vmas.world, env.vmas.scenario
    native_overlap = world.is_overlapping
    # Keep physics and reward real; inject only terminal overlap cases after
    # physics, including contacts impossible to arrange reliably by hand.
    native_step = env.vmas.step
    def step(actions):
        output = native_step(actions)
        def overlap(x, y):
            if y is scenario.floor:
                return torch.tensor([ground])
            if x is scenario.package and y is scenario.package.goal:
                return torch.tensor([target])
            return native_overlap(x, y)
        monkeypatch.setattr(world, "is_overlapping", overlap)
        return output
    monkeypatch.setattr(env.vmas, "step", step)
    if last:
        env.steps[:] = env.config.max_steps - 1
    result = env.step(torch.zeros(1, 3, 2))
    assert result.success.item() == (expected == "success")
    assert result.failure.item() == (expected == "failure")
    assert result.timeout.item() == (expected == "timeout")


def test_reset_required_after_terminal_step_and_exposure_counts_team_steps():
    env = RobustBalanceEnv(BalanceConfig(evaluation_probability=1.0))
    env.step(torch.zeros(1, 3, 2))
    assert env.frozen_fraction.item() == 1.0  # one team step, not one third
    env.needs_reset[:] = True
    with pytest.raises(RuntimeError):
        env.step(torch.zeros(1, 3, 2))
    env.reset()
    assert env.frozen_steps.item() == 0 and env.episode_return.item() == 0


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA hardware unavailable")
def test_cuda_environment_and_encoder():
    from robust_balance.models import ActorBackbone
    env = RobustBalanceEnv(BalanceConfig(device="cuda:0", method="D", num_envs=2,
                                         evaluation_probability=1))
    model = ActorBackbone(extended=True).to("cuda:0")
    observation = env.observe()
    result = env.step(torch.tanh(model(observation.actor)[..., :2]))
    assert result.team_reward.device.type == "cuda"

