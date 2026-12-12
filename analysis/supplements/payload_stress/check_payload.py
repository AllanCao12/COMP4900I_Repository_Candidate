"""Independently audit the reported payload transition and paired contrast tables."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean


OUTCOMES = ("success", "failure", "timeout")
KINDS = ("real", "native_derived")
MASSES = (5.0, 6.25)
SEEDS = range(7)


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def reference_file(archive, seed, kind):
    if seed >= 5:
        tag = f"{'D' if kind == 'real' else 'N'}{seed}"
        return archive / f"experiment_supplement/independent_replication/evaluation/{tag}/second/test/episodes.csv"
    if kind == "native_derived":
        return archive / f"experiment_supplement/capacity_control/evaluations/D{seed}/second/test/episodes.csv"
    return archive / f"evidence/scene_followup/results/seed_{seed}/test/episodes.csv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    identities, world_spawns, input_spawns, events_checked = {}, defaultdict(set), defaultdict(set), 0
    for seed in SEEDS:
        for kind in KINDS:
            fit = args.results / f"{kind}_{seed}"
            provenance = json.loads((fit / "provenance.json").read_text(encoding="utf-8"))
            for name, key in (("episodes.csv", "episodes_sha256"), ("freeze_events.csv", "events_sha256")):
                assert sha256((fit / name).read_bytes()).hexdigest() == provenance[key]
            assert provenance["reference_world"]["package"]["mass"] == MASSES[0]
            assert provenance["heavy_world"]["package"]["mass"] == MASSES[1]
            ref_path = reference_file(args.archive, seed, kind)
            assert sha256(ref_path.read_bytes()).hexdigest() == provenance["reference_hashes"]["episodes.csv"]
            refs = {int(row["episode"]): row for row in read(ref_path) if row["method"] == "D"
                    and int(row["training_seed"]) == seed and float(row["probability"]) == 0.2 and int(row["episode"]) < 20}
            raw = read(fit / "episodes.csv")
            heavy = {int(row["case"]): row for row in raw if row["arm"] == "heavy"}
            replay = {int(row["case"]): row for row in raw if row["arm"] == "reference_replay"}
            assert set(refs) == set(heavy) == set(range(20)) and set(replay) == {0, 1} and len(raw) == 22
            identities[seed, kind, MASSES[0]] = {index: row["outcome"] for index, row in refs.items()}
            identities[seed, kind, MASSES[1]] = {index: row["outcome"] for index, row in heavy.items()}
            events = defaultdict(list)
            for row in read(fit / "freeze_events.csv"):
                events[row["arm"], int(row["case"])].append((int(row["start_step"]), int(row["agent"])))
            for row in raw:
                index = int(row["case"])
                assert int(row["episode_seed"]) == 3093671 + index and int(row["freeze_seed"]) == 3567201 + index
                assert row["reference_spawn_sha256"] == row["heavy_spawn_sha256"]
                assert row["reference_actor_spawn_sha256"] == row["heavy_actor_spawn_sha256"]
                world_spawns[index].add(row["heavy_spawn_sha256"])
                input_spawns[index, kind].add(row["heavy_actor_spawn_sha256"])
                stream = events[row["arm"], index]
                assert sum(min(5, int(row["steps"]) - step + 1) for step, _ in stream) == int(row["frozen_steps"])
                events_checked += len(stream)
            for index, row in replay.items():
                assert all(row[key] == refs[index][key] for key in ("episode_seed", "freeze_seed", "outcome", "steps", "frozen_steps"))
                assert abs(float(row["team_return"]) - float(refs[index]["team_return"])) <= 0.00002
    assert len(world_spawns) == 20 and len(input_spawns) == 40
    assert all(len(hashes) == 1 for hashes in [*world_spawns.values(), *input_spawns.values()])
    contrasts = read(args.results / "mean_contrasts.csv")
    by_seed = {(int(row["training_seed"]), float(row["payload_mass"])): row for row in read(args.results / "paired_seed_contrasts.csv")}
    transitions = Counter()
    for seed in SEEDS:
        for mass in MASSES:
            a, b = (identities[seed, kind, mass] for kind in KINDS)
            for outcome in OUTCOMES:
                value = 100 * (list(a.values()).count(outcome) - list(b.values()).count(outcome)) / len(a)
                assert abs(float(by_seed[seed, mass][f"real_minus_native_{outcome}_pp"]) - value) < 1e-9
            for index in a:
                transitions[f"native_to_real_mass_{mass:g}", b[index], a[index]] += 1
        for kind in KINDS:
            a, b = (identities[seed, kind, mass] for mass in MASSES)
            for index in a:
                transitions[f"mass_5_to_6.25_{kind}", a[index], b[index]] += 1
    for row in contrasts:
        mass = float(row["payload_mass"])
        for outcome in OUTCOMES:
            col = f"real_minus_native_{outcome}_pp"
            assert abs(float(row[col]) - mean(float(by_seed[seed, mass][col]) for seed in SEEDS)) < 1e-9
    cross = read(args.results / "outcome_transitions_pooled.csv")
    assert len(cross) == 36
    for row in cross:
        key = row["comparison"], row["from_outcome"], row["to_outcome"]
        assert int(row["layout_seed_pairs"]) == transitions[key]
    totals = read(args.results / "by_mass.csv")
    for row in totals:
        mass, kind = float(row["payload_mass"]), row["input"]
        pooled = Counter(outcome for seed in SEEDS for outcome in identities[seed, kind, mass].values())
        assert int(row["n"]) == sum(pooled.values()) == 140
        assert all(int(row[outcome]) == pooled[outcome] for outcome in OUTCOMES)
    print(f"Verified 280 archived episodes, 280 heavier-mass episodes, 28 reference replays, {events_checked} new events, and all 36 pooled transition counts.")


if __name__ == "__main__":
    main()
