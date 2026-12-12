"""Resume the interrupted SP cell without rerunning its validated prefix episodes."""

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PureWindowsPath
from subprocess import run

from evaluate_crossed_scene_freeze import (
    DEFAULT_ARCHIVE, DEFAULT_OUTPUT, METHODS, N, PROTOCOL, RATE, SEEDS,
    expected_pairs, observed_pair, offsets, read_csv, saved_models, validate_cell, write_csv,
)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def episode_key(row):
    return row["method"], int(row["episode"]), observed_pair(row)


def check_logs(episodes, events):
    by_episode = defaultdict(list)
    for event in events:
        if None in event.values():
            raise ValueError("Truncated event row")
        by_episode[episode_key(event)].append(int(event["start_step"]))
    seen = set()
    for row in episodes:
        key = episode_key(row)
        if None in row.values() or key in seen:
            raise ValueError(f"Invalid episode row: {row}")
        seen.add(key)
        steps = int(row["steps"])
        starts = sorted(by_episode.pop(key, []))
        duration = PROTOCOL["freeze_duration"]
        if (
            any(start < 1 or start > steps for start in starts)
            or any(after - before < duration for before, after in zip(starts, starts[1:]))
            or sum(min(duration, steps - start + 1) for start in starts) != int(row["frozen_steps"])
        ):
            raise ValueError(f"Invalid freeze log for {key}")
    if by_episode:
        raise ValueError("Freeze log has events without a matching episode")


def original_prefix(output, seed):
    folder = output / "SP" / f"seed_{seed}" / "test"
    paths = {name: folder / name for name in ("episodes.csv", "recoveries.csv", "manifest.json")}
    episodes = read_csv(paths["episodes.csv"])
    events = read_csv(paths["recoveries.csv"])
    manifest = json.loads(paths["manifest.json"].read_text(encoding="utf-8"))
    check_logs(episodes, events)
    if (
        manifest["learning"] or manifest["deterministic_action"] != "TanhNormal.deterministic_sample"
        or manifest["probabilities"] != [RATE] or manifest["episodes_per_condition"] != N
        or {(entry["episode_seed"], entry["freeze_seed"]) for entry in manifest["seeds"]} != expected_pairs("SP")
    ):
        raise ValueError(f"Unexpected original manifest: {folder}")
    starts = {method: sum(row["method"] == method for row in episodes) for method in METHODS}
    scen, freeze = offsets("SP")
    for method, count in starts.items():
        keys = [episode_key(row) for row in episodes if row["method"] == method]
        if keys != [
            (method, i, (3_000_000 + scen + i, 3_500_000 + freeze + i)) for i in range(count)
        ] or count > N:
            raise ValueError(f"Expected a contiguous original prefix for {method}, seed {seed}")
    if any(int(row["training_seed"]) != seed or float(row["probability"]) != RATE for row in episodes):
        raise ValueError(f"Unexpected original episode condition for seed {seed}")
    checksums = {path.relative_to(output).as_posix(): sha256(path) for path in paths.values()}
    return episodes, events, manifest, starts, checksums


def suffix_path(output, seed, method, first):
    return output / "recovery" / "suffix" / "SP" / f"seed_{seed}" / f"{method}_{first}_{N - 1}"


def run_suffix(output, model, env, source, seed, method, first):
    folder = suffix_path(output, seed, method, first)
    if folder.exists():
        print(f"Found {seed}/{method} suffix; will validate its manifest and rows", flush=True)
        return
    scen, freeze = offsets("SP")
    print(f"Running SP seed {seed}, method {method}, indices {first} through {N - 1}", flush=True)
    command = [
        sys.executable, "-B", "-m", "robust_balance.evaluate", "--checkpoints", str(model),
        "--output-dir", str(folder), "--split", "test", "--device", "cpu",
        "--episode-seed", str(scen + first), "--freeze-seed", str(freeze + first),
        "--episodes", str(N - first), "--probabilities", str(RATE),
    ]
    run(command, cwd=source, env=env, check=True)


