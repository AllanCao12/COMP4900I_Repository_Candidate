"""Recompute the fixed-window support diagnostic for the five-seed study."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path


ARCHIVE = Path(__file__).resolve().parents[2]
FREEZE_STEPS = 5
WINDOW_STEPS = 10
PERSISTENCE = 3
RATES = (0.05, 0.20)
KEY_COLUMNS = ("method", "training_seed", "probability", "episode", "episode_seed", "freeze_seed")
CATEGORIES = (
    "ended_mid_freeze",
    "ended_at_last_frozen_step",
    "next_freeze_before_resume",
    "confirmed_within_10",
    "next_freeze_within_10",
    "terminal_success_within_10",
    "terminal_failure_within_10",
    "terminal_timeout_within_10",
    "unresolved_at_10",
)


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def episode_key(row):
    return tuple(row[column] for column in KEY_COLUMNS)


def optional_step(value):
    return int(value) if value else None


def classify_event(event, start, next_start, end, outcome):
    release = start + FREEZE_STEPS
    resume = optional_step(event["resume_step"])
    recovered = optional_step(event["recovered_step"])
    latency = optional_step(event["recovery_steps"])
    status = event["status"]

    assert 0 <= int(event["agent"]) < 3 and 1 <= start <= end, event
    assert next_start is None or next_start >= release, event
    assert status in {"recovered", "new_freeze", "failure", "episode_end"}, event
    if resume is None:
        assert end < release or (status == "new_freeze" and next_start == release), event
    else:
        assert resume == release, event
    assert (status == "recovered") == (recovered is not None), event
    assert (latency is None) == (recovered is None), event

    if recovered is not None:
        assert resume is not None and latency == recovered - resume + 1 and latency >= PERSISTENCE, event
        assert recovered < end and (next_start is None or recovered < next_start), event
        return "confirmed_within_10" if recovered < release + WINDOW_STEPS else "unresolved_at_10"

    if status == "new_freeze":
        assert next_start is not None and not event["terminal_outcome"], event
        if resume is None:
            return "next_freeze_before_resume"
        return "next_freeze_within_10" if next_start < release + WINDOW_STEPS else "unresolved_at_10"

    assert next_start is None and event["terminal_outcome"] == outcome, event
    assert (status == "failure") == (outcome == "failure"), event
    if end < release - 1:
        return "ended_mid_freeze"
    if end == release - 1:
        return "ended_at_last_frozen_step"
    return f"terminal_{outcome}_within_10" if end < release + WINDOW_STEPS else "unresolved_at_10"


def audit_cell(folder, method, seed, counts):
    episodes = {episode_key(row): row for row in read_rows(folder / "episodes.csv")}
    assert len(episodes) == 400, folder
    assert all(key[:2] == (method, str(seed)) for key in episodes), folder
    events_by_episode = defaultdict(list)
    for event in read_rows(folder / "recoveries.csv"):
        key = episode_key(event)
        assert key in episodes, event
        events_by_episode[key].append(event)

    for key, episode in episodes.items():
        rate = float(episode["probability"])
        end = int(episode["steps"])
        events = sorted(events_by_episode[key], key=lambda event: int(event["start_step"]))
        starts = [int(event["start_step"]) for event in events]
        actual_frozen_steps = sum(min(FREEZE_STEPS, end - start + 1) for start in starts)
        assert actual_frozen_steps == int(episode["frozen_steps"]), episode

        for index, (event, start) in enumerate(zip(events, starts)):
            next_start = starts[index + 1] if index + 1 < len(starts) else None
            category = classify_event(event, start, next_start, end, episode["outcome"])
            support_absent = event["support_lost_during_freeze"]
            assert support_absent in ("True", "False"), event
            if rate in RATES:
                for group in ((method, str(seed)), (method, "all"), ("all", "all")):
                    counts[(*group, rate, support_absent)][category] += 1

    return {key[2:] for key in episodes}, sum(map(len, events_by_episode.values()))


def write_summary(output, counts):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("method", "training_seed", "probability", "support_lost_during_freeze",
                     "all_events", *CATEGORIES))
    for group, categories in sorted(counts.items()):
        writer.writerow((*group, sum(categories.values()), *(categories[name] for name in CATEGORIES)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New CSV path. Defaults to standard output.")
    args = parser.parse_args()

    raw = ARCHIVE / "evidence" / "raw_evaluations"
    counts = defaultdict(Counter)
    paired_keys = None
    total_events = 0
    for method in "ABCD":
        for seed in range(5):
            experiment = "unified_original" if seed < 3 else "unified_extension"
            folder = raw / experiment / f"{method}{seed}" / "test"
            keys, events = audit_cell(folder, method, seed, counts)
            if paired_keys is None:
                paired_keys = keys
            assert keys == paired_keys, folder
            total_events += events

    if args.output is None:
        write_summary(sys.stdout, counts)
    else:
        with args.output.open("x", encoding="utf-8", newline="") as stream:
            write_summary(stream, counts)
    print(f"Audited {total_events:,} events across 20 checkpoint evaluations.", file=sys.stderr)


if __name__ == "__main__":
    main()
