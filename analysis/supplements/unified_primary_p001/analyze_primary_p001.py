"""Audit and summarize a locked 1% freeze evaluation of the unified checkpoints."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from itertools import product
import json
import math
from pathlib import Path, PureWindowsPath
from statistics import mean, stdev

from run_primary_p001 import resolve_locked_archive_path


OUTCOMES = ("success", "failure", "timeout")
CONTRASTS = (("B", "A"), ("D", "C"))
FROZEN_RNG_SCHEME = "sha256-run-row-domain-v1"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_rows(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def locked_pairs(protocol):
    scene = 3_000_000 + protocol["episode_seed_offset"]
    freeze = 3_500_000 + protocol["freeze_seed_offset"]
    return {(scene + i, freeze + i): i for i in range(protocol["episodes_per_checkpoint_rate"])}


def archive_reference(archive, protocol, pairs):
    for name, digest in protocol["archive_hashes"].items():
        require(sha256(resolve_locked_archive_path(archive, name)) == digest,
                f"Locked archive hash mismatch: {name}")
    archive_evidence = archive / "evidence"
    archived_source = archive / "code" / "unified"
    training_locked = read_json(archive_evidence / "seed_extension" / "protocol.json")
    for name, digest in training_locked["hashes"].items():
        require(sha256(archived_source / name) == digest, f"Archived unified source hash mismatch: {name}")

    index = {(row["experiment"], row["model"]): row for row in read_rows(archive / "model_index.csv")}
    references = {}
    selected = []
    for method, seed in product(protocol["methods"], protocol["training_seeds"]):
        model = f"{method}{seed}"
        entry = index["unified", model]
        require((entry["method"], int(entry["training_seed"]), int(entry["frames"])) ==
                (method, seed, protocol["frames"]), f"{model}: mismatch in model index")
        checkpoint = (archive / entry["checkpoint"]).resolve()
        config = (archive / entry["config"]).resolve()
        require(checkpoint.is_relative_to(archive / "models") and config == checkpoint.parent.parent / "config.pkl",
                f"{model}: unexpected model path")
        require(sha256(checkpoint) == entry["sha256"], f"{model}: archive checkpoint digest mismatch")
        require(sha256(config) == entry["config_sha256"], f"{model}: archive config digest mismatch")
        group = "unified_original" if seed < 3 else "unified_extension"
        original = read_json(archive_evidence / "raw_evaluations" / group / model / "test" / "manifest.json")
        archive_pairs = [(row["episode_seed"], row["freeze_seed"]) for row in original["seeds"]]
        require(archive_pairs == list(pairs), f"{model}: locked draws differ from the original scene panel")
        policy, = original["policies"]
        signature = policy["training_signature"]
        expected = (method, seed, "trained", protocol["frames"], protocol["horizon"], protocol["freeze_duration"])
        observed = (policy["method"], policy["training_seed"], policy["policy_type"], signature["frames"],
                    signature["max_steps"], signature["freeze_duration"])
        require(observed == expected, f"{model}: inconsistent archived model metadata")
        references[method, seed] = (checkpoint, signature, original["support_settings"])
        selected.append(entry)
    return references, selected


def check_run_plan(results, protocol_path, expected_models):
    path = results / "run_plan.json"
    if not path.is_file():
        return False
    plan = read_json(path)
    require(plan["protocol_sha256"] == sha256(protocol_path), "Run plan protocol digest mismatch")
    require(plan["models"] == expected_models, "Run plan model index or checkpoint digests differ from archive")
    return True


def scenario_key(row):
    return int(row["episode_seed"]), int(row["freeze_seed"])


def verify_identity(row, method, seed, probability, pairs, label):
    case = scenario_key(row)
    require(case in pairs, f"{label}: off-panel scenario {case}")
    observed = (row["method"], int(row["training_seed"]), float(row["probability"]), int(row["episode"]))
    require(observed == (method, seed, probability, pairs[case]), f"{label}: incorrect row identity {case}")
    return case


def inspect_recovery_events(episodes, events, duration, agents, persistence, label):
    streams = {}
    event_status = Counter()
    for case, row in episodes.items():
        case_label = f"{label} {case}"
        end = int(row["steps"])
        rows = sorted(events.get(case, ()), key=lambda e: int(e["start_step"]))
        starts = [(int(event["start_step"]), int(event["agent"])) for event in rows]
        require(all(1 <= step <= end and 0 <= agent < agents for step, agent in starts),
                f"{case_label}: event outside episode")
        require(all(b - a >= duration for (a, _), (b, _) in zip(starts, starts[1:])),
                f"{case_label}: overlapping freeze starts")
        frozen = sum(min(duration, end - start + 1) for start, _ in starts)
        require(frozen == int(row["frozen_steps"]), f"{case_label}: frozen steps do not reconcile")
        for i, event in enumerate(rows):
            release = starts[i][0] + duration
            next_start = starts[i + 1][0] if i + 1 < len(starts) else None
            resume = int(event["resume_step"]) if event["resume_step"] else None
            recovered = int(event["recovered_step"]) if event["recovered_step"] else None
            latency = int(event["recovery_steps"]) if event["recovery_steps"] else None
            status = event["status"]
            require(event["support_lost_during_freeze"] in ("True", "False"), f"{case_label}: invalid support flag")
            require(resume == release if resume is not None else
                    end < release or (status == "new_freeze" and next_start == release),
                    f"{case_label}: incorrect freeze release metadata")
            if status == "recovered":
                require(resume is not None and recovered is not None and recovered < end and
                        (next_start is None or recovered < next_start) and
                        latency == recovered - resume + 1 and latency >= persistence and not event["terminal_outcome"],
                        f"{case_label}: invalid support re-confirmation")
            else:
                require(recovered is None and latency is None, f"{case_label}: unexpected recovery values")
                if status == "new_freeze":
                    require(next_start is not None and not event["terminal_outcome"],
                            f"{case_label}: freeze censor without successor")
                else:
                    expected = "failure" if row["outcome"] == "failure" else "episode_end"
                    require(status == expected and next_start is None and event["terminal_outcome"] == row["outcome"],
                            f"{case_label}: inconsistent terminal event status")
            event_status[status] += 1
        streams[case] = starts
    return streams, event_status


def inspect_run(results, protocol, pairs, reference, method, seed):
    label = f"{method}{seed}"
    checkpoint, signature, support = reference
    directory = results / label / protocol["split"]
    manifest = read_json(directory / "manifest.json")
    probability = protocol["probability"]
    manifest_fields = {
        "status": "complete",
        "split": protocol["split"],
        "episodes_per_condition": len(pairs),
        "completed_episodes": len(pairs),
        "probabilities": [probability],
        "seeds": [{"episode_seed": scene, "freeze_seed": freeze} for scene, freeze in pairs],
        "evaluation_freeze_rng_scheme": FROZEN_RNG_SCHEME,
        "deterministic_action": "TanhNormal.deterministic_sample",
        "learning": False,
        "freeze_duration_override": None,
        "support_settings": support,
    }
    for field, expected in manifest_fields.items():
        require(manifest[field] == expected, f"{label}: unexpected manifest field {field}")
    policy, = manifest["policies"]
    require((policy["method"], policy["training_seed"], policy["policy_type"]) == (method, seed, "trained"),
            f"{label}: unexpected policy identity")
    require(PureWindowsPath(policy["checkpoint"]).name == checkpoint.name, f"{label}: unexpected checkpoint name")
    require(policy["training_signature"] == signature, f"{label}: checkpoint training signature differs from archive")

    episodes = {}
    for row in read_rows(directory / "episodes.csv"):
        case = verify_identity(row, method, seed, probability, pairs, label)
        require(case not in episodes, f"{label}: duplicate scenario {case}")
        outcome, steps, frozen = row["outcome"], int(row["steps"]), int(row["frozen_steps"])
        require(outcome in OUTCOMES and 1 <= steps <= protocol["horizon"], f"{label}: invalid outcome {case}")
        require(outcome != "timeout" or steps == protocol["horizon"], f"{label}: premature timeout {case}")
        require(0 <= frozen <= steps and math.isclose(frozen / steps, float(row["frozen_fraction"]), abs_tol=1e-7),
                f"{label}: invalid exposure {case}")
        require(math.isfinite(float(row["team_return"])), f"{label}: non-finite team return {case}")
        episodes[case] = row
    require(episodes.keys() == pairs.keys(), f"{label}: missing scenario rows")
    events = defaultdict(list)
    for row in read_rows(directory / "recoveries.csv"):
        case = verify_identity(row, method, seed, probability, pairs, label)
        events[case].append(row)
    return (episodes, *inspect_recovery_events(episodes, events, protocol["freeze_duration"],
                                               signature["n_agents"], signature["support_persistence"], label))


def check_stream_prefixes(by_model, streams, pairs):
    comparisons = 0
    for case in pairs:
        longest = max(by_model, key=lambda model: int(by_model[model][case]["steps"]))
        reference = streams[longest][case]
        for model, episodes in by_model.items():
            end = int(episodes[case]["steps"])
            if model != longest:
                expected = [(start, agent) for start, agent in reference if start <= end]
                require(streams[model][case] == expected, f"{model} {case}: different freeze stream prefix")
                comparisons += 1
    return comparisons


def per_seed_rows(by_model, probability):
    rows = []
    for (method, seed), episodes in by_model.items():
        counts = Counter(row["outcome"] for row in episodes.values())
        rows.append(dict(method=method, training_seed=seed, probability=probability, episodes=len(episodes),
                         success=counts["success"], floor_failure=counts["failure"], timeout=counts["timeout"],
                         success_pct=100 * counts["success"] / len(episodes),
                         mean_return=mean(float(row["team_return"]) for row in episodes.values()),
                         mean_frozen_fraction=mean(float(row["frozen_fraction"]) for row in episodes.values())))
    return rows


def summary_rows(per_seed, protocol):
    rows = []
    for method in protocol["methods"]:
        run = [row for row in per_seed if row["method"] == method]
        row = dict(method=method, probability=protocol["probability"], training_seeds=len(run))
        row.update({name: sum(r[name] for r in run) for name in ("episodes", "success", "floor_failure", "timeout")})
        for source, label in (("success_pct", "success_pct"), ("mean_return", "return"),
                              ("mean_frozen_fraction", "frozen_fraction")):
            scores = [r[source] for r in run]
            row[f"{label}_mean"] = mean(scores)
            row[f"{label}_sample_sd"] = stdev(scores)
        rows.append(row)
    return rows


def contrast_rows(protocol, by_model, pairs):
    rows = []
    for first, second in CONTRASTS:
        seed_deltas = []
        for seed in protocol["training_seeds"]:
            new, old = by_model[first, seed], by_model[second, seed]
            outcomes = [(new[case]["outcome"] == "success", old[case]["outcome"] == "success") for case in pairs]
            gained = sum(a and not b for a, b in outcomes)
            lost = sum(b and not a for a, b in outcomes)
            seed_deltas.append(dict(training_seed=seed, paired_episodes=len(pairs),
                                    gained_successes=gained, lost_successes=lost,
                                    success_diff_pp=100 * (gained - lost) / len(pairs),
                                    mean_return_diff=mean(float(new[case]["team_return"]) -
                                                          float(old[case]["team_return"]) for case in pairs)))
        summary = dict(training_seed="all", **{name: sum(row[name] for row in seed_deltas)
                       for name in ("paired_episodes", "gained_successes", "lost_successes")},
                       **{name: mean(row[name] for row in seed_deltas)
                          for name in ("success_diff_pp", "mean_return_diff")})
        rows.extend(dict(probability=protocol["probability"], contrast=f"{first}-{second}", **row)
                    for row in (*seed_deltas, summary))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper_archive", type=Path)
    parser.add_argument("results", type=Path, help="Directory containing A0-D4 raw run folders")
    parser.add_argument("output", type=Path, help="New directory for audit and summary CSVs")
    parser.add_argument("--protocol", type=Path, default=Path(__file__).with_name("protocol.json"))
    args = parser.parse_args()
    archive, results, output = args.paper_archive.resolve(), args.results.resolve(), args.output.resolve()
    require(not output.exists(), f"Output directory already exists: {output}")
    require(not output.is_relative_to(archive) and not output.is_relative_to(results),
            "Use an analysis output directory outside both input directories")
    protocol = read_json(args.protocol)
    pairs = locked_pairs(protocol)
    references, model_rows = archive_reference(archive, protocol, pairs)
    run_plan_verified = check_run_plan(results, args.protocol, model_rows)
    by_model, streams = {}, {}
    statuses = Counter()
    for (method, seed), reference in references.items():
        episodes, stream, event_status = inspect_run(results, protocol, pairs, reference, method, seed)
        by_model[method, seed] = episodes
        streams[method, seed] = stream
        statuses.update(event_status)
    comparisons = check_stream_prefixes(by_model, streams, pairs)
    per_seed = per_seed_rows(by_model, protocol["probability"])
    summary = summary_rows(per_seed, protocol)
    contrasts = contrast_rows(protocol, by_model, pairs)
    audit = dict(models=len(by_model), unique_scene_freeze_pairs=len(pairs),
                 probability=protocol["probability"], episodes=sum(row["episodes"] for row in per_seed),
                 freeze_events=sum(statuses.values()), recovery_statuses=dict(statuses),
                 freeze_start_agent_prefix_comparisons=comparisons,
                 run_plan_verified=run_plan_verified,
                 protocol_sha256=sha256(args.protocol))

    output.mkdir(parents=True, exist_ok=False)
    write_rows(output / "per_seed.csv", per_seed)
    write_rows(output / "summary.csv", summary)
    write_rows(output / "paired_contrasts.csv", contrasts)
    with (output / "audit.json").open("x", encoding="utf-8") as stream:
        json.dump(audit, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(audit, allow_nan=False))


if __name__ == "__main__":
    main()
