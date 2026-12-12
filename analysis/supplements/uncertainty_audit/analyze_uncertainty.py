"""Describe paired training-seed and test-case uncertainty from archived outcomes."""

import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np


METHODS = "ABCD"
SEED_COHORTS = {
    "initial_0_2": (0, 1, 2), "followup_3_4": (3, 4),
    "reference_0_4": (0, 1, 2, 3, 4), "held_out_5_6": (5, 6),
}
TARGETED_SEEDS = tuple(range(7))
ARCHIVED_SEEDS = tuple(range(5))


def read_rows(paths):
    return [row for path in paths for row in read_csv(path)]


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def raw_files(paths, pattern="episodes.csv"):
    files = []
    for path in paths:
        found = sorted(path.rglob(pattern)) if path.is_dir() else [path]
        if not found:
            raise ValueError(f"No {pattern} files found under {path}")
        files.extend(found)
    return files


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def protect_targeted_results(output, proposed_rows):
    existing_summary = output / "bootstrap_summary.csv"
    if not existing_summary.exists():
        return

    def targeted_contrasts(rows):
        fields = ("analysis", "panel", "probability", "contrast")
        return {tuple(str(row[field]) for field in fields)
                for row in rows if row["analysis"].startswith("targeted_")}

    existing = targeted_contrasts(read_csv(existing_summary))
    if existing - targeted_contrasts(proposed_rows):
        raise ValueError(
            f"Refusing to drop saved targeted contrasts from {existing_summary}. "
            "Use a fresh --output or run independent_replication/audit_targeted_uncertainty.py "
            "with the complete replication records."
        )


def pair(row):
    return int(row["episode_seed"]), int(row["freeze_seed"])


def seed(row):
    return int(row["training_seed"])


def success(row, field="outcome"):
    value = row[field]
    if value not in ("success", "failure", "timeout"):
        raise ValueError(f"Unexpected outcome {value!r}")
    return float(value == "success")


def by_rate(rows, rate):
    return [row for row in rows if float(row["probability"]) == rate]


@dataclass(frozen=True)
class Grid:
    seeds: tuple
    cases: tuple
    values: dict


def make_grid(rows, labels, label, metric=success, case_key=pair, seed_key=seed, case_count=None):
    labels = tuple(labels)
    indexed = {}
    for row in rows:
        name = label(row)
        if name not in labels:
            continue
        key = name, seed_key(row), case_key(row)
        if key in indexed:
            raise ValueError(f"Duplicate paired case {key}")
        indexed[key] = metric(row)
    seeds = tuple(sorted({s for _, s, _ in indexed}))
    cases = tuple(sorted({c for _, _, c in indexed}))
    if not seeds or not cases or (case_count is not None and len(cases) != case_count):
        raise ValueError(f"Unexpected coverage for {labels}: {seeds}, {len(cases)} cases")
    expected = {(name, s, c) for name in labels for s in seeds for c in cases}
    missing = expected - set(indexed)
    if missing:
        raise ValueError(f"Missing paired rows for {labels}: {sorted(missing)[:5]}")
    values = {
        name: np.array([[indexed[name, s, c] for c in cases] for s in seeds], dtype=float)
        for name in labels
    }
    return Grid(seeds, cases, values)


def require_alignment(first, second, same_cases=True):
    if first.seeds != second.seeds or (same_cases and first.cases != second.cases):
        raise ValueError("A paired contrast requires aligned training seeds and cases")
    if not same_cases and set(first.cases) & set(second.cases):
        raise ValueError("A multi-panel summary requires disjoint evaluation panels")


def method_contrasts(grid):
    a, b, c, d = (grid.values[m] for m in METHODS)
    return {"B-A": b-a, "D-C": d-c, "C-A": c-a, "D-B": d-b, "(D-C)-(B-A)": (d-c)-(b-a)}


