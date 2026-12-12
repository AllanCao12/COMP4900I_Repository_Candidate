"""Recompute capacity-control results from matched evaluation episode rows."""

import argparse
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import mean, stdev

from audit_checkpoints import protocol_digest
from control import DEFAULT_ARCHIVE, INPUT_KIND, PROTOCOL, ROOT, sha256


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def expected_pairs(panel):
    offsets = PROTOCOL["panels"][panel]
    scene = 3000000 + offsets["episode_seed_offset"]
    freeze = 3500000 + offsets["freeze_seed_offset"]
    return {(scene + i, freeze + i) for i in range(PROTOCOL["episodes_per_checkpoint_panel_rate"])}


def matched_cells(rows, expected, methods, seeds):
    cells = defaultdict(dict)
    rates = PROTOCOL["test_probabilities"]
    for row in rows:
        pair = int(row["episode_seed"]), int(row["freeze_seed"])
        method, seed, rate = row["method"], int(row["training_seed"]), float(row["probability"])
        if pair not in expected or method not in methods or seed not in seeds or rate not in rates:
            continue
        case = cells[method, seed, rate]
        assert pair not in case, row
        assert row["outcome"] in ("success", "failure", "timeout"), row
        assert 1 <= int(row["steps"]) <= 450, row
        assert row["outcome"] != "timeout" or int(row["steps"]) == 450, row
        assert math.isfinite(float(row["team_return"])), row
        case[pair] = row
    assert set(cells) == {(method, seed, rate) for method in methods for seed in seeds for rate in rates}
    assert all(set(cell) == expected for cell in cells.values())
    return cells


def scores(cases):
    rows = list(cases.values())
    counts = Counter(row["outcome"] for row in rows)
    return dict(n=len(rows), success=counts["success"], floor_failure=counts["failure"],
                timeout=counts["timeout"], success_pct=100 * counts["success"] / len(rows),
                mean_return=mean(float(row["team_return"]) for row in rows))


def secondary_contrasts(rows):
    indexed = {
        (row["panel"], row["method"], row["probability"], row["training_seed"]): row["difference_pp"]
        for row in rows
    }
    extension = PROTOCOL["seed_extension"]
    seeds = PROTOCOL["training_seeds"]
    results = []
    for panel in PROTOCOL["panels"]:
        comparisons = [
            (f"D_minus_C_at_{rate:g}", {
                seed: indexed[panel, "D", rate, seed] - indexed[panel, "C", rate, seed]
                for seed in seeds
            })
            for rate in PROTOCOL["test_probabilities"]
        ]
        comparisons.extend(
            (f"p20_minus_p0_for_{method}", {
                seed: indexed[panel, method, 0.2, seed] - indexed[panel, method, 0.0, seed]
                for seed in seeds
            })
            for method in PROTOCOL["methods"]
        )
        for contrast, values in comparisons:
            results.append(dict(
                panel=panel, contrast=contrast, n_seeds=len(values),
                mean_pp=mean(values.values()), sd_pp=stdev(values.values()),
                n_positive=sum(value > 0 for value in values.values()),
                n_zero=sum(value == 0 for value in values.values()),
                n_negative=sum(value < 0 for value in values.values()),
                initial_seed_mean_pp=mean(values[seed] for seed in extension["inherited_seeds"]),
                additional_seed_mean_pp=mean(values[seed] for seed in extension["new_seeds"]),
                **{f"seed_{seed}_pp": value for seed, value in values.items()},
            ))
    return results


