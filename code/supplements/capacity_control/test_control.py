"""Verify that the control adds only native-derived inputs and preserves critic state."""

from control import DEFAULT_ARCHIVE, install_native_derived_input


def test_native_derived_inputs():
    install_native_derived_input(DEFAULT_ARCHIVE)
    import torch
    from robust_balance import environment
    from robust_balance.config import BalanceConfig
    from robust_balance.observations import build_observations

    env = environment.RobustBalanceEnv(BalanceConfig(method="D", num_envs=2, seed=17))
    try:
        env.step(torch.full((2, 3, 2), 0.6))
        env.freeze.selected[0] = 1
        env.freeze.remaining[0] = 5
        agents = env.vmas.agents
        pos = torch.stack([agent.state.pos for agent in agents], dim=1)
        vel = torch.stack([agent.state.vel for agent in agents], dim=1)
        ball = env.vmas.scenario.package
        beam = env.vmas.scenario.line
        new = env.observe()
        original, critic = build_observations(env._native, env.freeze.flags, pos, vel, True)
        slots = torch.cat((ball.state.pos[:, None] - pos, ball.state.vel[:, None] - vel,
                           beam.state.pos[:, None] - pos, beam.state.vel[:, None] - vel), dim=-1)
        changed_pos = pos.flip(1)
        changed_vel = vel + 10
        shuffled, same_critic = environment.build_observations(
            env._native, env.freeze.flags, changed_pos, changed_vel, True
        )
        assert new.actor.shape == original.shape == (2, 3, 25)
        assert torch.equal(new.actor[..., :17], original[..., :17])
        assert new.actor[0, 1, 16] == 1
        assert (slots[..., (2, 3, 6, 7)] != 0).any()
        assert torch.equal(new.actor[..., 17:], slots)
        assert torch.equal(new.actor, shuffled)
        assert torch.equal(new.critic_state, critic)
        assert torch.equal(critic, same_critic)
    finally:
        env.close()
        environment.build_observations = build_observations