class Analysis:
    def __init__(self, draws, random_seed):
        self.draws = draws
        self.random_seed = random_seed
        self.seed_weights = {}
        self.case_weights = {}
        self.summary = []
        self.per_seed = []
        self.cohorts = []

    def weights(self, cases, store, domain):
        if cases not in store:
            key = json.dumps([self.random_seed, domain, cases]).encode("utf-8")
            stable_seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "little")
            rng = np.random.default_rng(stable_seed)
            n = len(cases)
            store[cases] = rng.multinomial(n, [1/n]*n, size=self.draws)
        return store[cases]

    def add(self, analysis, panel, rate, contrast, segments):
        # One row is an independently fitted policy pair. Columns are matched
        # case sets. A NaN masks a pre-intervention eligibility restriction.
        seeds = segments[0][0].seeds
        if any(grid.seeds != seeds for grid, _ in segments):
            raise ValueError("Panel pooling requires the same fitted seed pairs")
        sampled_seeds = self.weights(seeds, self.seed_weights, "training")
        seed_point = np.zeros(len(seeds))
        case_boot = np.zeros((self.draws, len(seeds)))
        total_cases = sum(len(grid.cases) for grid, _ in segments)
        fit_sizes = np.zeros(len(seeds), dtype=int)
        for grid, values in segments:
            if values.shape != (len(seeds), len(grid.cases)):
                raise ValueError("Unexpected paired outcome matrix shape")
            present = np.isfinite(values)
            if not present.any(axis=1).all():
                raise ValueError("A fit has no eligible cases")
            fit_sizes += present.sum(axis=1)
            proportion = len(grid.cases) / total_cases
            seed_point += proportion * np.nanmean(values, axis=1)
            sampled_cases = self.weights(grid.cases, self.case_weights, "case")
            numerators = np.einsum("dc,sc->ds", sampled_cases, np.where(present, values, 0))
            denominators = (sampled_cases.sum(axis=1, keepdims=True) if present.all()
                            else np.einsum("dc,sc->ds", sampled_cases, present))
            case_boot += proportion * np.divide(
                numerators, denominators,
                out=np.full(numerators.shape, np.nan), where=denominators > 0,
            )
        seed_only = sampled_seeds @ seed_point / len(seeds)
        case_only = case_boot.mean(axis=1)
        joint = np.where(sampled_seeds > 0, case_boot * sampled_seeds, 0).sum(axis=1) / len(seeds)
        values_pp = 100 * seed_point
        label = dict(analysis=analysis, panel=panel, probability=rate, contrast=contrast)
        counts = directions(values_pp)
        leave_one = [(values_pp.sum()-v)/(len(seeds)-1) for v in values_pp] if len(seeds) > 1 else []
        result = dict(**label, training_seeds=len(seeds), cases_in_design=total_cases,
                      eligible_cases_per_fit_min=int(fit_sizes.min()),
                      eligible_cases_per_fit_max=int(fit_sizes.max()),
                      mean_pp=number(values_pp.mean()),
                      seed_sd_pp=number(values_pp.std(ddof=1)) if len(seeds) > 1 else "",
                      **counts, leave_one_seed_min_pp=number(min(leave_one)) if leave_one else "",
                      leave_one_seed_max_pp=number(max(leave_one)) if leave_one else "")
        for name, sample in (("seed_only", seed_only), ("case_only", case_only), ("joint", joint)):
            finite = sample[np.isfinite(sample)]
            if not len(finite):
                raise ValueError(f"All resamples are ineligible for {name}, {label}")
            low, high = np.quantile(finite*100, [.025, .975])
            result.update({f"{name}_lo_pp": number(low), f"{name}_hi_pp": number(high),
                           f"{name}_draws": len(finite)})
        self.summary.append(result)
        for s, v, n in zip(seeds, values_pp, fit_sizes):
            self.per_seed.append(dict(**label, training_seed=s, cases=int(n), difference_pp=number(v),
                                      sign="positive" if v > 1e-10 else "negative" if v < -1e-10 else "tie"))
        for cohort, members in SEED_COHORTS.items():
            kept = [(s, v) for s, v in zip(seeds, values_pp) if s in members]
            if kept:
                estimates = np.array([v for _, v in kept])
                self.cohorts.append(dict(**label, cohort=cohort, seed_ids="/".join(str(s) for s, _ in kept),
                                         mean_pp=number(estimates.mean()), **directions(estimates),
                                         per_seed_pp="/".join(f"{v:+.2f}" for v in estimates)))


def number(value):
    rounded = round(float(value), 6)
    return 0.0 if rounded == 0 else rounded


def directions(values):
    return dict(positive=int((values > 1e-10).sum()), negative=int((values < -1e-10).sum()),
                ties=int((np.abs(values) <= 1e-10).sum()))


