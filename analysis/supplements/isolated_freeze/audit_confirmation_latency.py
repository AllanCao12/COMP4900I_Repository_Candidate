"""Recompute paired confirmation latency on the archived discovery cases."""

import argparse
import csv
from pathlib import Path
from statistics import mean, median


def paired_rows(results, method, kind, seed):
    with (results / f"{method}{seed}-{kind}.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    episodes = {(int(r["case"]), r["branch"]): r for r in rows}
    cases = {case for case, _ in episodes}
    assert len(rows) == len(episodes) == 2 * len(cases)
    for case in sorted(cases):
        fault, sham = [episodes[case, arm] for arm in ("fault", "sham")]
        assert fault["prefix_sha256"] == sham["prefix_sha256"]
        assert fault["pre_event_active"] == sham["pre_event_active"]
        if fault["pre_event_active"] == "1":
            yield fault, sham


def summarize(results, method, kind, seeds):
    pairs = [pair for seed in seeds for pair in paired_rows(results, method, kind, seed)]
    latencies = [(int(fault["confirmation_latency"]), int(sham["confirmation_latency"]))
                 for fault, sham in pairs if fault["confirmed_support"] == sham["confirmed_support"] == "1"]
    return dict(method=method, input=kind, training_seed=str(seeds[0]) if len(seeds) == 1 else "all",
                eligible_pairs=len(pairs), confirmed_both=len(latencies),
                later=sum(a > b for a, b in latencies), tied=sum(a == b for a, b in latencies),
                earlier=sum(a < b for a, b in latencies),
                median_fault_latency=median(a for a, _ in latencies) if latencies else "",
                median_sham_latency=median(b for _, b in latencies) if latencies else "",
                mean_native_return_difference=mean(float(a["native_return"]) - float(b["native_return"])
                                                   for a, b in pairs))


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=here / "results")
    parser.add_argument("--output", type=Path, default=here / "results" / "paired_confirmation_latency.csv")
    args = parser.parse_args()
    rows = [summarize(args.results, method, kind, seeds)
            for method in ("C", "D") for kind in ("real", "native_derived")
            for seeds in ([0], [1], [2], [3], [4], list(range(5)))]
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
