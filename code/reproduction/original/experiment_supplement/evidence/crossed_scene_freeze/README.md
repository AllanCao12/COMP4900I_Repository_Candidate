# Crossed scene and freeze-stream follow-up

All 20 unified checkpoints are fixed. The test uses a 20% freeze-start probability per eligible step and the same 450-step deadline. The first 50 primary cases and all 50 second-panel cases supply the diagonal cells. The two off-diagonal cells pair scene seeds from one panel with freeze seeds from the other at the same within-panel index.

| Cell | Scene seeds | Freeze seeds | Episodes per checkpoint |
| --- | --- | --- | ---: |
| PP | Primary first 50 | Primary first 50 | 50 |
| PS | Primary first 50 | Second panel | 50 |
| SP | Second panel | Primary first 50 | 50 |
| SS | Second panel | Second panel | 50 |

The 4,000 episodes include 2,000 newly evaluated cases. Each scene seed is evaluated against two freeze streams. Each freeze stream also runs against two scene seeds. The fit-level success contrasts retain the five original training replicates. The recorded scene and freeze source shifts describe these particular matched panels. Individual seeds were paired by index across the two sources.

The main results report B−A and D−C for each cell. The scene-source shift averages the change from primary to second scenes at each freeze source. The freeze-source shift averages the change from primary to second freeze streams at each scene source. The source interaction is the difference between the two conditional shifts.

## Reproduce

The runner expects the archive's Python environment. It detects the archive when this supplement sits inside it or next to it. Use `--archive` to set a different location and `--output` to select the run or summary directory.

Run from the complete paper archive with the supplement stored under `experiment_supplement`:

```text
python -B experiment_supplement\code\analysis\evaluate_crossed_scene_freeze.py --archive . --preflight
python -B experiment_supplement\code\analysis\evaluate_crossed_scene_freeze.py --archive . --workers 5 --output .\crossed_rerun
python -B experiment_supplement\code\analysis\evaluate_crossed_scene_freeze.py --archive . --summarize-only
```

The runner checks checkpoint and config hashes before evaluating. It verifies the episode keys and compares the logged event starts and active robot identities up to each episode's stopping time for all realizations of each common freeze stream.

### Interrupted SP jobs

The first evaluations recorded all 1,000 PS and 714 of 1,000 SP episodes before the jobs stopped. The recovery script verified the prefixes, then evaluated the 286 remaining method/seed indices from the same checkpoint and scene/freeze seeds. The untouched original SP directories are in `results/SP`, exact suffix jobs are in `results/recovery/suffix`, and the combined SP records are in `results/recovery/assembled`. The combined manifests identify both original and suffix files and record their SHA-256 hashes. Suffix-local episode indices are shifted to their original panel indices during assembly.

The main summary command automatically uses the assembled SP records. To reconstruct them from the retained prefix and suffix files, run:

```text
python -B experiment_supplement\code\analysis\recover_crossed_scene_freeze.py --archive . --assemble-only
```