def headline(rows):
    priorities = {
        ("unified", "primary", 0.0, "B-A"), ("unified", "primary", 0.0, "D-C"),
        ("unified", "primary", 0.01, "B-A"), ("unified", "primary", 0.01, "D-C"),
        ("unified", "primary", 0.2, "B-A"), ("unified", "primary", 0.2, "D-C"),
        ("unified", "second", 0.2, "B-A"), ("unified", "second", 0.2, "D-C"),
        ("unified", "pooled_three_panels", 0.2, "B-A"), ("unified", "pooled_three_panels", 0.2, "D-C"),
        ("duration", "fresh", "reference_5", "B-A"), ("duration", "fresh", "reference_5", "D-C"),
        ("duration", "fresh", "shifted_10", "B-A"), ("duration", "fresh", "shifted_10", "D-C"),
        ("duration", "fresh", "shift-reference", "B-A"), ("duration", "fresh", "shift-reference", "D-C"),
        ("crossed_sources", "scene source shift", 0.2, "D-C"),
        ("crossed_sources", "freeze source shift", 0.2, "D-C"),
        ("capacity", "pooled_two_panels", 0.2, "D real-native"),
        ("capacity", "pooled_two_panels", 0.2, "D-C input interaction"),
        ("deadline_change", "primary", 0.2, "B-A change"),
        ("deadline_change", "second", 0.2, "B-A change"),
        ("isolated_support", "10 steps", "isolated", "D input interaction"),
        ("isolated_support", "25 steps", "isolated", "D input interaction"),
    }
    keys = (
        "analysis", "panel", "probability", "contrast", "training_seeds", "cases_in_design",
        "mean_pp", "positive", "negative", "ties", "seed_only_lo_pp", "seed_only_hi_pp",
        "case_only_lo_pp", "case_only_hi_pp", "joint_lo_pp", "joint_hi_pp",
    )
    return [
        {key: r[key] for key in keys} for r in rows
        if r["analysis"].startswith("targeted_") or tuple(r[key] for key in keys[:4]) in priorities
    ]


def emit_methods(stats, category, panel, rate, grid, contrasts):
    for name, values in method_contrasts(grid).items():
        if name in contrasts:
            stats.add(category, panel, rate, name, [(grid, values)])


def method_grid(rows, rate, count):
    return make_grid(by_rate(rows, rate), METHODS, lambda r: r["method"], case_count=count)


def duration_rows(supplement, extension):
    base = read_csv(supplement / "duration_stress/results/episodes_2000.csv")
    extra = []
    for path in raw_files(extension):
        for row in read_csv(path):
            arm = row.get("arm")
            if not arm:
                arm = "reference_5" if abs(float(row["probability"])-.20)<1e-9 else "shifted_10"
            if arm not in ("reference_5", "shifted_10"):
                raise ValueError(f"Unknown duration arm: {arm}")
            extra.append(dict(row, arm=arm))
    return base + extra


def capacity_grids(original, control, rate):
    control_seeds = {seed(row) for row in control}
    subset = [row for row in original if int(row["episode"]) < 50 and seed(row) in control_seeds]
    original_grid = make_grid(by_rate(subset, rate), "CD", lambda r: r["method"], case_count=50)
    control_grid = make_grid(by_rate(control, rate), "CD", lambda r: r["method"], case_count=50)
    require_alignment(original_grid, control_grid)
    return original_grid, {
        m: original_grid.values[m]-control_grid.values[m] for m in "CD"
    }


def add_capacity(stats, public_panels, controls):
    by_panel = {}
    for panel, original in public_panels.items():
        control = controls[panel]
        for rate in (0.0, 0.2):
            grid, contrasts = capacity_grids(original, control, rate)
            contrasts["D-C input interaction"] = contrasts["D"]-contrasts["C"]
            by_panel[panel, rate] = grid, contrasts
            for name, values in contrasts.items():
                label = f"{name} real-native" if name in ("C", "D") else name
                stats.add("capacity", panel, rate, label, [(grid, values)])
        clean, clean_effects = by_panel[panel, 0.0]
        heavy, heavy_effects = by_panel[panel, 0.2]
        require_alignment(clean, heavy)
        for method in "CD":
            values = heavy_effects[method]-clean_effects[method]
            stats.add("capacity", panel, "20%-0%", f"{method} real-native change", [(clean, values)])

    first, ca = by_panel["primary_first50", 0.2]
    second, cb = by_panel["second", 0.2]
    if first.seeds == second.seeds:
        require_alignment(first, second, same_cases=False)
        for name in ca:
            label = f"{name} real-native" if name in ("C", "D") else name
            stats.add("capacity", "pooled_two_panels", 0.20, label, [(first, ca[name]), (second, cb[name])])


