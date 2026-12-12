# Seven-seed paired endpoint analysis

> Commands in this guide use the [reproduction workspace](../../../README.md#reproduce-the-report-and-run-the-archived-tests). File links below point to the organized archive.

The analysis combines archived A/B/C/D evaluations, archived native-derived C/D controls, the targeted replication, and the additional evaluations specified in the [locked protocol](../../../experiments/supplements/factorial_completion/protocol.json). It uses seeds 0-6 at each endpoint. The main factorial and matched-input analyses have separate case denominators.

| Panel | Factorial A/B/C/D | Matched-input C/CN/D/DN | Freeze-start probabilities |
| --- | ---: | ---: | --- |
| Primary | 100 cases per fit | First 50 cases per fit | 0% and 20% |
| Second | 50 cases per fit | 50 cases per fit | 0% and 20% |
| Fresh | 30 cases per fit | 30 cases per fit | 20% |

The primary D5 and D6 runs combine the retained 50-case prefix with the new 50-case suffix. Absolute scene and freeze seeds define the join. The suffix records retain their local `episode` index, while `case_index` records the position in the complete primary panel. The assembler validates each expected model, seed, probability, and case key. It reconciles the logged starts with each episode’s frozen-step count and verifies that common freeze streams have matching prefixes until the episodes stop. New evaluation manifests are traced to their checkpoint, configuration, protocol, driver, and raw data hashes.

## Results

- The [headline contrast table](tables/headline.csv) gives success-effect estimates for B-A, D-C, their factorial interaction, C-CN, D-DN, and the matched-input interaction. Every row retains the original five-seed mean, the additional two-seed mean, the seven-seed mean, and each paired seed result.
- [Paired contrasts](tables/paired_contrasts.csv) and [contrasts by seed](tables/paired_by_seed.csv) add floor failures, timeouts, native return, and the two remaining factorial comparisons. Outcome differences use percentage points. Return differences use native reward units. Positive floor or timeout effects indicate more of that outcome.
- [Outcome summary](tables/absolute_summary.csv) and [outcomes by seed](tables/absolute_by_seed.csv) give episode counts, outcome rates, mean return, and mean frozen-step exposure by method and comparison panel.
- The [assembled episode table](tables/assembled_episodes.csv) gives the 12,460 selected raw records and their original workspace paths. The [audit](tables/audit.json) records the source counts, input hashes, and validation checks.

The exploratory 95% percentile ranges use 40,000 bootstrap draws over paired training seeds and matched test cases. Each draw preserves the comparisons within a case. The seed-only ranges hold the case panel fixed. The case-only ranges hold the trained fits fixed. The joint ranges resample both. A range of zero width reflects no observed variation under resampling. The seven fitted seed pairs are the training replication units even when the selected policies appear on more than one evaluation panel. All three panels remain separate. Seeds 5 and 6 complete the factorial using A/B/D outcomes that were known when the C and CN fits were specified.

## Reproduce

From the root of the prepared reproduction workspace, use the archive's Python environment with NumPy and a fresh output directory.

```text
"%BALANCE_PYTHON%" -B experiment_supplement\factorial_completion\assemble_factorial.py --archive . --output "%TEMP%\COMP4900_factorial_recomputed"
```

The evaluation and checkpoint-refit commands are in `experiment_supplement/factorial_completion/README.md` inside the prepared reproduction workspace. See the [supplement overview](../../../experiments/supplements/README.md) for the organized experiment locations.
