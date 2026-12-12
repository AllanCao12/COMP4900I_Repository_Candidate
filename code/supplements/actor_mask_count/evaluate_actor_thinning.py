"""Evaluate audited A-thin checkpoints and summarize the paired original-policy contrasts."""

import argparse
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import mean, stdev
import sys

from train_actor_thinning import ARCHIVE, BATCH_FRAMES, PROTOCOL, PROTOCOL_PATH, ROOT, digest, expected_counts


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def audit_model(archive, training, seed):
    frames = PROTOCOL["training_frames"]
    search_root = training / f"seed_{seed}"
    checkpoints = list(search_root.glob(f"*/checkpoints/checkpoint_{frames}.pt"))
    if not checkpoints:
        checkpoints = list(search_root.glob(f"checkpoints/checkpoint_{frames}.pt"))
    checkpoint, = checkpoints
    folder = checkpoint.parent.parent
    marker = json.loads((folder / "actor_thinning.json").read_text(encoding="utf-8"))
    assert marker["control"] == "A_thin" and marker["source"] == "B"
    assert marker["training_seed"] == seed and marker["training_frames"] == frames
    assert marker["training_cpu_threads"] == PROTOCOL["training_cpu_threads"]
    assert marker["protocol_sha256"] == digest(PROTOCOL_PATH)
    assert marker["runner_sha256"] == digest(ROOT / "train_actor_thinning.py")
    assert marker["mask_source_sha256"] == digest(ROOT / "training_mask.py")
    assert marker["checkpoint_sha256"] == digest(checkpoint)
    assert marker["config_sha256"] == digest(folder / "config.pkl")
    counts = expected_counts(archive, seed)
    log = folder / "actor_mask_counts.csv"
    assert marker["counts_sha256"] == digest(log)
    recorded = read_rows(log)
    assert marker["batches_verified"] == len(recorded) == len(counts)
    assert marker["epochs_with_exact_mask_verified"] == len(counts) * PROTOCOL["ppo_epochs"]
    assert marker["excluded_actor_agent_steps"] == sum(counts)
    assert marker["retained_actor_agent_steps"] == frames * PROTOCOL["agent_count"] - sum(counts)
    assert marker["reference"] == PROTOCOL["references"][str(seed)]
    for i, row in enumerate(recorded):
        assert int(row["batch_index"]) == i and int(row["environment_steps"]) == (i + 1) * BATCH_FRAMES
        assert int(row["A_control_excluded"]) == int(row["original_B_excluded"]) == counts[i]
        assert int(row["A_control_retained"]) == BATCH_FRAMES * PROTOCOL["agent_count"] - counts[i]
    return checkpoint, marker


def expected_pairs(panel):
    offsets = PROTOCOL["panels"][panel]
    return {(3000000 + offsets["episode_seed_offset"] + i, 3500000 + offsets["freeze_seed_offset"] + i)
            for i in range(PROTOCOL["episodes_per_checkpoint_panel_rate"])}


def tail_source(archive, seed):
    folder = archive / "evidence" / "raw_evaluations" / "unified_original" / f"A{seed}"
    return json.loads((folder / "checkpoint_audit.json").read_text(encoding="utf-8"))["signature"]


def evaluate(archive, training, evaluation, seed):
    sys.path[:0] = [str(archive), str(archive / "code" / "unified" / "source")]
    import torch
    from robust_balance.evaluate import evaluate_checkpoints

    torch.set_num_threads(PROTOCOL["evaluation_cpu_threads"])
    checkpoint, audit = audit_model(archive, training, seed)
    for panel, offsets in PROTOCOL["panels"].items():
        output = evaluation / f"A{seed}" / panel
        if output.exists():
            validate_control(archive, output / "test", seed, panel, audit)
            continue
        result = evaluate_checkpoints(
            [checkpoint], output, episodes=PROTOCOL["episodes_per_checkpoint_panel_rate"],
            probabilities=PROTOCOL["test_probabilities"], split="test", device="cpu",
            episode_seed=offsets["episode_seed_offset"], freeze_seed=offsets["freeze_seed_offset"],
        )
        destination = Path(result["output_dir"])
        manifest = destination / "manifest.json"
        record = json.loads(manifest.read_text(encoding="utf-8"))
        record["actor_thinning"] = {key: audit[key] for key in (
            "control", "training_seed", "checkpoint_sha256", "config_sha256", "protocol_sha256", "counts_sha256"
        )}
        record["cpu_threads"] = torch.get_num_threads()
        manifest.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        validate_control(archive, destination, seed, panel, audit)
        print(f"A_thin seed {seed}, {panel}: verified {len(result['episodes'])} paired evaluations.", flush=True)


