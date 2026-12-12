"""Evaluate two hybrid scene/freeze cells, then audit and summarize all four cells."""

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PureWindowsPath
from statistics import mean, stdev
from subprocess import run


SUPPLEMENT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE = SUPPLEMENT.parent
if not (DEFAULT_ARCHIVE / "model_index.csv").is_file():
    DEFAULT_ARCHIVE = DEFAULT_ARCHIVE / "COMP4900_Paper_Complete_Archive"
DEFAULT_OUTPUT = SUPPLEMENT / "evidence" / "crossed_scene_freeze" / "results"
PROTOCOL = json.loads((DEFAULT_OUTPUT.parent / "protocol.json").read_text(encoding="utf-8"))
METHODS = PROTOCOL["methods"]
SEEDS = PROTOCOL["training_seeds"]
RATE = PROTOCOL["probability"]
N = PROTOCOL["episodes_per_checkpoint_and_cell"]
CELLS = PROTOCOL["cells"]
HYBRIDS = [cell for cell, entry in CELLS.items() if entry["source"] == "new_evaluation"]


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def offsets(cell):
    return (
        PROTOCOL["scene_seed_offsets"][CELLS[cell]["scene"]],
        PROTOCOL["freeze_seed_offsets"][CELLS[cell]["freeze"]],
    )


def expected_pairs(cell):
    scene_offset, freeze_offset = offsets(cell)
    return {(3_000_000 + scene_offset + i, 3_500_000 + freeze_offset + i) for i in range(N)}


def observed_pair(row):
    return int(row["episode_seed"]), int(row["freeze_seed"])


def saved_models(archive):
    sys.path.insert(0, str(archive))
    from run_model import files, index, reset_env, source

    paths = {}
    for seed in SEEDS:
        paths[seed] = []
        for method in METHODS:
            entry = index["unified", f"{method}{seed}"]
            if int(entry["frames"]) != PROTOCOL["training_frames"]:
                raise ValueError(f"Wrong checkpoint budget for {method}{seed}")
            paths[seed].append(files(entry))
    return paths, reset_env(), source("unified")


def launch_job(output, models, env, source, cell, seed):
    folder = output / cell / f"seed_{seed}"
    if folder.exists():
        print(f"Found existing {cell}/seed_{seed}; will validate its manifest and CSV", flush=True)
        return
    scenario_seed, freeze_seed = offsets(cell)
    print(f"Starting {cell}/seed_{seed}", flush=True)
    command = [
        sys.executable, "-B", "-m", "robust_balance.evaluate",
        "--checkpoints", *map(str, models[seed]), "--output-dir", str(folder),
        "--split", PROTOCOL["split"], "--device", "cpu", "--episode-seed", str(scenario_seed),
        "--freeze-seed", str(freeze_seed), "--episodes", str(N), "--probabilities", str(RATE),
    ]
    run(command, cwd=source, env=env, check=True)
    print(f"Completed {cell}/seed_{seed}", flush=True)


def archived_diagonal(archive, cell):
    evidence = archive / "evidence"
    if cell == "PP":
        files = [evidence / "seed_extension" / "controlled_episodes_8000.csv"]
    else:
        second = evidence / "scene_followup" / "results"
        files = [second / f"seed_{seed}" / "test" / "episodes.csv" for seed in SEEDS]
    panel = expected_pairs(cell)
    return [
        row for file in files for row in read_csv(file)
        if float(row["probability"]) == RATE and observed_pair(row) in panel
    ]


def hybrid_test_directory(output, cell, seed):
    assembled = output / "recovery" / "assembled" / cell / f"seed_{seed}" / PROTOCOL["split"]
    if assembled.is_dir():
        return assembled
    return output / cell / f"seed_{seed}" / PROTOCOL["split"]


def check_recovery_hashes(output, manifest):
    recovery = manifest.get("recovery")
    if recovery is None:
        return
    output = output.resolve()
    hashes = recovery["original_sha256"] | recovery["suffix_sha256"] | recovery["assembled_sha256"]
    for relpath, expected in hashes.items():
        path = (output / relpath.replace("\\", "/")).resolve()
        if not path.is_relative_to(output):
            raise ValueError(f"Unexpected recovery evidence path: {relpath}")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Recovery evidence hash mismatch: {relpath}")