def read_suffix(output, model, seed, method, first):
    folder = suffix_path(output, seed, method, first) / "test"
    paths = {name: folder / name for name in ("episodes.csv", "recoveries.csv", "manifest.json")}
    episodes = read_csv(paths["episodes.csv"])
    events = read_csv(paths["recoveries.csv"])
    manifest = json.loads(paths["manifest.json"].read_text(encoding="utf-8"))
    scen, freeze = offsets("SP")
    planned_pairs = [
        (3_000_000 + scen + i, 3_500_000 + freeze + i) for i in range(first, N)
    ]
    policy = manifest["policies"][0]
    signature = policy["training_signature"]
    if (
        manifest["status"] != "complete" or manifest["learning"]
        or manifest["split"] != "test" or manifest["probabilities"] != [RATE]
        or manifest["deterministic_action"] != "TanhNormal.deterministic_sample"
        or manifest["freeze_duration_override"] is not None
        or manifest["completed_episodes"] != N - first or manifest["episodes_per_condition"] != N - first
        or [(pair["episode_seed"], pair["freeze_seed"]) for pair in manifest["seeds"]] != planned_pairs
        or len(manifest["policies"]) != 1 or policy["method"] != method or policy["training_seed"] != seed
        or policy["policy_type"] != "trained" or PureWindowsPath(policy["checkpoint"]).name != model.name
        or signature["frames"] != PROTOCOL["training_frames"]
        or signature["max_steps"] != PROTOCOL["horizon"]
        or signature["freeze_duration"] != PROTOCOL["freeze_duration"]
        or [observed_pair(row) for row in episodes] != planned_pairs
        or [int(row["episode"]) for row in episodes] != list(range(N - first))
        or any(
            row["method"] != method or int(row["training_seed"]) != seed or float(row["probability"]) != RATE
            for row in episodes
        )
    ):
        raise ValueError(f"Unexpected recovery results: {folder}")
    check_logs(episodes, events)
    for row in episodes + events:
        row["episode"] = str(int(row["episode"]) + first)
    checksums = {path.relative_to(output).as_posix(): sha256(path) for path in paths.values()}
    return episodes, events, checksums


def assemble(output, models, prefixes):
    assembled = {}
    combined = []
    for seed in SEEDS:
        episodes, events, original_manifest, starts, hashes = prefixes[seed]
        recovered_hashes = {}
        for method, first in starts.items():
            if first == N:
                continue
            model = models[seed][METHODS.index(method)]
            new_episodes, new_events, files = read_suffix(output, model, seed, method, first)
            episodes.extend(new_episodes)
            events.extend(new_events)
            recovered_hashes.update(files)
        check_logs(episodes, events)
        combined.extend(episodes)
        confirmation = {
            "assembly": "Validated original prefix and independently recorded same-seed suffixes.",
            "original_status": original_manifest["status"],
            "original_prefix_counts": starts,
            "original_sha256": hashes,
            "suffix_sha256": recovered_hashes,
        }
        assembled[seed] = episodes, events, dict(
            original_manifest, status="complete", completed_episodes=len(episodes), recovery=confirmation,
        )
    validate_cell(combined, "SP")
    for seed, (episodes, events, manifest) in assembled.items():
        folder = output / "recovery" / "assembled" / "SP" / f"seed_{seed}" / "test"
        folder.mkdir(parents=True, exist_ok=True)
        episodes_path = folder / "episodes.csv"
        events_path = folder / "recoveries.csv"
        write_csv(episodes_path, episodes)
        write_csv(events_path, events)
        manifest["recovery"]["assembled_sha256"] = {
            path.relative_to(output).as_posix(): sha256(path) for path in (episodes_path, events_path)
        }
        write_json(folder / "manifest.json", manifest)
    print("Validated the assembled 1,000-episode SP cell.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--assemble-only", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    models, env, source = saved_models(args.archive.resolve())
    prefixes = {seed: original_prefix(output, seed) for seed in SEEDS}
    jobs = [
        (seed, method, first)
        for seed, prefix in prefixes.items() for method, first in prefix[3].items() if first < N
    ]
    (output / "recovery").mkdir(exist_ok=True)
    write_json(output / "recovery" / "resume_plan.json", {
        "cell": "SP", "preserved_episodes": sum(len(prefix[0]) for prefix in prefixes.values()),
        "new_episodes": sum(N - first for _seed, _method, first in jobs),
        "jobs": [{"training_seed": seed, "method": method, "first_index": first, "last_index": N - 1}
                 for seed, method, first in jobs],
    })
    if not args.assemble_only:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [
                pool.submit(
                    run_suffix, output, models[seed][METHODS.index(method)], env, source, seed, method, first,
                )
                for seed, method, first in sorted(jobs, key=lambda job: job[2])
            ]
            for future in futures:
                future.result()
    assemble(output, models, prefixes)


if __name__ == "__main__":
    main()