def validate_control(archive, directory, seed, panel, audit):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    stamp = manifest["actor_thinning"]
    assert stamp and all(audit[key] == value for key, value in stamp.items())
    assert manifest["status"] == "complete" and manifest["learning"] is False and manifest["split"] == "test"
    assert manifest["cpu_threads"] == PROTOCOL["evaluation_cpu_threads"]
    assert manifest["deterministic_action"] == "TanhNormal.deterministic_sample"
    assert manifest["probabilities"] == PROTOCOL["test_probabilities"] and manifest["freeze_duration_override"] is None
    assert manifest["episodes_per_condition"] == PROTOCOL["episodes_per_checkpoint_panel_rate"]
    assert {(r["episode_seed"], r["freeze_seed"]) for r in manifest["seeds"]} == expected_pairs(panel)
    policy, = manifest["policies"]
    assert policy["training_seed"] == seed and policy["method"] == "A" and policy["policy_type"] == "trained"
    assert policy["training_signature"] == tail_source(archive, seed)
    rows = read_rows(directory / "episodes.csv")
    assert len(rows) == manifest["completed_episodes"] == (
        PROTOCOL["episodes_per_checkpoint_panel_rate"] * len(PROTOCOL["test_probabilities"])
    )
    assert all(row["method"] == "A" and int(row["training_seed"]) == seed for row in rows)
    return rows


def build_cell(rows, method, seed, probability, pairs):
    cell = {}
    for row in rows:
        key = int(row["episode_seed"]), int(row["freeze_seed"])
        if row["method"] != method or int(row["training_seed"]) != seed or float(row["probability"]) != probability:
            continue
        if key not in pairs:
            continue
        assert key not in cell and row["outcome"] in ("success", "failure", "timeout")
        steps = int(row["steps"])
        assert 1 <= steps <= PROTOCOL["horizon"] and (row["outcome"] != "timeout" or steps == PROTOCOL["horizon"])
        assert math.isfinite(float(row["team_return"]))
        assert 0 <= int(row["frozen_steps"]) <= steps
        assert probability > 0 or int(row["frozen_steps"]) == 0
        cell[key] = row
    assert set(cell) == pairs
    return cell


def count(cell):
    outs = Counter(row["outcome"] for row in cell.values())
    return dict(success=outs["success"], floor_failure=outs["failure"], timeout=outs["timeout"],
                success_pct=100 * outs["success"] / len(cell),
                mean_return=mean(float(row["team_return"]) for row in cell.values()))


def paired_cells(first, second):
    gained = sum(first[key]["outcome"] == "success" and second[key]["outcome"] != "success" for key in first)
    lost = sum(first[key]["outcome"] != "success" and second[key]["outcome"] == "success" for key in first)
    return dict(n=len(first), new_successes=gained, missed_successes=lost,
                difference_pp=100 * (gained - lost) / len(first),
                return_difference=mean(float(first[key]["team_return"]) - float(second[key]["team_return"])
                                       for key in first))


def event_sequences(folder, method, seed, p, cell):
    events = defaultdict(list)
    for row in read_rows(folder / "recoveries.csv"):
        key = int(row["episode_seed"]), int(row["freeze_seed"])
        if row["method"] == method and int(row["training_seed"]) == seed and float(row["probability"]) == p:
            if key in cell:
                events[key].append((int(row["start_step"]), int(row["agent"])))
    duration = PROTOCOL["freeze_duration"]
    for key, row in cell.items():
        outcome_step = int(row["steps"])
        sequence = events[key]
        sequence.sort()
        assert all(1 <= step <= outcome_step and 0 <= agent < PROTOCOL["agent_count"] for step, agent in sequence)
        assert all(nxt[0] - current[0] >= duration for current, nxt in zip(sequence, sequence[1:]))
        if p == 0:
            assert not sequence
        assert sum(min(duration, outcome_step - step + 1) for step, _ in sequence) == int(row["frozen_steps"])
    return events


def verify_event_prefixes(data, evaluation, panel, seed, rate, cells):
    if panel == "primary_first50":
        folders = {m: data / "raw_evaluations" / "unified_original" / f"{m}{seed}" / "test" for m in "AB"}
    else:
        folders = {m: data / "scene_followup" / "results" / f"seed_{seed}" / "test" for m in "AB"}
    folders["A_thin"] = evaluation / f"A{seed}" / panel / "test"
    sequences = {name: event_sequences(folder, "A" if name == "A_thin" else name, seed, rate, cells[name])
                 for name, folder in folders.items()}
    for case in cells["A"]:
        for name in ("B", "A_thin"):
            end = min(int(cells[name][case]["steps"]), int(cells["A"][case]["steps"]))
            assert [event for event in sequences[name][case] if event[0] <= end] == [
                event for event in sequences["A"][case] if event[0] <= end
            ], (panel, seed, rate, case, name)
    return len(cells["A"]) * 2, sum(len(sequences["A_thin"][key]) for key in cells["A_thin"])