def read_hybrids(output, models, cell):
    rows = []
    for seed in SEEDS:
        folder = hybrid_test_directory(output, cell, seed)
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        if (
            manifest["status"] != "complete" or manifest["learning"]
            or manifest["deterministic_action"] != "TanhNormal.deterministic_sample"
            or manifest["split"] != PROTOCOL["split"] or manifest["probabilities"] != [RATE]
            or manifest["freeze_duration_override"] is not None
            or manifest["episodes_per_condition"] != N
            or manifest["completed_episodes"] != N * len(METHODS)
            or Counter((row["episode_seed"], row["freeze_seed"]) for row in manifest["seeds"])
            != Counter(expected_pairs(cell))
            or Counter(model["method"] for model in manifest["policies"]) != Counter(METHODS)
        ):
            raise ValueError(f"Unexpected evaluation manifest: {folder}")
        check_recovery_hashes(output, manifest)
        for model in manifest["policies"]:
            checkpoint = models[seed][METHODS.index(model["method"])]
            signature = model["training_signature"]
            if (
                model["policy_type"] != "trained" or model["training_seed"] != seed
                or PureWindowsPath(model["checkpoint"]).name != checkpoint.name
                or signature["frames"] != PROTOCOL["training_frames"]
                or signature["freeze_duration"] != PROTOCOL["freeze_duration"]
                or signature["max_steps"] != PROTOCOL["horizon"]
            ):
                raise ValueError(f"Unexpected model specification: {folder}: {model}")
        rows.extend(read_csv(folder / "episodes.csv"))
    return rows


def validate_cell(rows, cell):
    groups = defaultdict(list)
    for row in rows:
        steps = int(row["steps"])
        frozen = int(row["frozen_steps"])
        episode_id = int(row["episode"])
        scene_offset, freeze_offset = offsets(cell)
        if (
            row["outcome"] not in ("success", "failure", "timeout")
            or not 1 <= steps <= PROTOCOL["horizon"] or not 0 <= frozen <= steps
            or (row["outcome"] == "timeout" and steps != PROTOCOL["horizon"])
            or float(row["probability"]) != RATE
            or observed_pair(row) != (3_000_000 + scene_offset + episode_id, 3_500_000 + freeze_offset + episode_id)
        ):
            raise ValueError(f"Unexpected episode data in {cell}: {row}")
        groups[row["method"], int(row["training_seed"])].append(row)
    if set(groups) != {(method, seed) for method in METHODS for seed in SEEDS}:
        raise ValueError(f"Unexpected policy coverage in {cell}")
    for key, records in groups.items():
        if Counter(map(observed_pair, records)) != Counter(expected_pairs(cell)):
            raise ValueError(f"Unexpected scene/freeze coverage: {cell}, {key}")
    return groups


def audit_freeze_schedules(archive, output, batches):
    evidence = archive / "evidence"
    sources = [
        ("PP", folder)
        for group in ("unified_original", "unified_extension")
        for folder in (evidence / "raw_evaluations" / group).glob("*/test")
    ]
    sources.extend(("SS", evidence / "scene_followup" / "results" / f"seed_{seed}" / "test") for seed in SEEDS)
    sources.extend((cell, hybrid_test_directory(output, cell, seed)) for cell in HYBRIDS for seed in SEEDS)
    events = defaultdict(list)
    for cell, folder in sources:
        pairs = expected_pairs(cell)
        for row in read_csv(folder / "recoveries.csv"):
            if float(row["probability"]) == RATE and observed_pair(row) in pairs:
                key = cell, row["method"], int(row["training_seed"]), observed_pair(row)
                events[key].append((int(row["start_step"]), int(row["agent"])))
    episodes = [
        (int(row["steps"]), int(row["frozen_steps"]), (cell, method, seed, observed_pair(row)))
        for (cell, method, seed), records in batches.items() for row in records
    ]
    duration = PROTOCOL["freeze_duration"]
    canonical = {}
    for steps, frozen_steps, key in sorted(episodes, reverse=True):
        observed = sorted(events[key])
        stream = key[-1][1]
        reference = canonical.setdefault(stream, observed)
        if (
            sum(min(duration, steps - start + 1) for start, _ in observed) != frozen_steps
            or observed != [event for event in reference if event[0] <= steps]
        ):
            raise ValueError(f"Inconsistent freeze-stream prefix: {key}")
    if len(events) != len(episodes) or len(canonical) != 2 * N:
        raise ValueError("Unexpected coverage of episodes or freeze streams in the event log")
    return {
        "episodes": len(episodes),
        "freeze_streams": len(canonical),
        "freeze_events": sum(map(len, events.values())),
        "check": "Event start steps and robot identities match the shared freeze stream until each episode ends.",
    }


