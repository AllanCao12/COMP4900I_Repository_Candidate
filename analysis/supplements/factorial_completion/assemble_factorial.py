"""Assemble the seven-seed factorial and matched-input endpoints, then audit the pairing."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev
import sys


ROOT = Path(__file__).resolve().parent
PROTOCOL = json.loads((ROOT / "protocol.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT.parent / "uncertainty_audit"))
from analyze_uncertainty import Analysis, make_grid, number, read_csv, write_csv
import numpy as np


METHODS = ("A", "B", "C", "D")
CONTROLS = ("CN", "DN")
VARIANTS = METHODS + CONTROLS
REAL_METHOD = {"CN": "C", "DN": "D"}
SEEDS = tuple(range(7))
ORIGINAL = SEEDS[:5]
ADDED = tuple(PROTOCOL["training_seeds"])
ENDPOINTS = tuple(PROTOCOL["test_probabilities"])
OLD_PROBABILITIES = (0.0, 0.05, 0.10, 0.20)
HORIZON = 450
FIXED_DURATION = 5
METRICS = ("success", "floor", "timeout", "native_return")
PAIRED_CONTRASTS = {
    "factorial": {
        "B-A": {"A": -1, "B": 1}, "D-C": {"C": -1, "D": 1},
        "(D-C)-(B-A)": {"A": 1, "B": -1, "C": -1, "D": 1},
        "C-A": {"A": -1, "C": 1}, "D-B": {"B": -1, "D": 1},
    },
    "matched_input": {
        "C-CN": {"C": 1, "CN": -1}, "D-DN": {"D": 1, "DN": -1},
        "(D-DN)-(C-CN)": {"C": -1, "CN": 1, "D": 1, "DN": -1},
    },
}


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def scene_and_freeze(row):
    return int(row["episode_seed"]), int(row["freeze_seed"])


def cases_for(panel):
    definition = PROTOCOL["fresh_panel"] if panel == "fresh" else PROTOCOL["panels"][panel]
    return tuple(
        (3_000_000 + definition["episode_seed_offset"] + i, 3_500_000 + definition["freeze_seed_offset"] + i)
        for i in range(definition["cases"])
    )


def observed_key(row):
    return row["method"], int(row["training_seed"]), float(row["probability"]), scene_and_freeze(row)


def role_keys(variants, seeds):
    return {(REAL_METHOD.get(v, v), s): v for v in variants for s in seeds}


def checkpoint_inventory(archive):
    supplement = archive / "experiment_supplement"
    index = {(r["method"], int(r["training_seed"])): r for r in read_csv(archive / "model_index.csv")
             if r["experiment"] == "unified"}
    result = {}
    budget = PROTOCOL["training_frames"]
    for variant in VARIANTS:
        for seed in SEEDS:
            tag = f"{variant}{seed}"
            if seed in ORIGINAL and variant in METHODS:
                entry = index[variant, seed]
                checkpoint, config = archive / entry["checkpoint"], archive / entry["config"]
                note = dict(checkpoint_sha256=entry["sha256"], config_sha256=entry["config_sha256"])
            else:
                if seed in ORIGINAL:
                    model = supplement / "capacity_control/models" / f"{REAL_METHOD[variant]}{seed}"
                    note_path = model / "observation_control.json"
                elif variant in ("C", "CN"):
                    model = supplement / "factorial_completion/models" / tag
                    note_path = model / "checkpoint_audit.json"
                else:
                    source = supplement / "independent_replication"
                    old_tag = f"N{seed}" if variant == "DN" else tag
                    model = source / "models" / old_tag
                    note_path = source / "evaluation" / old_tag / "provenance.json"
                checkpoint, config = model / "checkpoints" / f"checkpoint_{budget}.pt", model / "config.pkl"
                note = load_json(note_path)
            if not checkpoint.resolve().is_relative_to(archive) or not config.resolve().is_relative_to(archive):
                raise ValueError(f"Checkpoint path leaves the archive: {variant}, seed {seed}")
            actual = dict(checkpoint_sha256=sha256(checkpoint), config_sha256=sha256(config))
            if any(actual[k] != note[k] for k in actual):
                raise ValueError(f"Checkpoint or config hash changed for {variant}, seed {seed}")
            result[variant, seed] = {
                "checkpoint": checkpoint.relative_to(archive).as_posix(),
                "config": config.relative_to(archive).as_posix(), **actual,
            }
    if len({r["checkpoint_sha256"] for r in result.values()}) != 42:
        raise ValueError("The 42 expected policy variants must have distinct checkpoint hashes")
    return result


@dataclass
class Assembly:
    archive: Path
    episodes: dict = field(default_factory=dict)
    event_prefixes: dict = field(default_factory=lambda: defaultdict(list))
    counts: Counter = field(default_factory=Counter)
    manifests: dict = field(default_factory=dict)
    models: dict = field(default_factory=dict)

    def add(self, folder, panel, roles, source, *, first=0, stop=None, rates=ENDPOINTS, keep=None):
        all_cases = cases_for(panel)
        subset = all_cases[first:stop]
        manifest_path = folder / "manifest.json"
        manifest = load_json(manifest_path)
        manifest_key = manifest_path.relative_to(self.archive).as_posix()
        if manifest_key in self.manifests:
            raise ValueError(f"Attempted to import the same run twice: {folder}")
        saved_roles = Counter((r["method"], r["training_seed"]) for r in manifest["policies"])
        pairs_in_order = tuple(scene_and_freeze(row) for row in manifest["seeds"])
        expected_total = len(roles) * len(rates) * len(subset)
        if (
            manifest["status"] != "complete" or manifest["learning"] is not False or manifest["split"] != "test"
            or manifest["evaluation_freeze_rng_scheme"] != "sha256-run-row-domain-v1"
            or manifest["deterministic_action"] != "TanhNormal.deterministic_sample"
            or tuple(manifest["probabilities"]) != rates
            or pairs_in_order != subset or saved_roles != Counter(roles.keys())
            or manifest["episodes_per_condition"] != len(subset)
            or manifest["completed_episodes"] != expected_total
            or manifest["freeze_duration_override"] not in (None, FIXED_DURATION)
        ):
            raise ValueError(f"Manifest does not match the planned cell: {folder}")
        for policy in manifest["policies"]:
            signature = policy["training_signature"]
            if (
                policy["policy_type"] != "trained" or signature["frames"] != PROTOCOL["training_frames"]
                or signature["max_steps"] != HORIZON or signature["freeze_duration"] != FIXED_DURATION
            ):
                raise ValueError(f"Unexpected training signature: {folder}")
        path = folder / "episodes.csv"
        eps = read_csv(path)
        keyed = {observed_key(r): r for r in eps}
        expected = {(method, seed, rate, case) for method, seed in roles for rate in rates for case in subset}
        if len(keyed) != len(eps) or keyed.keys() != expected:
            raise ValueError(f"Episode IDs differ from the prespecified grid: {folder}")
        recoveries_path = folder / "recoveries.csv"
        recoveries = defaultdict(list)
        indices = {pair: i for i, pair in enumerate(subset)}
        for event in read_csv(recoveries_path):
            k = observed_key(event)
            if k not in keyed or int(event["episode"]) != indices[k[-1]]:
                raise ValueError(f"Freeze event without a valid episode: {folder}, {k}")
            recoveries[k].append((int(event["start_step"]), int(event["agent"])))

        for k, row in keyed.items():
            method, train_seed, rate, (scene, fseed) = k
            variant = roles[method, train_seed]
            index = indices[k[-1]]
            outcome, steps = row["outcome"], int(row["steps"])
            frozen, fraction = int(row["frozen_steps"]), float(row["frozen_fraction"])
            events = sorted(recoveries[k])
            if (
                int(row["episode"]) != index or outcome not in ("success", "failure", "timeout")
                or not 1 <= steps <= HORIZON or (outcome == "timeout" and steps != HORIZON)
                or not 0 <= frozen <= steps
                or not math.isclose(frozen / steps, fraction, rel_tol=0, abs_tol=1e-7)
                or (not rate and events)
                or any(not 1 <= i <= steps or not 0 <= who < 3 for i, who in events)
                or any(after[0]-before[0] < FIXED_DURATION for before, after in zip(events, events[1:]))
                or sum(min(FIXED_DURATION, steps-i+1) for i, _ in events) != frozen
                or not math.isfinite(float(row["team_return"]))
            ):
                raise ValueError(f"Invalid rollout or event log: {folder}, {k}")
            if keep is not None and rate not in keep:
                continue
            target = panel, variant, train_seed, rate, scene, fseed
            if target in self.episodes:
                raise ValueError(f"Overlapping raw blocks for {target}")
            self.episodes[target] = {
                "panel": panel, "variant": variant, "case_index": first+index, "source": source,
                "source_table": path.relative_to(self.archive).as_posix(), **row,
            }
            self.counts[source] += 1
            self.event_prefixes[panel, rate, scene, fseed].append((steps, events, target))
        self.manifests[manifest_key] = {
            "manifest_sha256": sha256(manifest_path), "episode_sha256": sha256(path),
            "recoveries_sha256": sha256(recoveries_path), "source": source, "raw_episodes": expected_total,
        }
        if source.startswith("new_") or source == "fresh_panel":
            self.verify_new_provenance(folder, roles, self.manifests[manifest_key])

    def verify_new_provenance(self, folder, roles, hashes):
        (_, seed), variant = next(iter(roles.items()))
        if len(roles) != 1:
            raise ValueError(f"Expected one model per new rollout file: {folder}")
        path = folder.parent / "provenance.json"
        record = load_json(path)
        if (record["variant"], record["seed"], record["panel"]) != (variant, seed, folder.parent.name):
            raise ValueError(f"Wrong new rollout provenance: {path}")
        expected_input = ("parameter_matched_native_derived_ball_beam" if variant in CONTROLS
                          else "real_teammate" if variant in ("C", "D") else "native")
        if record["input"] != expected_input or record["threads"] != PROTOCOL["evaluation_cpu_threads"]:
            raise ValueError(f"Unexpected observation input or runtime: {path}")
        model = self.models[variant, seed]
        if any(record[k] != value for k, value in model.items()):
            raise ValueError(f"New rollout provenance references another checkpoint: {path}")
        files = {
            "protocol_sha256": ROOT / "protocol.json",
            "driver_sha256": ROOT / "evaluate_completion.py",
            "evaluator_sha256": self.archive / "code/unified/source/robust_balance/evaluate.py",
            "control_source_sha256": ROOT / "control.py",
        }
        if any(record[k] != sha256(file) for k, file in files.items()):
            raise ValueError(f"Protocol or evaluator hash changed: {path}")
        raw = dict(zip(("manifest.json", "episodes.csv", "recoveries.csv"),
                       (hashes["manifest_sha256"], hashes["episode_sha256"], hashes["recoveries_sha256"])))
        if record["raw_sha256"] != raw:
            raise ValueError(f"New evaluator output changed after recording: {path}")
        hashes["new_run_provenance_sha256"] = sha256(path)

    def verify_completeness(self):
        expected = set()
        for panel in ("primary", "second", "fresh"):
            for variant in VARIANTS:
                pairs = cases_for(panel)
                if panel == "primary" and variant in CONTROLS:
                    pairs = pairs[:50]
                rates = tuple(PROTOCOL["fresh_panel"]["probabilities"]) if panel == "fresh" else ENDPOINTS
                expected.update((panel, variant, s, p, scene, fseed)
                                for s in SEEDS for p in rates for scene, fseed in pairs)
        if expected != set(self.episodes):
            raise ValueError(f"Assembled case keys differ: missing {len(expected-set(self.episodes))}, "
                             f"extra {len(set(self.episodes)-expected)}")
        if len(self.episodes) != 12460:
            raise ValueError("Unexpected total episode count")
        verified_events = 0
        for group, cases in self.event_prefixes.items():
            _, canonical, _ = max(cases, key=lambda c: c[0])
            for steps, events, target in cases:
                if events != [e for e in canonical if e[0] <= steps]:
                    raise ValueError(f"Different freeze schedules for shared RNG stream: {group}, {target}")
                verified_events += len(events)
        all_cases = [set(cases_for(panel)) for panel in ("primary", "second", "fresh")]
        for i, one in enumerate(all_cases):
            for two in all_cases[i+1:]:
                if any({p[k] for p in one} & {p[k] for p in two} for k in (0, 1)):
                    raise ValueError("Archived and fresh seed ranges overlap")
        return verified_events


def load_archived(archive):
    base = archive / "evidence"
    supplement = archive / "experiment_supplement"
    old_controls = supplement / "capacity_control/evaluations"
    old_replica = supplement / "independent_replication/evaluation"
    data = Assembly(archive)

    for s in ORIGINAL:
        original = "unified_original" if s < 3 else "unified_extension"
        for m in METHODS:
            leaf = base / "raw_evaluations" / original / f"{m}{s}" / "test"
            data.add(leaf, "primary", role_keys((m,), (s,)), "original_unified",
                     rates=OLD_PROBABILITIES, keep=ENDPOINTS)
        data.add(base / "scene_followup/results" / f"seed_{s}" / "test", "second",
                 role_keys(METHODS, (s,)), "original_unified")
        for control in CONTROLS:
            m = REAL_METHOD[control]
            for panel, subdir in (("primary", "primary_first50"), ("second", "second")):
                data.add(old_controls / f"{m}{s}" / subdir / "test", panel,
                         role_keys((control,), (s,)), "original_input_control", stop=50)

    for s in ADDED:
        for m in ("A", "B", "D", "DN"):
            old_name = "N" if m == "DN" else m
            primary_end = 100 if m in ("A", "B") else 50
            data.add(old_replica / f"{old_name}{s}/primary_first50/test", "primary",
                     role_keys((m,), (s,)), "targeted_replication", stop=primary_end)
            data.add(old_replica / f"{old_name}{s}/second/test", "second",
                     role_keys((m,), (s,)), "targeted_replication")

    reference = [row for row in read_csv(base / "seed_extension/controlled_episodes_8000.csv")
                 if float(row["probability"]) in ENDPOINTS]
    archived_table = {observed_key(r): r for r in reference}
    raw_primary = {observed_key(r): r for r in data.episodes.values()
                   if r["panel"] == "primary" and r["source"] == "original_unified"}
    if (
        len(reference) != 4000 or archived_table.keys() != raw_primary.keys()
        or any(r != {col: raw_primary[k][col] for col in r} for k, r in archived_table.items())
    ):
        raise ValueError("Archived unified raw files differ from the published primary episode table")
    return data


def assemble(archive, new_root):
    data = load_archived(archive)
    data.models = checkpoint_inventory(archive)
    layout_audit_path = new_root / "fresh_layout_audit.json"
    layout_audit = load_json(layout_audit_path)
    scenes, streams = tuple(zip(*cases_for("fresh")))
    expected_layout = dict(unique_scene_seeds=len(set(scenes)), unique_freeze_seeds=len(set(streams)),
                           scene_seed_range=[min(scenes), max(scenes)], freeze_seed_range=[min(streams), max(streams)],
                           protocol_sha256=sha256(ROOT / "protocol.json"))
    if (
        any(layout_audit[k] != value for k, value in expected_layout.items())
        or layout_audit["archive_prior_case_tables_checked"] < 1
    ):
        raise ValueError("Fresh layout audit disagrees with the locked protocol")
    for s in ADDED:
        for m in ("C", "CN"):
            name = "primary" if m == "C" else "primary_first50"
            stop = 100 if m == "C" else 50
            data.add(new_root / f"{m}{s}" / name / "test", "primary",
                     role_keys((m,), (s,)), "new_c_input_and_factorial", stop=stop)
            data.add(new_root / f"{m}{s}/second/test", "second",
                     role_keys((m,), (s,)), "new_c_input_and_factorial")
        data.add(new_root / f"D{s}/primary_suffix50/test", "primary", role_keys(("D",), (s,)),
                 "new_d_primary_suffix", first=50)

    for variant in VARIANTS:
        for s in SEEDS:
            data.add(new_root / f"{variant}{s}/fresh/test", "fresh", role_keys((variant,), (s,)),
                     "fresh_panel", rates=tuple(PROTOCOL["fresh_panel"]["probabilities"]))

    events = data.verify_completeness()
    if data.counts != {
        "original_unified": 6000, "original_input_control": 2000, "targeted_replication": 2000,
        "new_c_input_and_factorial": 1000, "new_d_primary_suffix": 200, "fresh_panel": 1260,
    }:
        raise ValueError(f"Unexpected source composition: {data.counts}")
    return data, events, dict(**layout_audit, audit_sha256=sha256(layout_audit_path))


def metric_value(row, metric):
    if metric == "native_return":
        return float(row["team_return"])
    return float(row["outcome"] == ("failure" if metric == "floor" else metric))


def selected_rows(episodes, design, panel, rate):
    variants = METHODS if design == "factorial" else ("C", "D", "CN", "DN")
    maximum = 50 if design == "matched_input" and panel == "primary" else len(cases_for(panel))
    selected = [
        row for row in episodes if row["panel"] == panel and row["variant"] in variants
        and float(row["probability"]) == rate and row["case_index"] < maximum
    ]
    if len(selected) != len(SEEDS) * len(variants) * maximum:
        raise ValueError(f"Unexpected paired selection in {design}, {panel}, {rate}")
    return variants, maximum, selected


def absolutes(episodes, designs):
    detailed, pooled = [], []
    for design, panel, rate in designs:
        variants, n, selected = selected_rows(episodes, design, panel, rate)
        for variant in variants:
            label = dict(design=design, panel=panel, probability=rate, variant=variant)
            fits = []
            for s in SEEDS:
                rr = [r for r in selected if r["variant"] == variant and int(r["training_seed"]) == s]
                c = Counter(r["outcome"] for r in rr)
                fits.append(dict(**label, training_seed=s, cases=len(rr), success=c["success"], floor=c["failure"],
                                 timeout=c["timeout"], success_pct=number(100*c["success"]/n),
                                 floor_pct=number(100*c["failure"]/n), timeout_pct=number(100*c["timeout"]/n),
                                 return_mean=number(mean(float(r["team_return"]) for r in rr)),
                                 frozen_fraction=number(mean(float(r["frozen_fraction"]) for r in rr))))
            detailed.extend(fits)
            counts = {k: sum(fit[k] for fit in fits) for k in ("cases", "success", "floor", "timeout")}
            pooled.append(dict(**label, training_seeds=len(fits), cases_per_fit=n, **counts,
                               success_mean_pct=number(100*counts["success"]/counts["cases"]),
                               success_sd_pp=number(stdev(fit["success_pct"] for fit in fits)),
                               floor_mean_pct=number(100*counts["floor"]/counts["cases"]),
                               timeout_mean_pct=number(100*counts["timeout"]/counts["cases"]),
                               return_mean=number(mean(fit["return_mean"] for fit in fits)),
                               frozen_fraction=number(mean(fit["frozen_fraction"] for fit in fits))))
    return detailed, pooled


def contrasts(episodes, designs, draws, random_seed):
    bootstrap = Analysis(draws, random_seed)
    rows = []
    per_seed = []
    for design, panel, rate in designs:
        variants, maximum, selected = selected_rows(episodes, design, panel, rate)
        for metric in METRICS:
            grid = make_grid(selected, variants, lambda r: r["variant"],
                             metric=lambda r: metric_value(r, metric), case_count=maximum)
            if grid.seeds != SEEDS:
                raise ValueError(f"Missing seed in {design}, {panel}, {rate}")
            unit = "native reward units" if metric == "native_return" else "percentage points"
            scale = .01 if metric == "native_return" else 1
            for contrast, terms in PAIRED_CONTRASTS[design].items():
                values = sum(weight * grid.values[role] for role, weight in terms.items()) * scale
                bootstrap.add(design, panel, rate, contrast, [(grid, values)])
                result = bootstrap.summary[-1]
                individual = 100*values.mean(axis=1)
                labels = dict(design=design, panel=panel, probability=rate, contrast=contrast, metric=metric, unit=unit)
                rows.append(dict(**labels, training_seeds=result["training_seeds"], cases_per_fit=maximum,
                                 old5_mean=number(mean(individual[:5])), new2_mean=number(mean(individual[5:])),
                                 all7_mean=result["mean_pp"], seed_sd=result["seed_sd_pp"],
                                 **{key: result[key] for key in ("positive", "negative", "ties")},
                                 **{f"seed{s}": number(entry) for s, entry in zip(SEEDS, individual)},
                                 seed_only_lo=result["seed_only_lo_pp"], seed_only_hi=result["seed_only_hi_pp"],
                                 case_only_lo=result["case_only_lo_pp"], case_only_hi=result["case_only_hi_pp"],
                                 joint_lo=result["joint_lo_pp"], joint_hi=result["joint_hi_pp"],
                                 leave_one_seed_min=result["leave_one_seed_min_pp"],
                                 leave_one_seed_max=result["leave_one_seed_max_pp"]))
                per_seed.extend(dict(**labels, training_seed=s, difference=number(v),
                                     cohort="original0-4" if s in ORIGINAL else "added5-6",
                                     sign="positive" if v > 1e-10 else "negative" if v < -1e-10 else "tie")
                                for s, v in zip(SEEDS, individual))
    return rows, per_seed


def headline(rows):
    columns = ("design", "panel", "probability", "contrast", "cases_per_fit", "old5_mean", "new2_mean",
               "all7_mean", "joint_lo", "joint_hi", "seed0", "seed1", "seed2", "seed3", "seed4", "seed5", "seed6")
    selected_real = {"B-A", "D-C", "(D-C)-(B-A)"}
    return [
        {key: r[key] for key in columns} for r in rows if r["metric"] == "success"
        and (r["design"] == "matched_input" or r["contrast"] in selected_real)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT.parents[1])
    parser.add_argument("--evaluation", type=Path, default=ROOT / "evaluation")
    parser.add_argument("--output", type=Path, default=ROOT / "analysis")
    parser.add_argument("--draws", type=int, default=40000)
    parser.add_argument("--bootstrap-seed", type=int, default=4900)
    args = parser.parse_args()
    if args.draws < 1000:
        parser.error("--draws must be at least 1,000")
    archive, supplied, output = args.archive.resolve(), args.evaluation.resolve(), args.output.resolve()
    if not supplied.is_relative_to(archive) or output.is_relative_to(supplied):
        raise ValueError("Evaluation evidence must be inside the archive and separate from analysis output")
    permitted = archive / "experiment_supplement/factorial_completion/analysis"
    if output.is_relative_to(archive) and not output.is_relative_to(permitted):
        raise ValueError("Inside the archive, write summaries only under factorial_completion/analysis")
    data, events, layout_audit = assemble(archive, supplied)
    episodes = [data.episodes[key] for key in sorted(data.episodes)]
    designs = [(design, panel, rate) for design in PAIRED_CONTRASTS for panel in ("primary", "second", "fresh")
               for rate in (ENDPOINTS if panel != "fresh" else tuple(PROTOCOL["fresh_panel"]["probabilities"]))]
    detail, summary = absolutes(episodes, designs)
    paired, per_seed = contrasts(episodes, designs, args.draws, args.bootstrap_seed)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "assembled_episodes.csv", episodes)
    write_csv(output / "absolute_by_seed.csv", detail)
    write_csv(output / "absolute_summary.csv", summary)
    write_csv(output / "paired_contrasts.csv", paired)
    write_csv(output / "paired_by_seed.csv", per_seed)
    write_csv(output / "headline.csv", headline(paired))
    audit = {
        "protocol_sha256": sha256(ROOT / "protocol.json"),
        "assembler_sha256": sha256(Path(__file__)),
        "bootstrap_engine_sha256": sha256(ROOT.parent / "uncertainty_audit/analyze_uncertainty.py"),
        "numpy": np.__version__,
        "bootstrap_draws": args.draws, "bootstrap_seed": args.bootstrap_seed,
        "episodes": len(episodes), "episode_sources": dict(data.counts),
        "shared_case_groups": len(data.event_prefixes), "frozen_events_verified": events,
        "panel_keys_checked": ["primary", "second", "fresh"],
        "fresh_layout_audit": layout_audit,
        "models": {f"{variant}{seed}": item for (variant, seed), item in data.models.items()},
        "source_files": data.manifests,
    }
    (output / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(episodes):,} paired evaluation rows and {events:,} logged freeze events.")
    print(f"Recomputed {len(paired)} contrasts across {len(SEEDS)} paired seeds.")


if __name__ == "__main__":
    main()