def summarize(archive, evaluation, output):
    data = archive / "evidence"
    originals = {
        "primary_first50": read_csv(data / "seed_extension" / "controlled_episodes_8000.csv"),
        "second": [row for path in sorted((data / "scene_followup" / "results").glob("seed_*/test/episodes.csv"))
                   for row in read_csv(path)],
    }
    methods, seeds = PROTOCOL["methods"], PROTOCOL["training_seeds"]
    for method in methods:
        for seed in seeds:
            tag = f"{method}{seed}"
            run = evaluation / tag
            lineage = json.loads((run / "control_provenance.json").read_text(encoding="utf-8"))
            model = ROOT / "models" / tag
            marker = json.loads((model / "observation_control.json").read_text(encoding="utf-8"))
            assert lineage["input"] == INPUT_KIND and lineage["actor_parameters"] == 7284
            assert lineage["method"] == method and lineage["seed"] == seed
            assert lineage["protocol_sha256"] == protocol_digest(seed)
            assert lineage["evaluation_driver_sha256"] == sha256(ROOT / "control.py")
            assert all(lineage[key] == value for key, value in marker.items()), tag
            assert sha256(model / "config.pkl") == lineage["config_sha256"]
            assert sha256(model / "checkpoints" / "checkpoint_4096000.pt") == lineage["checkpoint_sha256"]
    by_seed, by_panel, paired_by_seed, contrasts = [], [], [], []
    for panel, original_rows in originals.items():
        expected = expected_pairs(panel)
        real = matched_cells(original_rows, expected, methods, seeds)
        control_rows = []
        for method in methods:
            for seed in seeds:
                run = evaluation / f"{method}{seed}"
                result = run / panel / "test"
                manifest = json.loads((result / "manifest.json").read_text(encoding="utf-8"))
                assert manifest["status"] == "complete" and not manifest["learning"]
                assert manifest["probabilities"] == PROTOCOL["test_probabilities"]
                assert manifest["deterministic_action"] == "TanhNormal.deterministic_sample"
                assert manifest["freeze_duration_override"] is None
                assert manifest["completed_episodes"] == len(expected) * len(PROTOCOL["test_probabilities"])
                assert {(seed_pair["episode_seed"], seed_pair["freeze_seed"])
                        for seed_pair in manifest["seeds"]} == expected
                policy, = manifest["policies"]
                assert policy["policy_type"] == "trained"
                signature = policy["training_signature"]
                assert policy["method"] == method and policy["training_seed"] == seed
                assert signature["frames"] == PROTOCOL["training_frames"] and signature["max_steps"] == 450
                assert signature["freeze_duration"] == 5
                assert signature["actor_common"] == {"hidden_dim": 64, "embedding_dim": 16}
                rows = read_csv(result / "episodes.csv")
                assert len(rows) == manifest["completed_episodes"]
                assert all(row["method"] == method and int(row["training_seed"]) == seed for row in rows)
                control_rows.extend(rows)
        control = matched_cells(control_rows, expected, methods, seeds)
        for method in methods:
            for rate in PROTOCOL["test_probabilities"]:
                differences = []
                for seed in seeds:
                    real_cases, control_cases = real[method, seed, rate], control[method, seed, rate]
                    a, b = scores(real_cases), scores(control_cases)
                    common = dict(panel=panel, method=method, training_seed=seed, probability=rate)
                    by_seed.extend((dict(**common, input="real_teammate", **a),
                                    dict(**common, input="native_derived", **b)))
                    gained = sum(real_cases[key]["outcome"] == "success" and
                                 control_cases[key]["outcome"] != "success" for key in expected)
                    lost = sum(real_cases[key]["outcome"] != "success" and
                               control_cases[key]["outcome"] == "success" for key in expected)
                    differences.append(dict(**common, n=a["n"], real_only_success=gained,
                                            control_only_success=lost, difference_pp=100 * (gained-lost) / a["n"],
                                            return_difference=a["mean_return"]-b["mean_return"]))
                paired_by_seed.extend(differences)
                values = {row["training_seed"]: row["difference_pp"] for row in differences}
                extension = PROTOCOL["seed_extension"]
                contrasts.append(dict(panel=panel, method=method, probability=rate,
                                      difference_mean_pp=mean(values.values()),
                                      difference_sd_pp=stdev(values.values()),
                                      return_mean_difference=mean(row["return_difference"] for row in differences),
                                      initial_seed_mean_pp=mean(values[seed] for seed in extension["inherited_seeds"]),
                                      additional_seed_mean_pp=mean(values[seed] for seed in extension["new_seeds"]),
                                      **{f"seed_{seed}_pp": value for seed, value in values.items()}))
        for method in methods:
            for rate in PROTOCOL["test_probabilities"]:
                for feature in ("real_teammate", "native_derived"):
                    values = [r for r in by_seed if r["panel"] == panel and r["method"] == method
                              and r["input"] == feature and r["probability"] == rate]
                    assert len(values) == len(seeds)
                    by_panel.append(dict(panel=panel, method=method, probability=rate, input=feature,
                                         success_mean_pct=mean(r["success_pct"] for r in values),
                                         success_sd_pp=stdev(r["success_pct"] for r in values),
                                         return_mean=mean(r["mean_return"] for r in values),
                                         **{key: sum(r[key] for r in values)
                                            for key in ("n", "success", "floor_failure", "timeout")}))
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "per_seed.csv", by_seed)
    write_csv(output / "per_panel.csv", by_panel)
    write_csv(output / "paired_by_seed.csv", paired_by_seed)
    write_csv(output / "paired_contrasts.csv", contrasts)
    write_csv(output / "paired_secondary_contrasts.csv", secondary_contrasts(paired_by_seed))
    print(f"Validated {sum(r['n'] for r in by_seed if r['input'] == 'native_derived')} control evaluations.")
    for row in contrasts:
        print(row["panel"], row["method"], row["probability"], f"{row['difference_mean_pp']:+.1f} pp")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--evaluation", type=Path, default=ROOT / "evaluations")
    parser.add_argument("--output", type=Path, default=ROOT / "summary")
    args = parser.parse_args()
    summarize(args.archive.resolve(), args.evaluation.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
