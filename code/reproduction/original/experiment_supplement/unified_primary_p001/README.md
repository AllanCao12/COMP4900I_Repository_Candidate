# Unified primary-panel evaluation at a 1% freeze-start probability

This follow-up evaluates the 1% test condition from the original project plan. It uses all 20 fixed unified checkpoints and all 100 original primary scene/freeze pairs, for 2,000 evaluations. No policy updates or checkpoint selection occur. The historical tuned comparison remains at its original four test rates. The unified checkpoints and original results predate this follow-up.

The locked protocol records the exact checkpoint set, common primary-panel seed offsets, 450-step deadline, five-step freeze duration, deterministic CPU evaluator and contrasts. A 1% freeze-start probability applies to eligible steps. The frozen-step fraction measures how much of an episode had an agent's action overridden.

The runner and analyzer resolve the historical primary-protocol reference to the [original unified protocol](../../evidence/raw_evaluations/unified_original/protocol.json) stored beside its raw evaluations. Both verify the original SHA-256 digest.

Use the complete paper archive's Python 3.11 environment with CPU PyTorch 2.9.1 and its pinned dependencies. From this directory, set `ARCHIVE` to the path of the complete archive and `BALANCE_PYTHON` to the corresponding Python executable. Use trusted checkpoint and configuration files. Run in Windows CMD.

```cmd
"%BALANCE_PYTHON%" -B run_primary_p001.py "%ARCHIVE%" "%TEMP%\COMP4900_p001_rerun" --workers 2
"%BALANCE_PYTHON%" -B analyze_primary_p001.py "%ARCHIVE%" .\results "%TEMP%\COMP4900_p001_recomputed_summary"
```

The runner accepts up to four one-thread workers. It verifies the archived protocols, model index, checkpoint/configuration hashes and unified source hashes. Each completed job writes the model's raw `episodes.csv`, `recoveries.csv`, `manifest.json` and evaluator summaries under `results/<method><seed>/test`. Uncommitted attempt directories are retained separately and excluded from analysis. When restarting the runner in the same directory, completed jobs are retained and incomplete jobs start over from the fixed evaluation seed list.

The analysis verifies raw manifest counts and training signatures, checks realized freeze events against episode lengths and matches event start steps and robot IDs for the same stream up to the earlier stopping time. It reports outcomes, native team return, observed frozen-step fraction, and paired B−A and D−C success contrasts across the five training seeds.
