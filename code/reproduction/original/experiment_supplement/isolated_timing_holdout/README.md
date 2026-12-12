# Held-out timing of geometric support confirmation

The earlier step-41 experiment examined the timing of geometric support confirmation after observing its nearly saturated 25-step endpoint. This follow-up fixes the 10-step endpoint and examines it on fresh layouts at prespecified event onsets 101 and 201. The two onset groups draw distinct layouts. Each group crosses the same 18 layouts with the real and native-derived C and D variants at seeds 0–4. Every layout is replayed with the assigned five-step fault and no fault. See [the protocol](protocol.json) for the schedules and analysis.

The rollout reuses the archived `isolated_freeze` mechanics and policy loader. It audits exact within-policy prefixes and the requested and overridden actions on every simulated step. Pre-onset terminations stay in the raw records. The policy-specific risk set includes layouts still active before the assigned step. The input comparison restricts this to layouts still active in both policies within the method and seed. Different onsets can have different eligible cohorts. The experiment compares the two policies separately at each onset.

`summary.csv` gives counts and equally weighted averages across eligible paired training seeds for the 10-step primary and 25-step secondary windows. The count column refers to layout–seed pairs, with 18 distinct layout IDs per onset. Competing floor and goal endpoints are tabulated beside support confirmation and cases with neither endpoint. `paired_by_seed.csv` retains each difference of paired changes and its own denominator. `per_policy.csv` shows the assigned and at-risk layouts for each fit, support loss and confirmation counts conditional on the observed trajectory, and each branch's return through the full 25-step follow-up or earlier termination. Each fit CSV contains both raw replay branches for every assigned case, and its JSON records model, software and code provenance.

Run from the archive root in the project's pinned Python environment.

```powershell
python -B experiment_supplement/isolated_timing_holdout/run_timing_followup.py --archive . --output timing-holdout-rerun --workers 2
```

Use `--smoke` and a separate output directory to test distinct engineering-only layouts. To verify all saved pairs and recalculate their tables, use the provenance-checking analysis entry point.

```powershell
python -B experiment_supplement/isolated_timing_holdout/audit_timing_holdout.py --archive . --output experiment_supplement/isolated_timing_holdout/results
```

The audit verifies the source hashes recorded at evaluation and preserves the original results manifest. The historical runner is retained byte-for-byte because its hash identifies the raw evaluations.
