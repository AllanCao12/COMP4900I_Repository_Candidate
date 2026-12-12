# Evaluation horizon diagnostic

The diagnostic evaluates the 20 unified fixed checkpoints under five-step freezes at `p=0.20`. It uses cases indexed 0–24 from each of the two existing panels. Every episode is matched to its archived 450-step evaluation. The new 500-step evaluations preserve the checkpoint, policy action rule, simulator and freeze scheduler.

The episode counts below come from the archived case keys and outcomes. Each panel contributes the same 25 pairs to each of the 20 policies, yielding 500 evaluations per panel. The 690 archived timeouts are the denominator for the overall extension outcome.

| Panel | Scenario seeds | Freeze seeds | Success by 450 | Floor contact by 450 | Timeout at 450 |
|:--|:--|:--|--:|--:|--:|
| Primary | 3081743–3081767 | 3581743–3581767 | 117 | 31 | 352 |
| Second | 3093671–3093695 | 3567201–3567225 | 142 | 20 | 338 |

Use the same CPU Python environment described in the paper archive. From the `horizon_diagnostic` directory, specify the paper archive directory and a new output directory. The raw evaluator manifests retain the original checkpoint path for provenance. The summary validates checkpoints against the portable model index and file hashes.

```text
python -B run_horizon_diagnostic.py --archive "PATH_TO_PAPER_ARCHIVE" smoke "PATH_TO_NEW_SMOKE_OUTPUT" --workers 2
python -B run_horizon_diagnostic.py --archive "PATH_TO_PAPER_ARCHIVE" run "PATH_TO_NEW_OUTPUT" --workers 4
python -B run_horizon_diagnostic.py --archive "PATH_TO_PAPER_ARCHIVE" summarize "PATH_TO_OUTPUT"
```

The smoke command evaluates A seed 0 on the first five cases of each panel. The full command evaluates 1,000 episodes, using one Torch CPU thread per worker. It records the episode outcome, native return and frozen-step count at the archived endpoint. The analysis checks these values with an absolute tolerance of 0.00002 for the return, compares the freeze start-step and affected-agent prefixes, and checks complete event records for episodes that already terminated by 450 steps.

`matched_episodes.csv` contains the paired records. `per_seed.csv`, `per_panel_method.csv`, `per_panel.csv` and `overall.csv` show how the old timeouts ended by step 500. Each `test` folder holds the raw 500-step outcomes and freeze events, the measured 450-step prefixes and a provenance manifest. The results address sensitivity to the completion deadline for these checkpoints and episode draws.
