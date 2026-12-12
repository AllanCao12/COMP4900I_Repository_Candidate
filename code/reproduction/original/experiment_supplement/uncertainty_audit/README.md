# Paired uncertainty and training-seed follow-ups

The analysis reads the archived episode outcomes using Python and NumPy. Each matched case retains all of its compared policies or conditions. In the scene-and-freeze crossing, each case index retains the four source combinations. For the isolated-fault analysis, pre-event eligibility is evaluated for both inputs before the corresponding cases enter a contrast.

Each percentile range uses 40,000 deterministic bootstrap draws.

- **Seed only** resamples the paired training-seed rows while holding cases fixed.
- **Case only** resamples matched cases within each panel while holding the fitted policies fixed.
- **Joint** resamples both, preserving the case-level comparisons and keeping each sampled seed aligned across panels.

The ranges describe sensitivity to the available fits and simulator draws. They are exploratory and unadjusted for multiple comparisons. A zero-width range reflects an invariant observed difference under resampling. Pooled results weight disjoint panels by their case counts and keep the same training-seed count. The point estimates weight training seeds equally. Diagnostics with a pre-event eligibility criterion use eligible cases.

`headline.csv` lists selected estimands. `bootstrap_summary.csv` includes all contrasts and leave-one-seed estimates. `paired_by_seed.csv` contains each seed's estimate and sign. `paired_seed_cohorts.csv` reports the original 0–2 and follow-up 3–4 cohorts, the combined 0–4 reference, and held-out seeds 5–6 where evaluated. The reference row overlaps the two earlier rows by design.

## Reproduce from the archive root

With `BALANCE_PYTHON` set in Windows CMD, regenerate the packaged five- and seven-seed tables into a fresh folder.

```text
"%BALANCE_PYTHON%" -B experiment_supplement\independent_replication\audit_targeted_uncertainty.py --archive . --output .\uncertainty_full_rerun
```

Use a different output folder to recompute just the original five-seed comparisons.

```text
"%BALANCE_PYTHON%" -B experiment_supplement\uncertainty_audit\analyze_uncertainty.py --archive . --output .\uncertainty_five_seed_rerun
```

The analysis protects existing targeted contrasts against an incomplete rerun. The extension options add results for the separately trained seeds 5-6.

| Option | Additional data |
| --- | --- |
| `--primary-extension` and `--second-extension` | A and B original-schema episode files, or directories containing them, at 0% and 20% |
| `--real-primary-extension` and `--real-second-extension` | Real-teammate D original-schema episode files at 0% and 20% |
| `--control-primary-extension` and `--control-second-extension` | Native-derived D original-schema episode files at 0% and 20% |
| `--control-extension` | Instead of the two control options, a native-derived evaluation root containing each run's `primary_first50/test/episodes.csv` and `second/test/episodes.csv` |

Pass only the new seed-5 and seed-6 records to these options. The script checks complete pairing and retains separate `targeted_unified` and `targeted_capacity` rows. Four-method results and the C/D input interaction continue to use the original five seeds.