def summarize(archive, training, evaluation, output):
    data = archive / "evidence"
    seeds = PROTOCOL["training_seeds"]
    originals = {"primary_first50": read_rows(data / "seed_extension" / "controlled_episodes_8000.csv"),
                 "second": [row for seed in seeds for row in read_rows(
                     data / "scene_followup" / "results" / f"seed_{seed}" / "test" / "episodes.csv"
                 )]}
    trained = {seed: audit_model(archive, training, seed)[1] for seed in seeds}
    per_seed, paired, summary, aggregate = [], [], [], []
    prefix_checks = 0
    control_event_count = 0
    for panel, original_rows in originals.items():
        pairs = expected_pairs(panel)
        thin = {seed: validate_control(archive, evaluation / f"A{seed}" / panel / "test",
                                       seed, panel, trained[seed]) for seed in seeds}
        for rate in PROTOCOL["test_probabilities"]:
            score_rows, diff_rows = [], []
            for seed in seeds:
                cells = {method: build_cell(original_rows, method, seed, rate, pairs) for method in "AB"}
                cells["A_thin"] = build_cell(thin[seed], "A", seed, rate, pairs)
                checked, events = verify_event_prefixes(data, evaluation, panel, seed, rate, cells)
                prefix_checks += checked
                control_event_count += events
                common = dict(panel=panel, probability=rate, training_seed=seed)
                score_rows.extend(dict(**common, variant=name, n=len(cell), **count(cell))
                                  for name, cell in cells.items())
                for first, second in (("A_thin", "A"), ("B", "A_thin"), ("B", "A")):
                    diff_rows.append(dict(**common, contrast=f"{first}-{second}",
                                          **paired_cells(cells[first], cells[second])))
            per_seed.extend(score_rows)
            paired.extend(diff_rows)
            for name in ("A", "A_thin", "B"):
                group = [row for row in score_rows if row["variant"] == name]
                rates = [row["success_pct"] for row in group]
                aggregate.append(dict(panel=panel, probability=rate, variant=name, seeds=len(group),
                                      success_mean_pct=mean(rates), success_sd_pp=stdev(rates),
                                      return_mean=mean(row["mean_return"] for row in group),
                                      **{key: sum(row[key] for row in group)
                                         for key in ("n", "success", "floor_failure", "timeout")}))
            for label in ("A_thin-A", "B-A_thin", "B-A"):
                group = [row for row in diff_rows if row["contrast"] == label]
                differences = [row["difference_pp"] for row in group]
                assert len(group) == len(seeds)
                summary.append(dict(panel=panel, probability=rate, contrast=label, seeds=len(seeds),
                                    success_diff_mean_pp=mean(differences), success_diff_sd_pp=stdev(differences),
                                    return_diff_mean=mean(row["return_difference"] for row in group),
                                    **{f"seed_{row['training_seed']}_pp": row["difference_pp"] for row in group}))
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "per_seed.csv", per_seed)
    write_rows(output / "per_panel.csv", aggregate)
    write_rows(output / "paired_per_seed.csv", paired)
    write_rows(output / "paired_contrasts.csv", summary)
    verified = sum(row["n"] for row in per_seed if row["variant"] == "A_thin")
    audit = dict(control_episodes=verified, matched_freeze_prefix_comparisons=prefix_checks,
                 control_freeze_events=control_event_count, protocol_sha256=digest(PROTOCOL_PATH))
    (output / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {verified} control episodes and {prefix_checks} paired freeze prefixes.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--training", type=Path, required=True)
    parser.add_argument("--evaluation", type=Path, required=True)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--seed", type=int, choices=PROTOCOL["training_seeds"])
    args = parser.parse_args()
    archive, training, evaluation = args.archive.resolve(), args.training.resolve(), args.evaluation.resolve()
    if args.summary is None:
        seeds = PROTOCOL["training_seeds"] if args.seed is None else [args.seed]
        for seed in seeds:
            evaluate(archive, training, evaluation, seed)
    else:
        summarize(archive, training, evaluation, args.summary.resolve())


if __name__ == "__main__":
    main()