def add_ab_extension(stats, panel, original, extra, cases, rates):
    if not extra:
        return
    if {seed(r) for r in extra} != {5, 6} or {r["method"] for r in extra} != {"A", "B"}:
        raise ValueError(f"Targeted A/B extension for {panel} must contain A/B seeds 5 and 6 only")
    effects = {}
    for rate in rates:
        grid = make_grid(by_rate(original+extra, rate), "AB", lambda r: r["method"], case_count=cases)
        if grid.seeds != TARGETED_SEEDS:
            raise ValueError(f"The targeted A/B extension for {panel} is incomplete at {rate}")
        effects[rate] = grid, grid.values["B"]-grid.values["A"]
        stats.add("targeted_unified", panel, rate, "B-A", [effects[rate]])
    if 0.0 in effects and 0.20 in effects:
        clean, clean_diff = effects[0.0]
        heavy, heavy_diff = effects[0.20]
        require_alignment(clean, heavy)
        stats.add("targeted_unified", panel, "20%-0%", "B-A change", [(clean, heavy_diff-clean_diff)])


def add_d_extension(stats, original_panels, base_controls, real_extra, control_extra):
    by_panel = {}
    for panel, original in original_panels.items():
        real = real_extra[panel]
        control = control_extra[panel]
        if not real and not control:
            continue
        for input_label, branch in [("real", real), ("native-derived", control)]:
            if {seed(r) for r in branch} != {5, 6} or {r["method"] for r in branch} != {"D"}:
                raise ValueError(f"Targeted {input_label} {panel} extension must contain D seeds 5 and 6 only")
        disjoint = [r for r in original+real if int(r["episode"]) < 50]
        for rate in (0.0, .20):
            real_grid = make_grid(by_rate(disjoint, rate), "D", lambda r: r["method"], case_count=50)
            control_grid = make_grid(by_rate(base_controls[panel]+control, rate), "D",
                                     lambda r: r["method"], case_count=50)
            require_alignment(real_grid, control_grid)
            if real_grid.seeds != TARGETED_SEEDS:
                raise ValueError(f"The targeted D extension for {panel} is incomplete at {rate}")
            by_panel[panel, rate] = real_grid, real_grid.values["D"]-control_grid.values["D"]
            stats.add("targeted_capacity", panel, rate, "D real-native", [by_panel[panel, rate]])
        clean, clean_diff = by_panel[panel, 0.0]
        heavy, heavy_diff = by_panel[panel, 0.20]
        require_alignment(clean, heavy)
        stats.add("targeted_capacity", panel, "20%-0%", "D real-native change", [(clean, heavy_diff-clean_diff)])
    if len(by_panel) == 4:
        primary = by_panel["primary_first50", 0.2]
        second = by_panel["second", 0.2]
        require_alignment(primary[0], second[0], same_cases=False)
        stats.add("targeted_capacity", "pooled_two_panels", 0.2, "D real-native", [primary, second])


def add_crossed(stats, cross):
    schedules = {}
    for row in cross:
        key = row["cell"], int(row["episode"])
        observed = pair(row)
        if schedules.setdefault(key, observed) != observed:
            raise ValueError(f"Inconsistent crossed case membership at {key}")
    for i in range(50):
        pp, ps, sp, ss = (schedules[cell, i] for cell in ("PP", "PS", "SP", "SS"))
        if (pp[0], pp[1], ss[0], ss[1]) != (ps[0], sp[1], sp[0], ps[1]):
            raise ValueError(f"Crossed scene and stream keys disagree at block {i}")
    grid = make_grid(
        cross, [(cell, m) for cell in ("PP", "PS", "SP", "SS") for m in METHODS],
        lambda r: (r["cell"], r["method"]), case_key=lambda r: int(r["episode"]), case_count=50,
    )
    for label in ("B-A", "D-C"):
        effects = {
            cell: grid.values[cell, label[0]]-grid.values[cell, label[-1]]
            for cell in ("PP", "PS", "SP", "SS")
        }
        for cell, values in effects.items():
            stats.add("crossed_sources", cell, 0.2, label, [(grid, values)])
        pp, ps, sp, ss = (effects[c] for c in ("PP", "PS", "SP", "SS"))
        for effect, values in {
            "scene source shift": ((sp-pp)+(ss-ps))/2,
            "freeze source shift": ((ps-pp)+(ss-sp))/2,
            "scene by freeze source": ss-sp-ps+pp,
        }.items():
            stats.add("crossed_sources", effect, 0.2, label, [(grid, values)])