def summarize(output, batches):
    fit = {}
    for (cell, method, seed), rows in sorted(batches.items()):
        outcomes = Counter(row["outcome"] for row in rows)
        fit[cell, method, seed] = {
            "cell": cell, "method": method, "training_seed": seed, "n": len(rows),
            "success": outcomes["success"], "floor_failure": outcomes["failure"], "timeout": outcomes["timeout"],
            "success_pct": 100 * outcomes["success"] / len(rows),
            "mean_return": mean(float(row["team_return"]) for row in rows),
        }
    write_csv(output / "per_seed.csv", list(fit.values()))
    summary = []
    for cell in CELLS:
        for method in METHODS:
            results = [fit[cell, method, seed] for seed in SEEDS]
            success = [result["success_pct"] for result in results]
            returns = [result["mean_return"] for result in results]
            summary.append({
                "cell": cell, "scene_source": CELLS[cell]["scene"], "freeze_source": CELLS[cell]["freeze"],
                "data_source": CELLS[cell]["source"], "method": method,
                "success_mean_pct": mean(success), "success_sd_pp": stdev(success),
                "return_mean": mean(returns), "return_sd": stdev(returns),
                **{key: sum(result[key] for result in results) for key in ("n", "success", "floor_failure", "timeout")},
            })
    write_csv(output / "summary.csv", summary)

    paired = []
    shifts = []
    for label in PROTOCOL["primary_contrasts"] + PROTOCOL["secondary_contrasts"]:
        new, ref = label.split("-")
        effects = {
            (cell, seed): fit[cell, new, seed]["success_pct"] - fit[cell, ref, seed]["success_pct"]
            for cell in CELLS for seed in SEEDS
        }
        for cell in CELLS:
            values = [effects[cell, seed] for seed in SEEDS]
            paired.append({
                "contrast": label, "cell": cell, "mean_pp": mean(values), "sd_pp": stdev(values),
                **{f"seed{seed}_pp": value for seed, value in zip(SEEDS, values)},
            })
        scene_shift, freeze_shift, interaction = [], [], []
        for seed in SEEDS:
            pp, ps, sp, ss = (effects[cell, seed] for cell in ("PP", "PS", "SP", "SS"))
            scene_shift.append(((sp - pp) + (ss - ps)) / 2)
            freeze_shift.append(((ps - pp) + (ss - sp)) / 2)
            interaction.append(ss - sp - ps + pp)
        for term, values in (
            ("scene_source_shift", scene_shift), ("freeze_source_shift", freeze_shift),
            ("scene_by_freeze_source_interaction", interaction),
        ):
            shifts.append({
                "contrast": label, "term": term, "mean_pp": mean(values), "sd_pp": stdev(values),
                **{f"seed{seed}_pp": value for seed, value in zip(SEEDS, values)},
            })
    write_csv(output / "paired_contrasts.csv", paired)
    write_csv(output / "source_shifts.csv", shifts)
    write_csv(output / "crossed_episodes_4000.csv", [
        {"cell": cell, "data_source": CELLS[cell]["source"], **row}
        for (cell, _method, _seed), rows in sorted(batches.items()) for row in rows
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--summarize-only", action="store_true")
    parser.add_argument("--preflight", action="store_true", help="Check old cells and hashes without launching")
    args = parser.parse_args()
    archive = args.archive.resolve()
    output = args.output.resolve()
    models, env, source = saved_models(archive)
    groups = {cell: validate_cell(archived_diagonal(archive, cell), cell) for cell in CELLS if cell not in HYBRIDS}
    print("Verified 20 policy/config hashes and 2,000 archived diagonal episodes.", flush=True)
    if args.preflight:
        return
    if not args.summarize_only:
        output.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(launch_job, output, models, env, source, cell, seed) for cell in HYBRIDS for seed in SEEDS]
            for future in futures:
                future.result()
    for cell in HYBRIDS:
        groups[cell] = validate_cell(read_hybrids(output, models, cell), cell)
    batches = {(cell, method, seed): rows for cell, data in groups.items() for (method, seed), rows in data.items()}
    audit = audit_freeze_schedules(archive, output, batches)
    summarize(output, batches)
    (output / "freeze_stream_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("Validated all four cells (4,000 episodes) and regenerated their summaries.", flush=True)


if __name__ == "__main__":
    main()
