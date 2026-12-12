"""Diagnostic geometry and recovery events, excluded from policy inputs."""

from dataclasses import dataclass, asdict

import torch


def beam_geometry(positions, beam_position, beam_angle, package_position, gaps, tolerance):
    angle = beam_angle.squeeze(-1)
    axis = torch.stack((angle.cos(), angle.sin()), dim=-1)
    projections = ((positions - beam_position.unsqueeze(-2)) * axis.unsqueeze(-2)).sum(-1)
    package_projection = ((package_position - beam_position) * axis).sum(-1, keepdim=True)
    ordered = projections.sort(-1).values
    intervals = ordered.diff(dim=-1)
    imbalance = (intervals[..., :1] - intervals[..., 1:]).abs()
    # Closest point on the finite, 0.8-unit Balance beam. Contact from below is
    # a geometric support proxy, not a claim to measure the contact force.
    nearest = beam_position.unsqueeze(-2) + projections.clamp(-0.4, 0.4).unsqueeze(-1) * axis.unsqueeze(-2)
    supporting = (gaps <= tolerance) & (positions[..., 1] < nearest[..., 1])
    count = supporting.sum(-1, keepdim=True)
    support_center = (projections * supporting).sum(-1, keepdim=True) / count.clamp_min(1)
    offset = torch.where(count > 0, (support_center - package_projection).abs(), 0)
    tilt = ((angle + torch.pi / 2) % torch.pi - torch.pi / 2).abs().unsqueeze(-1)
    return {
        "beam_tilt": tilt, "spacing_imbalance": imbalance,
        "agent_projection": projections, "package_projection": package_projection,
        "supporting": supporting, "support_count": count.float(),
        "support_package_offset": offset,
    }


@dataclass
class RecoveryEvent:
    agent: int
    start_step: int
    resume_step: int | None = None
    recovered_step: int | None = None
    recovery_steps: int | None = None
    support_lost_during_freeze: bool = False
    status: str = "frozen"
    terminal_outcome: str | None = None


class RecoveryTracker:
    """One episode; latency counts active-control steps to confirmed support.

    New freezes or termination censor an unfinished event. Recovery requires
    `persistence` consecutive supporting contacts after actuation resumes.
    No censored event receives a zero recovery time.
    """

    def __init__(self, persistence=3):
        if not isinstance(persistence, int) or persistence < 1:
            raise ValueError("persistence must be a positive integer")
        self.persistence = persistence
        self.events = []
        self.current = None
        self.streak = 0

    def update(self, *, step, new_agent, frozen_agent, remaining, supporting, outcome=None):
        if new_agent is not None:
            if self.current is not None:
                self.current.status = "new_freeze"
            self.current = RecoveryEvent(agent=new_agent, start_step=step)
            self.events.append(self.current)
            self.streak = 0
        event = self.current
        if event is None:
            return
        if frozen_agent == event.agent:
            event.support_lost_during_freeze |= not bool(supporting[event.agent])
            if remaining == 1:
                event.status = "waiting"
        elif event.resume_step is None:
            # Record an executed active-control step, not a prediction made on
            # the last frozen step. An immediate new freeze may prevent resume.
            event.resume_step = step
        if outcome is not None:
            event.status = "failure" if outcome == "failure" else "episode_end"
            event.terminal_outcome = outcome
            self.current = None
            return
        if event.resume_step is None:
            return
        if step >= event.resume_step:
            self.streak = self.streak + 1 if supporting[event.agent] else 0
            if self.streak >= self.persistence:
                event.recovered_step = step
                event.recovery_steps = step - event.resume_step + 1
                event.status = "recovered"
                self.current = None

    def records(self):
        return [asdict(event) for event in self.events]