def add_horizon(stats, horizon):
    for panel in ("primary", "second"):
        rr = [r for r in horizon if r["panel"] == panel]
        grids = {
            deadline: make_grid(
                rr, METHODS, lambda r: r["method"], metric=lambda r: success(r, f"outcome_{deadline}"), case_count=25,
            ) for deadline in (450, 500)
        }
        m450, m500 = (method_contrasts(grids[deadline]) for deadline in (450, 500))
        for name in ("B-A", "D-C", "D-B"):
            stats.add("deadline_change", panel, 0.2, f"{name} 450", [(grids[450], m450[name])])
            stats.add("deadline_change", panel, 0.2, f"{name} 500", [(grids[500], m500[name])])
            stats.add("deadline_change", panel, 0.2, f"{name} change", [(grids[450], m500[name]-m450[name])])


def add_isolated(stats, isolated):
    labels = [(inp, branch) for inp in ("real", "native_derived") for branch in ("fault", "sham")]
    for m in "CD":
        rr = [r for r in isolated if r["method"] == m]
        get_label = lambda r: (r["input"], r["branch"])
        eligible = make_grid(rr, labels, get_label, metric=lambda r: int(r["pre_event_active"]),
                             case_key=lambda r: (int(r["scene_seed"]), int(r["freeze_seed"]), int(r["agent"])),
                             seed_key=lambda r: int(r["seed"]), case_count=51)
        shared = np.logical_and.reduce([eligible.values[l] == 1 for l in labels])
        for limit in (10, 25):
            def support(row):
                return row["confirmed_support"] == "1" and int(row["confirmation_latency"]) <= limit
            data = make_grid(rr, labels, get_label, metric=support,
                             case_key=lambda r: (int(r["scene_seed"]), int(r["freeze_seed"]), int(r["agent"])),
                             seed_key=lambda r: int(r["seed"]), case_count=51)
            effects = {inp: np.where(shared, data.values[inp, "fault"]-data.values[inp, "sham"], np.nan)
                       for inp in ("real", "native_derived")}
            for inp, effect in effects.items():
                stats.add("isolated_support", f"{limit} steps", "isolated",
                          f"{m} {inp} fault-sham", [(data, effect)])
            stats.add("isolated_support", f"{limit} steps", "isolated", f"{m} input interaction",
                      [(data, effects["real"]-effects["native_derived"])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    parser.add_argument("--draws", type=int, default=40000)
    parser.add_argument("--random-seed", type=int, default=4900)
    for panel in ("primary", "second", "fresh", "p001", "crossed", "horizon", "isolated", "control",
                  "real-primary", "real-second", "control-primary", "control-second"):
        parser.add_argument(f"--{panel}-extension", type=Path, nargs="+", default=[])
    args = parser.parse_args()
    if args.draws < 1000:
        parser.error("--draws must be at least 1,000")
    archive = args.archive.resolve()
    evidence = archive / "evidence"
    supplement = archive / "experiment_supplement"
    stats = Analysis(args.draws, args.random_seed)

    primary = [r for r in read_csv(evidence / "seed_extension/controlled_episodes_8000.csv")
               if seed(r) in ARCHIVED_SEEDS]
    p001 = [r for r in read_rows(raw_files([supplement / "unified_primary_p001/results"]))
            if seed(r) in ARCHIVED_SEEDS]
    second = [r for r in read_rows(raw_files([evidence / "scene_followup/results"]))
              if seed(r) in ARCHIVED_SEEDS]
    duration = duration_rows(supplement, args.fresh_extension)
    primary_grid = {}
    for rate, rr in [(p, primary) for p in (0.0, 0.05, 0.10, 0.20)] + [(0.01, p001)]:
        grid = method_grid(rr, rate, 100)
        primary_grid[rate] = grid
        emit_methods(stats, "unified", "primary", rate, grid, method_contrasts(grid))
    second_grid = {}
    for rate in (0.0, 0.20):
        grid = method_grid(second, rate, 50)
        second_grid[rate] = grid
        emit_methods(stats, "unified", "second", rate, grid, method_contrasts(grid))
    schedules = {
        arm: method_grid([r for r in duration if r["arm"] == arm], rate, 50)
        for arm, rate in (("reference_5", 0.20), ("shifted_10", 1/9))
    }
    for arm, grid in schedules.items():
        emit_methods(stats, "duration", "fresh", arm, grid, ("B-A", "D-C"))
    ref, shifted = schedules["reference_5"], schedules["shifted_10"]
    if ref.seeds == shifted.seeds:
        require_alignment(ref, shifted)
        for name in ("B-A", "D-C"):
            delta = method_contrasts(shifted)[name]-method_contrasts(ref)[name]
            stats.add("duration", "fresh", "shift-reference", name, [(ref, delta)])
    combined = [primary_grid[0.20], second_grid[0.20], ref]
    if all(grid.seeds == ref.seeds for grid in combined):
        require_alignment(combined[0], combined[1], same_cases=False)
        require_alignment(combined[0], combined[2], same_cases=False)
        require_alignment(combined[1], combined[2], same_cases=False)
        for name in ("B-A", "D-C"):
            stats.add("unified", "pooled_three_panels", 0.20, name,
                      [(grid, method_contrasts(grid)[name]) for grid in combined])

    add_ab_extension(stats, "primary", primary, read_rows(raw_files(args.primary_extension)), 100, (0.0, 0.20))
    add_ab_extension(stats, "second", second, read_rows(raw_files(args.second_extension)), 50, (0.0, 0.20))
    add_ab_extension(stats, "primary", p001, read_rows(raw_files(args.p001_extension)), 100, (0.01,))

    originals = {"primary_first50": primary, "second": second}
    control_root = supplement / "capacity_control/evaluations"
    controls = {panel: [r for r in read_rows(sorted(control_root.glob(f"*/{panel}/test/episodes.csv")))
                        if seed(r) in ARCHIVED_SEEDS]
                for panel in originals}
    add_capacity(stats, originals, controls)
    targeted_real = {"primary_first50": read_rows(raw_files(args.real_primary_extension)),
                     "second": read_rows(raw_files(args.real_second_extension))}
    explicit = {"primary_first50": args.control_primary_extension, "second": args.control_second_extension}
    targeted_control = {
        panel: read_rows([
            *raw_files(explicit[panel]),
            *[f for root in args.control_extension for f in sorted(root.glob(f"*/{panel}/test/episodes.csv"))],
        ]) for panel in originals
    }
    add_d_extension(stats, originals, controls, targeted_real, targeted_control)
    cross_path = supplement / "evidence/crossed_scene_freeze/results/crossed_episodes_4000.csv"
    add_crossed(stats, read_rows([cross_path, *args.crossed_extension]))
    horizon_path = supplement / "horizon_diagnostic/results/matched_episodes.csv"
    add_horizon(stats, read_rows([horizon_path, *args.horizon_extension]))
    isolated_base = supplement / "isolated_freeze/results"
    isolated_raw = sorted(isolated_base.glob("??-*.csv"))
    add_isolated(stats, read_rows([*isolated_raw, *args.isolated_extension]))

    protect_targeted_results(args.output, stats.summary)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "headline.csv", headline(stats.summary))
    write_csv(args.output / "bootstrap_summary.csv", stats.summary)
    write_csv(args.output / "paired_by_seed.csv", stats.per_seed)
    write_csv(args.output / "paired_seed_cohorts.csv", stats.cohorts)
    metadata = dict(draws=args.draws, random_seed=args.random_seed, range="2.5% and 97.5% percentiles",
                    scope="Exploratory uncertainty for these fitted seeds and simulator case distributions",
                    resampling="Paired train-seed rows and within-panel case columns, separately or jointly",
                    pooling="Disjoint panels weighted by case count, with the same resampled train-seed rows",
                    intervals_are_descriptive=True, contrasts=len(stats.summary), numpy=np.__version__)
    (args.output / "bootstrap_settings.json").write_text(json.dumps(metadata, indent=2)+"\n", encoding="utf-8")
    print(f"Recomputed {len(stats.summary)} contrasts, {len(stats.per_seed)} paired seed estimates.")


if __name__ == "__main__":
    main()
