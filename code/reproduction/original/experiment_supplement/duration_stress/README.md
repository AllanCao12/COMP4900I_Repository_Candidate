# Action-freeze schedule stress test

All 20 archived unified policies use deterministic actions and a 450-step deadline. The test shares 50 scene seeds (3064427–3064476) and freeze RNG seeds (3570593–3570642) across policies and arms. Each arm contributes 1,000 episodes.

| Arm | Freeze length | Start probability per eligible step | Nominal stationary frozen fraction |
| --- | ---: | ---: | ---: |
| Reference | 5 steps | 1/5 | 5/9 |
| Longer freezes | 10 steps | 1/9 | 5/9 |

The arms share RNG candidate draws and use different realized freeze schedules. The settings change duration and trigger probability together. The analysis records actual episode-average and pooled frozen-step exposure, which can depend on when policies finish. B−A and D−C use the same five training seeds in both arms.

`results/protocol_lock.json` records the protocol, runner, evaluator, scheduler, and model-index hashes before execution. The audit validates each logged event's start step and robot identity against the RNG stream, reconciles the episode's frozen steps, and verifies the test settings and matched cases. `results/summary.csv` contains success, floor failures, timeouts, returns, and realized exposure by arm and method. `results/paired_contrasts.csv` retains each seed-level effect and its change between arms.

## Reproduce

From the complete archive root, use the archive's Python environment. In Windows CMD with `BALANCE_PYTHON` set, regenerate the summaries from the included raw runs with:

```text
"%BALANCE_PYTHON%" -B experiment_supplement\duration_stress\run_duration_stress_portable.py --archive . --summarize-only
```

To repeat the simulations in a fresh directory:

```text
"%BALANCE_PYTHON%" -B experiment_supplement\duration_stress\run_duration_stress_portable.py --archive . --workers 3 --output "%TEMP%\COMP4900_duration_rerun"
```

Use a fresh destination for a new simulation. The portable entry point checks seed disjointness using the named evidence tables inside the paper archive. It also verifies the recorded protocol, evaluator, scheduler, model index and original runner hashes before regenerating archived summaries. The historical `run_duration_stress.py` is retained byte-for-byte because the result lock names its hash. The included `audit.json` retains the historical count of searched tables. A regenerated audit counts the explicitly named archive tables.
