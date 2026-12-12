# Experiment supplement file guide

This guide indexes **1,697 experiment files** in 13 folders. Each file has its own link and description. Within a section, the subfolder name identifies the run, model, seed, or test condition for its files.

Start with the [project report](../report/COMP4900_Project_Report.html) for the findings or the [archive README](../README.md) for the environment and reproduction commands. For the final comparison tables, see the [seven-seed analysis](factorial_completion/ANALYSIS.md) and the [payload results](payload_stress/README.md).

## Experiment index

| Folder | Purpose | Files |
| --- | --- | ---: |
| [factorial_completion](#factorial_completion) | Final seven-seed comparisons | 519 |
| [payload_stress](#payload_stress) | Heavier-payload comparison | 56 |
| [horizon_diagnostic](#horizon_diagnostic) | 450- and 500-step deadline comparison | 68 |
| [capacity_control](#capacity_control) | Parameter-matched input controls | 234 |
| [independent_replication](#independent_replication) | Two additional training seeds | 211 |
| [uncertainty_audit](#uncertainty_audit) | Paired uncertainty analysis | 7 |
| [actor_mask_count](#actor_mask_count) | Count-matched actor-loss control | 79 |
| [duration_stress](#duration_stress) | Five- and ten-step freeze comparison | 80 |
| [isolated_freeze](#isolated_freeze) | Single scheduled freeze and sham replays | 73 |
| [isolated_timing_holdout](#isolated_timing_holdout) | Held-out scheduled freeze timings | 69 |
| [unified_primary_p001](#unified_primary_p001) | 1% freeze-start evaluation | 169 |
| [evidence](#evidence) | Crossed layout and freeze-stream records | 130 |
| [code](#code) | Crossed-evaluation and recovery scripts | 2 |

## factorial_completion

Completes the seven-seed factorial and matched-input comparisons, reuses archived fits and evaluations where possible, and adds the C and CN fits at seeds 5 and 6. The fresh test panel uses 30 new matched cases at a 20% freeze-start probability.

Start with [README.md](factorial_completion/README.md), [protocol.json](factorial_completion/protocol.json), [ANALYSIS.md](factorial_completion/ANALYSIS.md), [analysis/headline.csv](factorial_completion/analysis/headline.csv), [audit_summary.json](factorial_completion/audit_summary.json).

### Top-level files

| File | What it contains |
| --- | --- |
| [ANALYSIS.md](factorial_completion/ANALYSIS.md) | Documents the panel sizes, case pairing, outcome metrics, bootstrap ranges, and commands to reproduce the analysis. |
| [assemble_factorial.py](factorial_completion/assemble_factorial.py) | Joins archived and new evaluation records, validates case and freeze-stream pairing, and rebuilds the seven-seed summary and contrast tables. |
| [audit_completion.py](factorial_completion/audit_completion.py) | Checks the new evaluation branches and matched freeze prefixes, verifies the D primary-panel unions, and checks the imported training logs. |
| [audit_summary.json](factorial_completion/audit_summary.json) | Records the completed audit of 52 new branches, 2,460 matched schedule prefixes, and the added checkpoints. |
| [control.py](factorial_completion/control.py) | Trains or evaluates the matched-capacity control that fills teammate input slots with native-derived ball and beam observations. |
| [evaluate_completion.py](factorial_completion/evaluate_completion.py) | Imports the added fitted policies, runs or audits the locked evaluation matrix, and records the source and hashes for each new branch. |
| [protocol.json](factorial_completion/protocol.json) | Records the locked training recipe, checkpoints and test panel design, including seed offsets and freeze-start conditions. |
| [README.md](factorial_completion/README.md) | Explains the comparison matrix, checkpoint sources, rerun commands, and how to refit the four added checkpoints. |
| [train_completion.py](factorial_completion/train_completion.py) | Runs four full-budget training jobs for C and its matched-input control CN at seeds 5 and 6. |

### analysis

| File | What it contains |
| --- | --- |
| [absolute_by_seed.csv](factorial_completion/analysis/absolute_by_seed.csv) | Reports those absolute outcome and exposure statistics for each training seed before averaging. |
| [absolute_summary.csv](factorial_completion/analysis/absolute_summary.csv) | Reports outcome counts and rates, mean return, and mean freeze exposure averaged across fits for each model, panel, and test condition. |
| [assembled_episodes.csv](factorial_completion/analysis/assembled_episodes.csv) | Contains the 12,460 matched analysis rows with model labels, outcomes, case and freeze seeds, and source file paths. |
| [audit.json](factorial_completion/analysis/audit.json) | Records input hashes, episode counts by source, bootstrap settings, and validation checks for the assembled analysis. |
| [headline.csv](factorial_completion/analysis/headline.csv) | Extracts the principal success contrasts with individual seed effects, five-seed, two-seed and seven-seed means, and joint exploratory ranges. |
| [paired_by_seed.csv](factorial_completion/analysis/paired_by_seed.csv) | Reports the paired differences for each fitted training seed and test panel. |
| [paired_contrasts.csv](factorial_completion/analysis/paired_contrasts.csv) | Reports paired differences for success, floor contact, timeout, and return, with exploratory bootstrap ranges. |

### evaluation

| File | What it contains |
| --- | --- |
| [A0_fresh.log](factorial_completion/evaluation/A0_fresh.log) | Console log for the A0 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [A1_fresh.log](factorial_completion/evaluation/A1_fresh.log) | Console log for the A1 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [A2_fresh.log](factorial_completion/evaluation/A2_fresh.log) | Console log for the A2 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [A3_fresh.log](factorial_completion/evaluation/A3_fresh.log) | Console log for the A3 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [A4_fresh.log](factorial_completion/evaluation/A4_fresh.log) | Console log for the A4 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [A5_fresh.log](factorial_completion/evaluation/A5_fresh.log) | Console log for the A5 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [A6_fresh.log](factorial_completion/evaluation/A6_fresh.log) | Console log for the A6 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B0_fresh.log](factorial_completion/evaluation/B0_fresh.log) | Console log for the B0 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B1_fresh.log](factorial_completion/evaluation/B1_fresh.log) | Console log for the B1 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B2_fresh.log](factorial_completion/evaluation/B2_fresh.log) | Console log for the B2 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B3_fresh.log](factorial_completion/evaluation/B3_fresh.log) | Console log for the B3 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B4_fresh.log](factorial_completion/evaluation/B4_fresh.log) | Console log for the B4 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B5_fresh.log](factorial_completion/evaluation/B5_fresh.log) | Console log for the B5 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [B6_fresh.log](factorial_completion/evaluation/B6_fresh.log) | Console log for the B6 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C0_fresh.log](factorial_completion/evaluation/C0_fresh.log) | Console log for the C0 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C1_fresh.log](factorial_completion/evaluation/C1_fresh.log) | Console log for the C1 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C2_fresh.log](factorial_completion/evaluation/C2_fresh.log) | Console log for the C2 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C3_fresh.log](factorial_completion/evaluation/C3_fresh.log) | Console log for the C3 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C4_fresh.log](factorial_completion/evaluation/C4_fresh.log) | Console log for the C4 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C5_fresh.log](factorial_completion/evaluation/C5_fresh.log) | Console log for the C5 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C5_primary.log](factorial_completion/evaluation/C5_primary.log) | Console log for the C5 evaluation on 100 primary-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [C5_second.log](factorial_completion/evaluation/C5_second.log) | Console log for the C5 evaluation on 50 second-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [C6_fresh.log](factorial_completion/evaluation/C6_fresh.log) | Console log for the C6 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [C6_primary.log](factorial_completion/evaluation/C6_primary.log) | Console log for the C6 evaluation on 100 primary-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [C6_second.log](factorial_completion/evaluation/C6_second.log) | Console log for the C6 evaluation on 50 second-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [CN0_fresh.log](factorial_completion/evaluation/CN0_fresh.log) | Console log for the CN0 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN1_fresh.log](factorial_completion/evaluation/CN1_fresh.log) | Console log for the CN1 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN2_fresh.log](factorial_completion/evaluation/CN2_fresh.log) | Console log for the CN2 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN3_fresh.log](factorial_completion/evaluation/CN3_fresh.log) | Console log for the CN3 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN4_fresh.log](factorial_completion/evaluation/CN4_fresh.log) | Console log for the CN4 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN5_fresh.log](factorial_completion/evaluation/CN5_fresh.log) | Console log for the CN5 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN5_primary_first50.log](factorial_completion/evaluation/CN5_primary_first50.log) | Console log for the CN5 evaluation on the first 50 primary-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [CN5_second.log](factorial_completion/evaluation/CN5_second.log) | Console log for the CN5 evaluation on 50 second-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [CN6_fresh.log](factorial_completion/evaluation/CN6_fresh.log) | Console log for the CN6 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [CN6_primary_first50.log](factorial_completion/evaluation/CN6_primary_first50.log) | Console log for the CN6 evaluation on the first 50 primary-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [CN6_second.log](factorial_completion/evaluation/CN6_second.log) | Console log for the CN6 evaluation on 50 second-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [D0_fresh.log](factorial_completion/evaluation/D0_fresh.log) | Console log for the D0 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D1_fresh.log](factorial_completion/evaluation/D1_fresh.log) | Console log for the D1 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D2_fresh.log](factorial_completion/evaluation/D2_fresh.log) | Console log for the D2 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D3_fresh.log](factorial_completion/evaluation/D3_fresh.log) | Console log for the D3 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D4_fresh.log](factorial_completion/evaluation/D4_fresh.log) | Console log for the D4 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D5_fresh.log](factorial_completion/evaluation/D5_fresh.log) | Console log for the D5 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D5_primary_suffix50.log](factorial_completion/evaluation/D5_primary_suffix50.log) | Console log for the D5 evaluation on the final 50 primary-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [D6_fresh.log](factorial_completion/evaluation/D6_fresh.log) | Console log for the D6 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [D6_primary_suffix50.log](factorial_completion/evaluation/D6_primary_suffix50.log) | Console log for the D6 evaluation on the final 50 primary-panel cases at each of the 0% and 20% freeze-start probabilities. |
| [DN0_fresh.log](factorial_completion/evaluation/DN0_fresh.log) | Console log for the DN0 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [DN1_fresh.log](factorial_completion/evaluation/DN1_fresh.log) | Console log for the DN1 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [DN2_fresh.log](factorial_completion/evaluation/DN2_fresh.log) | Console log for the DN2 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [DN3_fresh.log](factorial_completion/evaluation/DN3_fresh.log) | Console log for the DN3 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [DN4_fresh.log](factorial_completion/evaluation/DN4_fresh.log) | Console log for the DN4 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [DN5_fresh.log](factorial_completion/evaluation/DN5_fresh.log) | Console log for the DN5 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [DN6_fresh.log](factorial_completion/evaluation/DN6_fresh.log) | Console log for the DN6 evaluation on 30 fresh-panel episodes at a 20% freeze-start probability. |
| [fresh_layout_audit.json](factorial_completion/evaluation/fresh_layout_audit.json) | Checks that the 30 new starting layouts and freeze streams do not duplicate the archived case seeds. |

### evaluation/A0

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A0/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A0/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A0/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A0/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A0/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A0/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A0/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A0/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A1

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A1/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A1/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A1/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A1/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A1/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A1/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A1/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A1/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A2

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A2/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A2/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A2/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A2/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A2/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A2/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A2/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A2/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A3

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A3/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A3/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A3/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A3/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A3/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A3/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A3/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A3/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A4

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A4/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A4/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A4/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A4/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A4/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A4/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A4/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A4/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A5

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A5/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A5/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A5/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A5/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A5/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A5/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A5/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A5/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A6

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/A6/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/A6/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/A6/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/A6/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/A6/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/A6/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/A6/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/A6/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B0

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B0/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B0/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B0/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B0/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B0/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B0/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B0/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B0/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B1

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B1/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B1/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B1/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B1/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B1/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B1/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B1/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B1/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B2

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B2/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B2/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B2/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B2/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B2/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B2/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B2/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B2/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B3

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B3/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B3/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B3/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B3/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B3/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B3/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B3/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B3/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B4

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B4/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B4/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B4/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B4/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B4/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B4/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B4/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B4/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B5

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B5/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B5/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B5/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B5/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B5/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B5/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B5/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B5/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B6

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/B6/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/B6/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/B6/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/B6/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/B6/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/B6/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/B6/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/B6/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C0

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C0/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C0/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C0/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C0/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C0/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C0/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C0/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C0/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C1

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C1/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C1/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C1/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C1/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C1/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C1/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C1/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C1/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C2

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C2/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C2/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C2/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C2/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C2/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C2/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C2/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C2/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C3

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C3/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C3/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C3/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C3/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C3/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C3/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C3/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C3/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C4

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C4/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C4/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C4/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C4/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C4/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C4/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C4/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C4/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C5

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C5/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C5/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C5/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C5/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C5/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C5/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C5/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C5/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary/provenance.json](factorial_completion/evaluation/C5/primary/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [primary/test/across_seed_summary.csv](factorial_completion/evaluation/C5/primary/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/test/episodes.csv](factorial_completion/evaluation/C5/primary/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/test/manifest.json](factorial_completion/evaluation/C5/primary/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/test/per_run_summary.csv](factorial_completion/evaluation/C5/primary/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/test/performance.pdf](factorial_completion/evaluation/C5/primary/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary/test/performance.png](factorial_completion/evaluation/C5/primary/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary/test/recoveries.csv](factorial_completion/evaluation/C5/primary/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/provenance.json](factorial_completion/evaluation/C5/second/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [second/test/across_seed_summary.csv](factorial_completion/evaluation/C5/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](factorial_completion/evaluation/C5/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](factorial_completion/evaluation/C5/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](factorial_completion/evaluation/C5/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](factorial_completion/evaluation/C5/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](factorial_completion/evaluation/C5/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](factorial_completion/evaluation/C5/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/C6

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/C6/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/C6/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/C6/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/C6/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/C6/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/C6/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/C6/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/C6/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary/provenance.json](factorial_completion/evaluation/C6/primary/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [primary/test/across_seed_summary.csv](factorial_completion/evaluation/C6/primary/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/test/episodes.csv](factorial_completion/evaluation/C6/primary/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/test/manifest.json](factorial_completion/evaluation/C6/primary/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/test/per_run_summary.csv](factorial_completion/evaluation/C6/primary/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/test/performance.pdf](factorial_completion/evaluation/C6/primary/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary/test/performance.png](factorial_completion/evaluation/C6/primary/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary/test/recoveries.csv](factorial_completion/evaluation/C6/primary/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/provenance.json](factorial_completion/evaluation/C6/second/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [second/test/across_seed_summary.csv](factorial_completion/evaluation/C6/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](factorial_completion/evaluation/C6/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](factorial_completion/evaluation/C6/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](factorial_completion/evaluation/C6/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](factorial_completion/evaluation/C6/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](factorial_completion/evaluation/C6/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](factorial_completion/evaluation/C6/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN0

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN0/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN0/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN0/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN0/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN0/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN0/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN0/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN0/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN1

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN1/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN1/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN1/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN1/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN1/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN1/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN1/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN1/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN2

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN2/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN2/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN2/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN2/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN2/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN2/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN2/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN2/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN3

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN3/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN3/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN3/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN3/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN3/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN3/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN3/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN3/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN4

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN4/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN4/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN4/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN4/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN4/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN4/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN4/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN4/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN5

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN5/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN5/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN5/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN5/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN5/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN5/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN5/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN5/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary_first50/provenance.json](factorial_completion/evaluation/CN5/primary_first50/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [primary_first50/test/across_seed_summary.csv](factorial_completion/evaluation/CN5/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](factorial_completion/evaluation/CN5/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](factorial_completion/evaluation/CN5/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](factorial_completion/evaluation/CN5/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](factorial_completion/evaluation/CN5/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](factorial_completion/evaluation/CN5/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](factorial_completion/evaluation/CN5/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/provenance.json](factorial_completion/evaluation/CN5/second/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [second/test/across_seed_summary.csv](factorial_completion/evaluation/CN5/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](factorial_completion/evaluation/CN5/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](factorial_completion/evaluation/CN5/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](factorial_completion/evaluation/CN5/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](factorial_completion/evaluation/CN5/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](factorial_completion/evaluation/CN5/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](factorial_completion/evaluation/CN5/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/CN6

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/CN6/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/CN6/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/CN6/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/CN6/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/CN6/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/CN6/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/CN6/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/CN6/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary_first50/provenance.json](factorial_completion/evaluation/CN6/primary_first50/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [primary_first50/test/across_seed_summary.csv](factorial_completion/evaluation/CN6/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](factorial_completion/evaluation/CN6/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](factorial_completion/evaluation/CN6/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](factorial_completion/evaluation/CN6/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](factorial_completion/evaluation/CN6/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](factorial_completion/evaluation/CN6/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](factorial_completion/evaluation/CN6/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/provenance.json](factorial_completion/evaluation/CN6/second/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [second/test/across_seed_summary.csv](factorial_completion/evaluation/CN6/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](factorial_completion/evaluation/CN6/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](factorial_completion/evaluation/CN6/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](factorial_completion/evaluation/CN6/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](factorial_completion/evaluation/CN6/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](factorial_completion/evaluation/CN6/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](factorial_completion/evaluation/CN6/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D0

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D0/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D0/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D0/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D0/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D0/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D0/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D0/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D0/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D1

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D1/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D1/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D1/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D1/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D1/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D1/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D1/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D1/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D2

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D2/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D2/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D2/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D2/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D2/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D2/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D2/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D2/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D3

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D3/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D3/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D3/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D3/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D3/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D3/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D3/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D3/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D4

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D4/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D4/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D4/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D4/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D4/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D4/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D4/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D4/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D5

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D5/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D5/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D5/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D5/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D5/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D5/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D5/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D5/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary_suffix50/provenance.json](factorial_completion/evaluation/D5/primary_suffix50/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [primary_suffix50/test/across_seed_summary.csv](factorial_completion/evaluation/D5/primary_suffix50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_suffix50/test/episodes.csv](factorial_completion/evaluation/D5/primary_suffix50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_suffix50/test/manifest.json](factorial_completion/evaluation/D5/primary_suffix50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_suffix50/test/per_run_summary.csv](factorial_completion/evaluation/D5/primary_suffix50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_suffix50/test/performance.pdf](factorial_completion/evaluation/D5/primary_suffix50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_suffix50/test/performance.png](factorial_completion/evaluation/D5/primary_suffix50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_suffix50/test/recoveries.csv](factorial_completion/evaluation/D5/primary_suffix50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D6

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/D6/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/D6/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/D6/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/D6/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/D6/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/D6/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/D6/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/D6/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary_suffix50/provenance.json](factorial_completion/evaluation/D6/primary_suffix50/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [primary_suffix50/test/across_seed_summary.csv](factorial_completion/evaluation/D6/primary_suffix50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_suffix50/test/episodes.csv](factorial_completion/evaluation/D6/primary_suffix50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_suffix50/test/manifest.json](factorial_completion/evaluation/D6/primary_suffix50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_suffix50/test/per_run_summary.csv](factorial_completion/evaluation/D6/primary_suffix50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_suffix50/test/performance.pdf](factorial_completion/evaluation/D6/primary_suffix50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_suffix50/test/performance.png](factorial_completion/evaluation/D6/primary_suffix50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_suffix50/test/recoveries.csv](factorial_completion/evaluation/D6/primary_suffix50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN0

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN0/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN0/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN0/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN0/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN0/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN0/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN0/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN0/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN1

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN1/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN1/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN1/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN1/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN1/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN1/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN1/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN1/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN2

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN2/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN2/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN2/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN2/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN2/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN2/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN2/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN2/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN3

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN3/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN3/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN3/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN3/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN3/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN3/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN3/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN3/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN4

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN4/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN4/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN4/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN4/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN4/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN4/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN4/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN4/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN5

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN5/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN5/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN5/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN5/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN5/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN5/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN5/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN5/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/DN6

| File | What it contains |
| --- | --- |
| [fresh/provenance.json](factorial_completion/evaluation/DN6/fresh/provenance.json) | Links this evaluation branch to the exact checkpoint, configuration, source code, protocol, and raw evaluation hashes. |
| [fresh/test/across_seed_summary.csv](factorial_completion/evaluation/DN6/fresh/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [fresh/test/episodes.csv](factorial_completion/evaluation/DN6/fresh/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [fresh/test/manifest.json](factorial_completion/evaluation/DN6/fresh/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [fresh/test/per_run_summary.csv](factorial_completion/evaluation/DN6/fresh/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [fresh/test/performance.pdf](factorial_completion/evaluation/DN6/fresh/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [fresh/test/performance.png](factorial_completion/evaluation/DN6/fresh/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [fresh/test/recoveries.csv](factorial_completion/evaluation/DN6/fresh/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### models

| File | What it contains |
| --- | --- |
| [C5/checkpoint_audit.json](factorial_completion/models/C5/checkpoint_audit.json) | Records checkpoint and configuration hashes, actor parameter count, input type, and training recipe and update checks for this fit. |
| [C5/checkpoints/checkpoint_4096000.pt](factorial_completion/models/C5/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C5/config.pkl](factorial_completion/models/C5/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C5/gae_batches.csv](factorial_completion/models/C5/gae_batches.csv) | Logs initial and refreshed generalized advantage estimates and actor and critic update counts per training iteration. |
| [C5/learning_curve.csv](factorial_completion/models/C5/learning_curve.csv) | Tracks return, completion rates, freeze exposure, and balance metrics throughout training. |
| [C5/learning_rate.csv](factorial_completion/models/C5/learning_rate.csv) | Records the learning rate for each optimizer parameter group over training. |
| [C5/train.log](factorial_completion/models/C5/train.log) | Console output from the corresponding C or CN training job. |
| [C5/training_invariants.csv](factorial_completion/models/C5/training_invariants.csv) | Records algorithm settings such as gamma, GAE lambda, entropy weight, clipping, and advantage normalization at training checkpoints. |
| [C6/checkpoint_audit.json](factorial_completion/models/C6/checkpoint_audit.json) | Records checkpoint and configuration hashes, actor parameter count, input type, and training recipe and update checks for this fit. |
| [C6/checkpoints/checkpoint_4096000.pt](factorial_completion/models/C6/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C6/config.pkl](factorial_completion/models/C6/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C6/gae_batches.csv](factorial_completion/models/C6/gae_batches.csv) | Logs initial and refreshed generalized advantage estimates and actor and critic update counts per training iteration. |
| [C6/learning_curve.csv](factorial_completion/models/C6/learning_curve.csv) | Tracks return, completion rates, freeze exposure, and balance metrics throughout training. |
| [C6/learning_rate.csv](factorial_completion/models/C6/learning_rate.csv) | Records the learning rate for each optimizer parameter group over training. |
| [C6/train.log](factorial_completion/models/C6/train.log) | Console output from the corresponding C or CN training job. |
| [C6/training_invariants.csv](factorial_completion/models/C6/training_invariants.csv) | Records algorithm settings such as gamma, GAE lambda, entropy weight, clipping, and advantage normalization at training checkpoints. |
| [CN5/checkpoint_audit.json](factorial_completion/models/CN5/checkpoint_audit.json) | Records checkpoint and configuration hashes, actor parameter count, input type, and training recipe and update checks for this fit. |
| [CN5/checkpoints/checkpoint_4096000.pt](factorial_completion/models/CN5/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [CN5/config.pkl](factorial_completion/models/CN5/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [CN5/gae_batches.csv](factorial_completion/models/CN5/gae_batches.csv) | Logs initial and refreshed generalized advantage estimates and actor and critic update counts per training iteration. |
| [CN5/learning_curve.csv](factorial_completion/models/CN5/learning_curve.csv) | Tracks return, completion rates, freeze exposure, and balance metrics throughout training. |
| [CN5/learning_rate.csv](factorial_completion/models/CN5/learning_rate.csv) | Records the learning rate for each optimizer parameter group over training. |
| [CN5/observation_control.json](factorial_completion/models/CN5/observation_control.json) | Records the native-derived input transform, model size, training budget, runtime, and hashes for this CN fit. |
| [CN5/train.log](factorial_completion/models/CN5/train.log) | Console output from the corresponding C or CN training job. |
| [CN5/training_invariants.csv](factorial_completion/models/CN5/training_invariants.csv) | Records algorithm settings such as gamma, GAE lambda, entropy weight, clipping, and advantage normalization at training checkpoints. |
| [CN6/checkpoint_audit.json](factorial_completion/models/CN6/checkpoint_audit.json) | Records checkpoint and configuration hashes, actor parameter count, input type, and training recipe and update checks for this fit. |
| [CN6/checkpoints/checkpoint_4096000.pt](factorial_completion/models/CN6/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [CN6/config.pkl](factorial_completion/models/CN6/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [CN6/gae_batches.csv](factorial_completion/models/CN6/gae_batches.csv) | Logs initial and refreshed generalized advantage estimates and actor and critic update counts per training iteration. |
| [CN6/learning_curve.csv](factorial_completion/models/CN6/learning_curve.csv) | Tracks return, completion rates, freeze exposure, and balance metrics throughout training. |
| [CN6/learning_rate.csv](factorial_completion/models/CN6/learning_rate.csv) | Records the learning rate for each optimizer parameter group over training. |
| [CN6/observation_control.json](factorial_completion/models/CN6/observation_control.json) | Records the native-derived input transform, model size, training budget, runtime, and hashes for this CN fit. |
| [CN6/train.log](factorial_completion/models/CN6/train.log) | Console output from the corresponding C or CN training job. |
| [CN6/training_invariants.csv](factorial_completion/models/CN6/training_invariants.csv) | Records algorithm settings such as gamma, GAE lambda, entropy weight, clipping, and advantage normalization at training checkpoints. |


## payload_stress

Tests how changing the payload mass from 5 to 6.25 affects fixed D policies with real or native-derived inputs on matched second-panel cases.

Start with [README.md](payload_stress/README.md), [protocol.json](payload_stress/protocol.json), [results/by_mass.csv](payload_stress/results/by_mass.csv), [results/outcome_transitions_pooled.csv](payload_stress/results/outcome_transitions_pooled.csv).

### Top-level files

| File | What it contains |
| --- | --- |
| [check_payload.py](payload_stress/check_payload.py) | Independently audits the source hashes, episode identities, initial states, event logs, transition counts, and reported contrasts. |
| [protocol.json](payload_stress/protocol.json) | Locked model and case selection, payload masses, freeze settings, outcomes, and replay requirements. |
| [README.md](payload_stress/README.md) | Payload test design, pairing and integrity checks, result tables, and commands for rerunning or summarizing the experiment. |
| [run_payload.py](payload_stress/run_payload.py) | Runs heavier-payload evaluations and reference replays, checks matching conditions, and rebuilds the result tables. |

### results

| File | What it contains |
| --- | --- |
| [by_mass.csv](payload_stress/results/by_mass.csv) | Pooled success, floor failure, timeout, return, and exposure for each input design and payload mass. |
| [manifest.json](payload_stress/results/manifest.json) | Experiment-level completion record with protocol and source hashes, episode totals, and freeze-prefix checks. |
| [mean_contrasts.csv](payload_stress/results/mean_contrasts.csv) | Mean real-minus-native-derived differences in outcome rates and return at each payload mass. |
| [native_derived_0/episodes.csv](payload_stress/results/native_derived_0/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_0/freeze_events.csv](payload_stress/results/native_derived_0/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_0/provenance.json](payload_stress/results/native_derived_0/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [native_derived_1/episodes.csv](payload_stress/results/native_derived_1/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_1/freeze_events.csv](payload_stress/results/native_derived_1/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_1/provenance.json](payload_stress/results/native_derived_1/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [native_derived_2/episodes.csv](payload_stress/results/native_derived_2/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_2/freeze_events.csv](payload_stress/results/native_derived_2/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_2/provenance.json](payload_stress/results/native_derived_2/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [native_derived_3/episodes.csv](payload_stress/results/native_derived_3/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_3/freeze_events.csv](payload_stress/results/native_derived_3/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_3/provenance.json](payload_stress/results/native_derived_3/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [native_derived_4/episodes.csv](payload_stress/results/native_derived_4/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_4/freeze_events.csv](payload_stress/results/native_derived_4/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_4/provenance.json](payload_stress/results/native_derived_4/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [native_derived_5/episodes.csv](payload_stress/results/native_derived_5/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_5/freeze_events.csv](payload_stress/results/native_derived_5/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_5/provenance.json](payload_stress/results/native_derived_5/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [native_derived_6/episodes.csv](payload_stress/results/native_derived_6/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [native_derived_6/freeze_events.csv](payload_stress/results/native_derived_6/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [native_derived_6/provenance.json](payload_stress/results/native_derived_6/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [outcome_transitions_by_seed.csv](payload_stress/results/outcome_transitions_by_seed.csv) | Counts of paired outcome changes for each training seed when mass or input design changes. |
| [outcome_transitions_pooled.csv](payload_stress/results/outcome_transitions_pooled.csv) | The same paired outcome changes pooled over training seeds. |
| [paired_episodes.csv](payload_stress/results/paired_episodes.csv) | Matched archived reference and heavier-payload episode outcomes, returns, and exposure by fit and case. |
| [paired_seed_contrasts.csv](payload_stress/results/paired_seed_contrasts.csv) | Real-minus-native-derived outcome and return differences by training seed and payload mass. |
| [paired_shift_by_seed.csv](payload_stress/results/paired_shift_by_seed.csv) | Change in the real-minus-native-derived advantage when the payload mass increases, by training seed. |
| [per_fit.csv](payload_stress/results/per_fit.csv) | Outcome counts, mean return, and mean exposure by policy fit and mass. |
| [prefix_audit.csv](payload_stress/results/prefix_audit.csv) | Matched freeze prefix lengths and initial physical and actor-state hashes for each replayed case. |
| [real_0/episodes.csv](payload_stress/results/real_0/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_0/freeze_events.csv](payload_stress/results/real_0/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_0/provenance.json](payload_stress/results/real_0/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [real_1/episodes.csv](payload_stress/results/real_1/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_1/freeze_events.csv](payload_stress/results/real_1/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_1/provenance.json](payload_stress/results/real_1/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [real_2/episodes.csv](payload_stress/results/real_2/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_2/freeze_events.csv](payload_stress/results/real_2/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_2/provenance.json](payload_stress/results/real_2/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [real_3/episodes.csv](payload_stress/results/real_3/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_3/freeze_events.csv](payload_stress/results/real_3/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_3/provenance.json](payload_stress/results/real_3/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [real_4/episodes.csv](payload_stress/results/real_4/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_4/freeze_events.csv](payload_stress/results/real_4/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_4/provenance.json](payload_stress/results/real_4/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [real_5/episodes.csv](payload_stress/results/real_5/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_5/freeze_events.csv](payload_stress/results/real_5/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_5/provenance.json](payload_stress/results/real_5/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |
| [real_6/episodes.csv](payload_stress/results/real_6/episodes.csv) | Per-fit episode outcomes and initial-state checks for the heavier-payload runs and the two reference integrity replays. |
| [real_6/freeze_events.csv](payload_stress/results/real_6/freeze_events.csv) | Per-fit list of freeze start steps and affected robots for the heavier arm and reference replays. |
| [real_6/provenance.json](payload_stress/results/real_6/provenance.json) | Per-fit record of the policy and settings, reference sources, world parameters, runtime, and output hashes. |


## horizon_diagnostic

Matches 1,000 evaluations at a 500-step deadline to their archived 450-step runs across two panels, using the same 20 fixed policies and scene and freeze seeds.

Start with [README.md](horizon_diagnostic/README.md), [protocol.json](horizon_diagnostic/protocol.json), [results/overall.csv](horizon_diagnostic/results/overall.csv), [results/matched_episodes.csv](horizon_diagnostic/results/matched_episodes.csv).

### Top-level files

| File | What it contains |
| --- | --- |
| [protocol.json](horizon_diagnostic/protocol.json) | Locked panels, seed ranges, 450- and 500-step endpoints, 20% trigger rate, five-step freezes, and replay-validation rules. |
| [README.md](horizon_diagnostic/README.md) | Study design, original endpoint counts, validation checks, and commands for smoke tests, full evaluations, and summary generation. |
| [run_horizon_diagnostic.py](horizon_diagnostic/run_horizon_diagnostic.py) | Runs and summarizes the matched deadline extension. Verifies archived outcomes, rewards, frozen-step counts, and freeze-event prefixes. |

### results

| File | What it contains |
| --- | --- |
| [matched_episodes.csv](horizon_diagnostic/results/matched_episodes.csv) | Case-by-case comparison of archived 450-step and extended 500-step outcomes and replay checks. |
| [overall.csv](horizon_diagnostic/results/overall.csv) | Counts how the original 450-step timeouts ended by step 500, pooled over both panels. |
| [per_panel.csv](horizon_diagnostic/results/per_panel.csv) | Archived outcomes and timeout transitions by primary or second panel, pooled over methods and seeds. |
| [per_panel_method.csv](horizon_diagnostic/results/per_panel_method.csv) | Archived outcomes and transitions from timeout to success, floor contact, or continued timeout by panel and method. |
| [per_seed.csv](horizon_diagnostic/results/per_seed.csv) | Archived outcomes and timeout transitions by panel, method, and training seed. |
| [primary/seed_0/test/across_seed_summary.csv](horizon_diagnostic/results/primary/seed_0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/seed_0/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/primary/seed_0/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [primary/seed_0/test/episodes.csv](horizon_diagnostic/results/primary/seed_0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/seed_0/test/manifest.json](horizon_diagnostic/results/primary/seed_0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/seed_0/test/per_run_summary.csv](horizon_diagnostic/results/primary/seed_0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/seed_0/test/recoveries.csv](horizon_diagnostic/results/primary/seed_0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary/seed_1/test/across_seed_summary.csv](horizon_diagnostic/results/primary/seed_1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/seed_1/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/primary/seed_1/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [primary/seed_1/test/episodes.csv](horizon_diagnostic/results/primary/seed_1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/seed_1/test/manifest.json](horizon_diagnostic/results/primary/seed_1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/seed_1/test/per_run_summary.csv](horizon_diagnostic/results/primary/seed_1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/seed_1/test/recoveries.csv](horizon_diagnostic/results/primary/seed_1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary/seed_2/test/across_seed_summary.csv](horizon_diagnostic/results/primary/seed_2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/seed_2/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/primary/seed_2/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [primary/seed_2/test/episodes.csv](horizon_diagnostic/results/primary/seed_2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/seed_2/test/manifest.json](horizon_diagnostic/results/primary/seed_2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/seed_2/test/per_run_summary.csv](horizon_diagnostic/results/primary/seed_2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/seed_2/test/recoveries.csv](horizon_diagnostic/results/primary/seed_2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary/seed_3/test/across_seed_summary.csv](horizon_diagnostic/results/primary/seed_3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/seed_3/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/primary/seed_3/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [primary/seed_3/test/episodes.csv](horizon_diagnostic/results/primary/seed_3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/seed_3/test/manifest.json](horizon_diagnostic/results/primary/seed_3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/seed_3/test/per_run_summary.csv](horizon_diagnostic/results/primary/seed_3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/seed_3/test/recoveries.csv](horizon_diagnostic/results/primary/seed_3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [primary/seed_4/test/across_seed_summary.csv](horizon_diagnostic/results/primary/seed_4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary/seed_4/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/primary/seed_4/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [primary/seed_4/test/episodes.csv](horizon_diagnostic/results/primary/seed_4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary/seed_4/test/manifest.json](horizon_diagnostic/results/primary/seed_4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary/seed_4/test/per_run_summary.csv](horizon_diagnostic/results/primary/seed_4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary/seed_4/test/recoveries.csv](horizon_diagnostic/results/primary/seed_4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/seed_0/test/across_seed_summary.csv](horizon_diagnostic/results/second/seed_0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/seed_0/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/second/seed_0/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [second/seed_0/test/episodes.csv](horizon_diagnostic/results/second/seed_0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/seed_0/test/manifest.json](horizon_diagnostic/results/second/seed_0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/seed_0/test/per_run_summary.csv](horizon_diagnostic/results/second/seed_0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/seed_0/test/recoveries.csv](horizon_diagnostic/results/second/seed_0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/seed_1/test/across_seed_summary.csv](horizon_diagnostic/results/second/seed_1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/seed_1/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/second/seed_1/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [second/seed_1/test/episodes.csv](horizon_diagnostic/results/second/seed_1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/seed_1/test/manifest.json](horizon_diagnostic/results/second/seed_1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/seed_1/test/per_run_summary.csv](horizon_diagnostic/results/second/seed_1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/seed_1/test/recoveries.csv](horizon_diagnostic/results/second/seed_1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/seed_2/test/across_seed_summary.csv](horizon_diagnostic/results/second/seed_2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/seed_2/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/second/seed_2/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [second/seed_2/test/episodes.csv](horizon_diagnostic/results/second/seed_2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/seed_2/test/manifest.json](horizon_diagnostic/results/second/seed_2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/seed_2/test/per_run_summary.csv](horizon_diagnostic/results/second/seed_2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/seed_2/test/recoveries.csv](horizon_diagnostic/results/second/seed_2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/seed_3/test/across_seed_summary.csv](horizon_diagnostic/results/second/seed_3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/seed_3/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/second/seed_3/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [second/seed_3/test/episodes.csv](horizon_diagnostic/results/second/seed_3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/seed_3/test/manifest.json](horizon_diagnostic/results/second/seed_3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/seed_3/test/per_run_summary.csv](horizon_diagnostic/results/second/seed_3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/seed_3/test/recoveries.csv](horizon_diagnostic/results/second/seed_3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/seed_4/test/across_seed_summary.csv](horizon_diagnostic/results/second/seed_4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/seed_4/test/archived_cutoff_prefix.csv](horizon_diagnostic/results/second/seed_4/test/archived_cutoff_prefix.csv) | Outcome or status, return, and frozen-step count observed by the old 450-step cutoff during each extended replay. |
| [second/seed_4/test/episodes.csv](horizon_diagnostic/results/second/seed_4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/seed_4/test/manifest.json](horizon_diagnostic/results/second/seed_4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/seed_4/test/per_run_summary.csv](horizon_diagnostic/results/second/seed_4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/seed_4/test/recoveries.csv](horizon_diagnostic/results/second/seed_4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |


## capacity_control

Compares C and D policies trained with real teammate motion against native-derived input controls with an equally sized actor. Archived C0–D4 controls encode two ball-and-beam motion vectors computed from the native observation.

Start with [README.md](capacity_control/README.md), [protocol.json](capacity_control/protocol.json), [summary/paired_contrasts.csv](capacity_control/summary/paired_contrasts.csv), [freeze_prefix_audit.json](capacity_control/freeze_prefix_audit.json).

### Top-level files

| File | What it contains |
| --- | --- |
| [analyze.py](capacity_control/analyze.py) | Combines archived original C/D outcomes with the control evaluations and writes the paired result tables. |
| [audit_checkpoints.py](capacity_control/audit_checkpoints.py) | Checks original and control checkpoint hashes, training settings, actor capacity, and completed update counts. |
| [audit_freeze_prefix.py](capacity_control/audit_freeze_prefix.py) | Verifies matched freeze streams through the earlier stopping time and reconciles frozen-step counts. |
| [checkpoint_audit.json](capacity_control/checkpoint_audit.json) | Per-fit checkpoint, configuration, and training-signature audit results for the C/D control models. |
| [control.py](capacity_control/control.py) | Implements the native-derived observation transform and provides control training and evaluation commands. |
| [freeze_prefix_audit.json](capacity_control/freeze_prefix_audit.json) | Audit of matching freeze-event prefixes and frozen-step accounting, including totals by panel. |
| [protocol.json](capacity_control/protocol.json) | Extended protocol for C/D controls at seeds 0–4, including training settings, case panels, and secondary contrasts. |
| [protocol_initial.json](capacity_control/protocol_initial.json) | Original protocol covering the first three training seeds before the extension to seeds 3 and 4. |
| [README.md](capacity_control/README.md) | Explains the matched actor design, chronology of the seed extension, and reproduction commands. |
| [runtime_check.json](capacity_control/runtime_check.json) | Short two- versus four-CPU-thread training comparison for original D seed 0, with per-tensor checkpoint differences. |
| [test_control.py](capacity_control/test_control.py) | Tests the observation transform against simulator objects and checks that actor common inputs and critic state are preserved. |

### evaluations/C0

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/C0/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/C0/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/C0/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/C0/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/C0/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/C0/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/C0/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/C0/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/C0/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/C0/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/C0/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/C0/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/C0/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/C0/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/C0/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/C1

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/C1/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/C1/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/C1/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/C1/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/C1/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/C1/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/C1/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/C1/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/C1/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/C1/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/C1/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/C1/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/C1/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/C1/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/C1/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/C2

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/C2/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/C2/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/C2/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/C2/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/C2/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/C2/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/C2/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/C2/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/C2/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/C2/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/C2/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/C2/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/C2/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/C2/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/C2/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/C3

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/C3/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/C3/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/C3/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/C3/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/C3/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/C3/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/C3/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/C3/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/C3/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/C3/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/C3/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/C3/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/C3/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/C3/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/C3/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/C4

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/C4/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/C4/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/C4/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/C4/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/C4/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/C4/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/C4/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/C4/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/C4/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/C4/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/C4/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/C4/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/C4/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/C4/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/C4/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/D0

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/D0/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/D0/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/D0/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/D0/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/D0/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/D0/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/D0/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/D0/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/D0/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/D0/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/D0/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/D0/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/D0/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/D0/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/D0/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/D1

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/D1/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/D1/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/D1/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/D1/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/D1/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/D1/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/D1/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/D1/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/D1/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/D1/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/D1/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/D1/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/D1/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/D1/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/D1/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/D2

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/D2/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/D2/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/D2/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/D2/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/D2/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/D2/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/D2/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/D2/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/D2/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/D2/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/D2/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/D2/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/D2/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/D2/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/D2/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/D3

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/D3/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/D3/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/D3/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/D3/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/D3/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/D3/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/D3/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/D3/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/D3/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/D3/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/D3/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/D3/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/D3/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/D3/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/D3/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluations/D4

| File | What it contains |
| --- | --- |
| [control_provenance.json](capacity_control/evaluations/D4/control_provenance.json) | Identifies the control, checkpoint, configuration, protocol, and driver used for a model's paired evaluations. |
| [primary_first50/test/across_seed_summary.csv](capacity_control/evaluations/D4/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](capacity_control/evaluations/D4/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](capacity_control/evaluations/D4/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](capacity_control/evaluations/D4/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](capacity_control/evaluations/D4/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](capacity_control/evaluations/D4/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](capacity_control/evaluations/D4/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [second/test/across_seed_summary.csv](capacity_control/evaluations/D4/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](capacity_control/evaluations/D4/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](capacity_control/evaluations/D4/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](capacity_control/evaluations/D4/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](capacity_control/evaluations/D4/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](capacity_control/evaluations/D4/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](capacity_control/evaluations/D4/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### models

| File | What it contains |
| --- | --- |
| [C0/checkpoints/checkpoint_4096000.pt](capacity_control/models/C0/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C0/config.pkl](capacity_control/models/C0/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C0/gae_batches.csv](capacity_control/models/C0/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [C0/learning_curve.csv](capacity_control/models/C0/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [C0/observation_control.json](capacity_control/models/C0/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [C0/training_invariants.csv](capacity_control/models/C0/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [C1/checkpoints/checkpoint_4096000.pt](capacity_control/models/C1/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C1/config.pkl](capacity_control/models/C1/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C1/gae_batches.csv](capacity_control/models/C1/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [C1/learning_curve.csv](capacity_control/models/C1/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [C1/observation_control.json](capacity_control/models/C1/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [C1/training_invariants.csv](capacity_control/models/C1/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [C2/checkpoints/checkpoint_4096000.pt](capacity_control/models/C2/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C2/config.pkl](capacity_control/models/C2/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C2/gae_batches.csv](capacity_control/models/C2/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [C2/learning_curve.csv](capacity_control/models/C2/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [C2/observation_control.json](capacity_control/models/C2/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [C2/training_invariants.csv](capacity_control/models/C2/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [C3/C3_evaluate.log](capacity_control/models/C3/C3_evaluate.log) | Console log from evaluating the native-derived C3 control on both panels. |
| [C3/C3_train.log](capacity_control/models/C3/C3_train.log) | Console log from training the native-derived C3 control. |
| [C3/checkpoints/checkpoint_4096000.pt](capacity_control/models/C3/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C3/config.pkl](capacity_control/models/C3/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C3/gae_batches.csv](capacity_control/models/C3/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [C3/learning_curve.csv](capacity_control/models/C3/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [C3/observation_control.json](capacity_control/models/C3/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [C3/training_invariants.csv](capacity_control/models/C3/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [C4/C4_evaluate.log](capacity_control/models/C4/C4_evaluate.log) | Console log from evaluating the native-derived C4 control on both panels. |
| [C4/C4_train.log](capacity_control/models/C4/C4_train.log) | Console log from training the native-derived C4 control. |
| [C4/checkpoints/checkpoint_4096000.pt](capacity_control/models/C4/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [C4/config.pkl](capacity_control/models/C4/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [C4/gae_batches.csv](capacity_control/models/C4/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [C4/learning_curve.csv](capacity_control/models/C4/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [C4/observation_control.json](capacity_control/models/C4/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [C4/training_invariants.csv](capacity_control/models/C4/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D0/checkpoints/checkpoint_4096000.pt](capacity_control/models/D0/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D0/config.pkl](capacity_control/models/D0/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D0/gae_batches.csv](capacity_control/models/D0/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D0/learning_curve.csv](capacity_control/models/D0/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D0/observation_control.json](capacity_control/models/D0/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [D0/training_invariants.csv](capacity_control/models/D0/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D1/checkpoints/checkpoint_4096000.pt](capacity_control/models/D1/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D1/config.pkl](capacity_control/models/D1/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D1/gae_batches.csv](capacity_control/models/D1/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D1/learning_curve.csv](capacity_control/models/D1/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D1/observation_control.json](capacity_control/models/D1/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [D1/training_invariants.csv](capacity_control/models/D1/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D2/checkpoints/checkpoint_4096000.pt](capacity_control/models/D2/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D2/config.pkl](capacity_control/models/D2/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D2/gae_batches.csv](capacity_control/models/D2/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D2/learning_curve.csv](capacity_control/models/D2/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D2/observation_control.json](capacity_control/models/D2/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [D2/training_invariants.csv](capacity_control/models/D2/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D3/checkpoints/checkpoint_4096000.pt](capacity_control/models/D3/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D3/config.pkl](capacity_control/models/D3/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D3/D3_evaluate.log](capacity_control/models/D3/D3_evaluate.log) | Console log from evaluating the native-derived D3 control on both panels. |
| [D3/D3_train.log](capacity_control/models/D3/D3_train.log) | Console log from training the native-derived D3 control. |
| [D3/gae_batches.csv](capacity_control/models/D3/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D3/learning_curve.csv](capacity_control/models/D3/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D3/observation_control.json](capacity_control/models/D3/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [D3/training_invariants.csv](capacity_control/models/D3/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D4/checkpoints/checkpoint_4096000.pt](capacity_control/models/D4/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D4/config.pkl](capacity_control/models/D4/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D4/D4_evaluate.log](capacity_control/models/D4/D4_evaluate.log) | Console log from evaluating the native-derived D4 control on both panels. |
| [D4/D4_train.log](capacity_control/models/D4/D4_train.log) | Console log from training the native-derived D4 control. |
| [D4/gae_batches.csv](capacity_control/models/D4/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D4/learning_curve.csv](capacity_control/models/D4/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D4/observation_control.json](capacity_control/models/D4/observation_control.json) | Control-model provenance including input type, training seed and budget, actor parameter count, and file hashes. |
| [D4/training_invariants.csv](capacity_control/models/D4/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |

### summary

| File | What it contains |
| --- | --- |
| [paired_by_seed.csv](capacity_control/summary/paired_by_seed.csv) | Per-seed paired success and return differences between real-teammate and native-derived policies. |
| [paired_contrasts.csv](capacity_control/summary/paired_contrasts.csv) | Across-seed summaries of the paired input contrasts, with separate means for the initial and later seeds. |
| [paired_secondary_contrasts.csv](capacity_control/summary/paired_secondary_contrasts.csv) | Seed-level summaries of interaction and test-rate-change contrasts. |
| [per_panel.csv](capacity_control/summary/per_panel.csv) | Aggregated outcomes by panel, C/D method, test rate, and observation input. |
| [per_seed.csv](capacity_control/summary/per_seed.csv) | Outcome counts, success rates, and mean returns by seed, panel, C/D method, rate, and input. |


## independent_replication

Adds full-budget training seeds 5 and 6 for the A/B training contrast and the D real-teammate versus native-derived input contrast. N denotes the native-derived D control. The primary branch uses the legacy directory name `primary_first50`; A/B use 100 cases there and D/N use 50.

Start with [README.md](independent_replication/README.md), [protocol.json](independent_replication/protocol.json), [evaluation/paired_by_seed.csv](independent_replication/evaluation/paired_by_seed.csv), [dependency_hashes.json](independent_replication/dependency_hashes.json).

### Top-level files

| File | What it contains |
| --- | --- |
| [audit_dependencies.py](independent_replication/audit_dependencies.py) | Checks the project source, settings, and experiment files against the recorded dependency hashes. |
| [audit_targeted_uncertainty.py](independent_replication/audit_targeted_uncertainty.py) | Regenerates the original five-seed and targeted seven-seed uncertainty analyses. |
| [control.py](independent_replication/control.py) | Implements the native-derived observation transform used by replication variant N. |
| [dependency_hashes.json](independent_replication/dependency_hashes.json) | SHA-256 hashes for source, settings, requirements, protocol, and reproduction scripts used by the replication. |
| [evaluate_replication.py](independent_replication/evaluate_replication.py) | Audits fits, runs matched test cases, records artifact hashes, and generates the paired replication results. |
| [protocol.json](independent_replication/protocol.json) | Locked comparison, methods, new seed selection, training budget, and case definitions. |
| [README.md](independent_replication/README.md) | Describes the targeted seed extension, matched panels, and commands to refit, evaluate, and audit it. |
| [train_replication.py](independent_replication/train_replication.py) | Runs the locked full-budget CPU fits for A, B, D, and N at seeds 5 and 6. |

### evaluation

| File | What it contains |
| --- | --- |
| [A5_primary_first50.log](independent_replication/evaluation/A5_primary_first50.log) | Console log for A5 on the 100 primary-panel cases. |
| [A5_second.log](independent_replication/evaluation/A5_second.log) | Console log for A5 on the 50 second-panel cases. |
| [A6_primary_first50.log](independent_replication/evaluation/A6_primary_first50.log) | Console log for A6 on the 100 primary-panel cases. |
| [A6_second.log](independent_replication/evaluation/A6_second.log) | Console log for A6 on the 50 second-panel cases. |
| [B5_primary_first50.log](independent_replication/evaluation/B5_primary_first50.log) | Console log for B5 on the 100 primary-panel cases. |
| [B5_second.log](independent_replication/evaluation/B5_second.log) | Console log for B5 on the 50 second-panel cases. |
| [B6_primary_first50.log](independent_replication/evaluation/B6_primary_first50.log) | Console log for B6 on the 100 primary-panel cases. |
| [B6_second.log](independent_replication/evaluation/B6_second.log) | Console log for B6 on the 50 second-panel cases. |
| [D5_primary_first50.log](independent_replication/evaluation/D5_primary_first50.log) | Console log for D5 on the first 50 primary-panel cases. |
| [D5_second.log](independent_replication/evaluation/D5_second.log) | Console log for D5 on the 50 second-panel cases. |
| [D6_primary_first50.log](independent_replication/evaluation/D6_primary_first50.log) | Console log for D6 on the first 50 primary-panel cases. |
| [D6_second.log](independent_replication/evaluation/D6_second.log) | Console log for D6 on the 50 second-panel cases. |
| [N5_primary_first50.log](independent_replication/evaluation/N5_primary_first50.log) | Console log for N5 on the first 50 primary-panel cases. |
| [N5_second.log](independent_replication/evaluation/N5_second.log) | Console log for N5 on the 50 second-panel cases. |
| [N6_primary_first50.log](independent_replication/evaluation/N6_primary_first50.log) | Console log for N6 on the first 50 primary-panel cases. |
| [N6_second.log](independent_replication/evaluation/N6_second.log) | Console log for N6 on the 50 second-panel cases. |
| [paired_by_seed.csv](independent_replication/evaluation/paired_by_seed.csv) | Paired A/B and D/N success, return, floor-contact, and matching-freeze-event results for the two new seeds. |

### evaluation/A5

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/A5/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/A5/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/A5/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/A5/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/A5/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/A5/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/A5/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/A5/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/A5/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/A5/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/A5/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/A5/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/A5/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/A5/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/A5/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/A5/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/A5/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/A6

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/A6/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/A6/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/A6/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/A6/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/A6/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/A6/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/A6/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/A6/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/A6/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/A6/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/A6/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/A6/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/A6/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/A6/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/A6/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/A6/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/A6/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B5

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/B5/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/B5/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/B5/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/B5/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/B5/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/B5/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/B5/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/B5/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/B5/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/B5/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/B5/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/B5/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/B5/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/B5/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/B5/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/B5/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/B5/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/B6

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/B6/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/B6/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/B6/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/B6/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/B6/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/B6/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/B6/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/B6/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/B6/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/B6/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/B6/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/B6/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/B6/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/B6/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/B6/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/B6/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/B6/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D5

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/D5/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/D5/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/D5/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/D5/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/D5/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/D5/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/D5/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/D5/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/D5/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/D5/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/D5/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/D5/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/D5/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/D5/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/D5/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/D5/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/D5/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/D6

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/D6/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/D6/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/D6/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/D6/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/D6/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/D6/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/D6/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/D6/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/D6/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/D6/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/D6/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/D6/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/D6/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/D6/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/D6/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/D6/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/D6/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/N5

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/N5/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/N5/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/N5/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/N5/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/N5/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/N5/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/N5/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/N5/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/N5/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/N5/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/N5/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/N5/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/N5/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/N5/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/N5/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/N5/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/N5/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### evaluation/N6

| File | What it contains |
| --- | --- |
| [primary_first50/provenance.json](independent_replication/evaluation/N6/primary_first50/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [primary_first50/test/across_seed_summary.csv](independent_replication/evaluation/N6/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [primary_first50/test/episodes.csv](independent_replication/evaluation/N6/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [primary_first50/test/manifest.json](independent_replication/evaluation/N6/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [primary_first50/test/per_run_summary.csv](independent_replication/evaluation/N6/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [primary_first50/test/performance.pdf](independent_replication/evaluation/N6/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [primary_first50/test/performance.png](independent_replication/evaluation/N6/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [primary_first50/test/recoveries.csv](independent_replication/evaluation/N6/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [provenance.json](independent_replication/evaluation/N6/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/provenance.json](independent_replication/evaluation/N6/second/provenance.json) | Checkpoint, configuration, training-signature, protocol, driver, and raw-result hashes for a fit's evaluation. The copy under a panel covers that panel. |
| [second/test/across_seed_summary.csv](independent_replication/evaluation/N6/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [second/test/episodes.csv](independent_replication/evaluation/N6/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [second/test/manifest.json](independent_replication/evaluation/N6/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [second/test/per_run_summary.csv](independent_replication/evaluation/N6/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [second/test/performance.pdf](independent_replication/evaluation/N6/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [second/test/performance.png](independent_replication/evaluation/N6/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [second/test/recoveries.csv](independent_replication/evaluation/N6/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### models

| File | What it contains |
| --- | --- |
| [A5/checkpoints/checkpoint_4096000.pt](independent_replication/models/A5/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [A5/config.pkl](independent_replication/models/A5/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [A5/gae_batches.csv](independent_replication/models/A5/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [A5/learning_curve.csv](independent_replication/models/A5/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [A5/train.log](independent_replication/models/A5/train.log) | Training command output for the named full-budget replication fit. |
| [A5/training_invariants.csv](independent_replication/models/A5/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [A6/checkpoints/checkpoint_4096000.pt](independent_replication/models/A6/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [A6/config.pkl](independent_replication/models/A6/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [A6/gae_batches.csv](independent_replication/models/A6/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [A6/learning_curve.csv](independent_replication/models/A6/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [A6/train.log](independent_replication/models/A6/train.log) | Training command output for the named full-budget replication fit. |
| [A6/training_invariants.csv](independent_replication/models/A6/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [B5/checkpoints/checkpoint_4096000.pt](independent_replication/models/B5/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [B5/config.pkl](independent_replication/models/B5/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [B5/gae_batches.csv](independent_replication/models/B5/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [B5/learning_curve.csv](independent_replication/models/B5/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [B5/train.log](independent_replication/models/B5/train.log) | Training command output for the named full-budget replication fit. |
| [B5/training_invariants.csv](independent_replication/models/B5/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [B6/checkpoints/checkpoint_4096000.pt](independent_replication/models/B6/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [B6/config.pkl](independent_replication/models/B6/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [B6/gae_batches.csv](independent_replication/models/B6/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [B6/learning_curve.csv](independent_replication/models/B6/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [B6/train.log](independent_replication/models/B6/train.log) | Training command output for the named full-budget replication fit. |
| [B6/training_invariants.csv](independent_replication/models/B6/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D5/checkpoints/checkpoint_4096000.pt](independent_replication/models/D5/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D5/config.pkl](independent_replication/models/D5/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D5/gae_batches.csv](independent_replication/models/D5/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D5/learning_curve.csv](independent_replication/models/D5/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D5/train.log](independent_replication/models/D5/train.log) | Training command output for the named full-budget replication fit. |
| [D5/training_invariants.csv](independent_replication/models/D5/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [D6/checkpoints/checkpoint_4096000.pt](independent_replication/models/D6/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [D6/config.pkl](independent_replication/models/D6/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [D6/gae_batches.csv](independent_replication/models/D6/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [D6/learning_curve.csv](independent_replication/models/D6/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [D6/train.log](independent_replication/models/D6/train.log) | Training command output for the named full-budget replication fit. |
| [D6/training_invariants.csv](independent_replication/models/D6/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [N5/checkpoints/checkpoint_4096000.pt](independent_replication/models/N5/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [N5/config.pkl](independent_replication/models/N5/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [N5/gae_batches.csv](independent_replication/models/N5/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [N5/learning_curve.csv](independent_replication/models/N5/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [N5/observation_control.json](independent_replication/models/N5/observation_control.json) | Training provenance for a native-derived D (N) control, including input type, actor size, and artifact hashes. |
| [N5/train.log](independent_replication/models/N5/train.log) | Training command output for the named full-budget replication fit. |
| [N5/training_invariants.csv](independent_replication/models/N5/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [N6/checkpoints/checkpoint_4096000.pt](independent_replication/models/N6/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [N6/config.pkl](independent_replication/models/N6/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [N6/gae_batches.csv](independent_replication/models/N6/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [N6/learning_curve.csv](independent_replication/models/N6/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [N6/observation_control.json](independent_replication/models/N6/observation_control.json) | Training provenance for a native-derived D (N) control, including input type, actor size, and artifact hashes. |
| [N6/train.log](independent_replication/models/N6/train.log) | Training command output for the named full-budget replication fit. |
| [N6/training_invariants.csv](independent_replication/models/N6/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |


## uncertainty_audit

Measures how paired estimates change when resampling training seeds, simulator cases, or both. Its bootstrap ranges describe sensitivity to the observed fits and cases.

Start with [README.md](uncertainty_audit/README.md), [results/headline.csv](uncertainty_audit/results/headline.csv), [results/bootstrap_summary.csv](uncertainty_audit/results/bootstrap_summary.csv), [results/bootstrap_settings.json](uncertainty_audit/results/bootstrap_settings.json).

### Top-level files

| File | What it contains |
| --- | --- |
| [analyze_uncertainty.py](uncertainty_audit/analyze_uncertainty.py) | Loads archived episodes and calculates paired contrasts, seed/case bootstrap ranges, and leave-one-seed checks. |
| [README.md](uncertainty_audit/README.md) | Explains the matched units, bootstrap designs, optional later-seed inputs, and commands for reproducing the tables. |

### results

| File | What it contains |
| --- | --- |
| [bootstrap_settings.json](uncertainty_audit/results/bootstrap_settings.json) | Records the random seed, draw count, interval convention, pairing and pooling rules, and resampled units. |
| [bootstrap_summary.csv](uncertainty_audit/results/bootstrap_summary.csv) | Complete paired contrast estimates with seed counts, effect directions, leave-one-seed bounds, and three bootstrap ranges. |
| [headline.csv](uncertainty_audit/results/headline.csv) | Selected effect estimates and uncertainty ranges for quick reference. |
| [paired_by_seed.csv](uncertainty_audit/results/paired_by_seed.csv) | Per-training-seed paired estimates, matched case counts, and effect direction. |
| [paired_seed_cohorts.csv](uncertainty_audit/results/paired_seed_cohorts.csv) | Compares the original, follow-up, combined reference, and held-out training seed cohorts where available. |


## actor_mask_count

Tests whether fewer actor-loss samples can explain the clean-performance cost of mixed training. Clean A controls randomly omit as many actor terms as the corresponding B rollout while retaining all transitions for critic training and advantage estimation.

Start with [README.md](actor_mask_count/README.md), [protocol.json](actor_mask_count/protocol.json), [summary/paired_contrasts.csv](actor_mask_count/summary/paired_contrasts.csv), [summary/audit.json](actor_mask_count/summary/audit.json).

### Top-level files

| File | What it contains |
| --- | --- |
| [evaluate_actor_thinning.py](actor_mask_count/evaluate_actor_thinning.py) | Evaluates the A-thin checkpoints, validates paired freeze prefixes, and summarizes comparisons against original A and B. |
| [protocol.json](actor_mask_count/protocol.json) | Locked training budget, seeds, mask rule, reference logs, and evaluation-case definitions. |
| [README.md](actor_mask_count/README.md) | Explains the count-matched control, the evaluation design, and reproduction commands. |
| [train_actor_thinning.py](actor_mask_count/train_actor_thinning.py) | Trains clean A with a randomized actor-only mask matched to each original B rollout's excluded count. |
| [training_mask.py](actor_mask_count/training_mask.py) | Implements the actor-mask callback and checks that each rollout's mask stays fixed through the PPO epochs. |

### evaluations

| File | What it contains |
| --- | --- |
| [A0/primary_first50/test/across_seed_summary.csv](actor_mask_count/evaluations/A0/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [A0/primary_first50/test/episodes.csv](actor_mask_count/evaluations/A0/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [A0/primary_first50/test/manifest.json](actor_mask_count/evaluations/A0/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [A0/primary_first50/test/per_run_summary.csv](actor_mask_count/evaluations/A0/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [A0/primary_first50/test/performance.pdf](actor_mask_count/evaluations/A0/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [A0/primary_first50/test/performance.png](actor_mask_count/evaluations/A0/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [A0/primary_first50/test/recoveries.csv](actor_mask_count/evaluations/A0/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [A0/second/test/across_seed_summary.csv](actor_mask_count/evaluations/A0/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [A0/second/test/episodes.csv](actor_mask_count/evaluations/A0/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [A0/second/test/manifest.json](actor_mask_count/evaluations/A0/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [A0/second/test/per_run_summary.csv](actor_mask_count/evaluations/A0/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [A0/second/test/performance.pdf](actor_mask_count/evaluations/A0/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [A0/second/test/performance.png](actor_mask_count/evaluations/A0/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [A0/second/test/recoveries.csv](actor_mask_count/evaluations/A0/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [A1/primary_first50/test/across_seed_summary.csv](actor_mask_count/evaluations/A1/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [A1/primary_first50/test/episodes.csv](actor_mask_count/evaluations/A1/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [A1/primary_first50/test/manifest.json](actor_mask_count/evaluations/A1/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [A1/primary_first50/test/per_run_summary.csv](actor_mask_count/evaluations/A1/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [A1/primary_first50/test/performance.pdf](actor_mask_count/evaluations/A1/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [A1/primary_first50/test/performance.png](actor_mask_count/evaluations/A1/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [A1/primary_first50/test/recoveries.csv](actor_mask_count/evaluations/A1/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [A1/second/test/across_seed_summary.csv](actor_mask_count/evaluations/A1/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [A1/second/test/episodes.csv](actor_mask_count/evaluations/A1/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [A1/second/test/manifest.json](actor_mask_count/evaluations/A1/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [A1/second/test/per_run_summary.csv](actor_mask_count/evaluations/A1/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [A1/second/test/performance.pdf](actor_mask_count/evaluations/A1/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [A1/second/test/performance.png](actor_mask_count/evaluations/A1/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [A1/second/test/recoveries.csv](actor_mask_count/evaluations/A1/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [A2/primary_first50/test/across_seed_summary.csv](actor_mask_count/evaluations/A2/primary_first50/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [A2/primary_first50/test/episodes.csv](actor_mask_count/evaluations/A2/primary_first50/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [A2/primary_first50/test/manifest.json](actor_mask_count/evaluations/A2/primary_first50/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [A2/primary_first50/test/per_run_summary.csv](actor_mask_count/evaluations/A2/primary_first50/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [A2/primary_first50/test/performance.pdf](actor_mask_count/evaluations/A2/primary_first50/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [A2/primary_first50/test/performance.png](actor_mask_count/evaluations/A2/primary_first50/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [A2/primary_first50/test/recoveries.csv](actor_mask_count/evaluations/A2/primary_first50/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [A2/second/test/across_seed_summary.csv](actor_mask_count/evaluations/A2/second/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [A2/second/test/episodes.csv](actor_mask_count/evaluations/A2/second/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [A2/second/test/manifest.json](actor_mask_count/evaluations/A2/second/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [A2/second/test/per_run_summary.csv](actor_mask_count/evaluations/A2/second/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [A2/second/test/performance.pdf](actor_mask_count/evaluations/A2/second/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [A2/second/test/performance.png](actor_mask_count/evaluations/A2/second/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [A2/second/test/recoveries.csv](actor_mask_count/evaluations/A2/second/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### models

| File | What it contains |
| --- | --- |
| [seed_0/actor_mask_counts.csv](actor_mask_count/models/seed_0/actor_mask_counts.csv) | Per-rollout original B exclusions, matching A-thin exclusions, and retained A-thin actor terms. |
| [seed_0/actor_thinning.json](actor_mask_count/models/seed_0/actor_thinning.json) | Training provenance for one A-thin fit, including reference and artifact hashes, count totals, and completed mask checks. |
| [seed_0/checkpoints/checkpoint_4096000.pt](actor_mask_count/models/seed_0/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [seed_0/config.pkl](actor_mask_count/models/seed_0/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [seed_0/gae_batches.csv](actor_mask_count/models/seed_0/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [seed_0/learning_curve.csv](actor_mask_count/models/seed_0/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [seed_0/learning_rate.csv](actor_mask_count/models/seed_0/learning_rate.csv) | Learning rates recorded by training iteration, optimizer, and parameter group. |
| [seed_0/training_invariants.csv](actor_mask_count/models/seed_0/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [seed_1/actor_mask_counts.csv](actor_mask_count/models/seed_1/actor_mask_counts.csv) | Per-rollout original B exclusions, matching A-thin exclusions, and retained A-thin actor terms. |
| [seed_1/actor_thinning.json](actor_mask_count/models/seed_1/actor_thinning.json) | Training provenance for one A-thin fit, including reference and artifact hashes, count totals, and completed mask checks. |
| [seed_1/checkpoints/checkpoint_4096000.pt](actor_mask_count/models/seed_1/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [seed_1/config.pkl](actor_mask_count/models/seed_1/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [seed_1/gae_batches.csv](actor_mask_count/models/seed_1/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [seed_1/learning_curve.csv](actor_mask_count/models/seed_1/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [seed_1/learning_rate.csv](actor_mask_count/models/seed_1/learning_rate.csv) | Learning rates recorded by training iteration, optimizer, and parameter group. |
| [seed_1/training_invariants.csv](actor_mask_count/models/seed_1/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |
| [seed_2/actor_mask_counts.csv](actor_mask_count/models/seed_2/actor_mask_counts.csv) | Per-rollout original B exclusions, matching A-thin exclusions, and retained A-thin actor terms. |
| [seed_2/actor_thinning.json](actor_mask_count/models/seed_2/actor_thinning.json) | Training provenance for one A-thin fit, including reference and artifact hashes, count totals, and completed mask checks. |
| [seed_2/checkpoints/checkpoint_4096000.pt](actor_mask_count/models/seed_2/checkpoints/checkpoint_4096000.pt) | Trained model checkpoint saved after 4,096,000 environment frames. |
| [seed_2/config.pkl](actor_mask_count/models/seed_2/config.pkl) | Serialized configuration paired with this model checkpoint and used to reconstruct its settings when loading it. |
| [seed_2/gae_batches.csv](actor_mask_count/models/seed_2/gae_batches.csv) | Training diagnostics for generalized advantage estimation (GAE) calls and refreshes, plus actor and critic step counts. |
| [seed_2/learning_curve.csv](actor_mask_count/models/seed_2/learning_curve.csv) | Training outcomes by iteration and environment frames, including episode return, success, timeout, and freeze exposure. |
| [seed_2/learning_rate.csv](actor_mask_count/models/seed_2/learning_rate.csv) | Learning rates recorded by training iteration, optimizer, and parameter group. |
| [seed_2/training_invariants.csv](actor_mask_count/models/seed_2/training_invariants.csv) | Recorded PPO and GAE settings during training, including discount, lambda, entropy, clipping, and normalization. |

### reference_logs

| File | What it contains |
| --- | --- |
| [B0_learning_curve.csv](actor_mask_count/reference_logs/B0_learning_curve.csv) | Archived original B seed 0 learning log used to derive how many actor terms to exclude from each matched A-thin rollout. |
| [B1_learning_curve.csv](actor_mask_count/reference_logs/B1_learning_curve.csv) | Archived original B seed 1 learning log used to derive how many actor terms to exclude from each matched A-thin rollout. |
| [B2_learning_curve.csv](actor_mask_count/reference_logs/B2_learning_curve.csv) | Archived original B seed 2 learning log used to derive how many actor terms to exclude from each matched A-thin rollout. |

### summary

| File | What it contains |
| --- | --- |
| [audit.json](actor_mask_count/summary/audit.json) | Evaluation audit totals for control episodes, matched freeze prefixes, and verified freeze events, with the protocol hash. |
| [paired_contrasts.csv](actor_mask_count/summary/paired_contrasts.csv) | Across-seed summaries of paired A-thin minus original A and original B minus A-thin differences by panel and test rate. |
| [paired_per_seed.csv](actor_mask_count/summary/paired_per_seed.csv) | Per-seed paired success gains, misses, success-rate differences, and return differences by comparison. |
| [per_panel.csv](actor_mask_count/summary/per_panel.csv) | Panel-level success, floor-contact, timeout, and return summaries for the original and control policies. |
| [per_seed.csv](actor_mask_count/summary/per_seed.csv) | Outcome counts, success rates, and mean returns for each policy variant, seed, panel, and test rate. |


## duration_stress

Compares five-step and ten-step freezes on 20 fixed policies at equal nominal frozen-step exposure. The trigger rate changes with duration, and the test also measures actual exposure.

Start with [README.md](duration_stress/README.md), [protocol.json](duration_stress/protocol.json), [results/summary.csv](duration_stress/results/summary.csv), [results/paired_contrasts.csv](duration_stress/results/paired_contrasts.csv).

### Top-level files

| File | What it contains |
| --- | --- |
| [protocol.json](duration_stress/protocol.json) | Fixed checkpoint group, cutoff, matched seed pairs, freeze schedules, exposure target, and endpoint definitions. |
| [README.md](duration_stress/README.md) | Study design, the two freeze schedules, and commands to rerun the simulations or rebuild the summaries. |
| [run_duration_stress.py](duration_stress/run_duration_stress.py) | Historical runner that evaluates both arms, audits event identities, and summarizes matched outcomes. Its hash is retained in the run lock. |
| [run_duration_stress_portable.py](duration_stress/run_duration_stress_portable.py) | Portable entry point that checks archived seed overlap and verifies the historical lock before invoking the original runner. |

### results

| File | What it contains |
| --- | --- |
| [audit.json](duration_stress/results/audit.json) | Audit totals and hashes for the protocol, runner, model index, evaluator, and scheduler. Includes the number of checked episodes and exact event matches. |
| [episodes_2000.csv](duration_stress/results/episodes_2000.csv) | Merged episode-level outcomes, returns, and exposure for all 2,000 episodes across the two arms. |
| [paired_contrasts.csv](duration_stress/results/paired_contrasts.csv) | Per-seed B–A and D–C success differences within each arm and the change in those differences across arms. |
| [per_seed.csv](duration_stress/results/per_seed.csv) | Episode counts, outcomes, returns, realized exposure, and freeze-event totals by arm, method, and training seed. |
| [protocol_lock.json](duration_stress/results/protocol_lock.json) | Pre-run record of protocol, code, and model-index hashes and the number of prior case tables checked. |
| [reference_5/seed_0/test/across_seed_summary.csv](duration_stress/results/reference_5/seed_0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [reference_5/seed_0/test/episodes.csv](duration_stress/results/reference_5/seed_0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [reference_5/seed_0/test/manifest.json](duration_stress/results/reference_5/seed_0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [reference_5/seed_0/test/per_run_summary.csv](duration_stress/results/reference_5/seed_0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [reference_5/seed_0/test/performance.pdf](duration_stress/results/reference_5/seed_0/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [reference_5/seed_0/test/performance.png](duration_stress/results/reference_5/seed_0/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [reference_5/seed_0/test/recoveries.csv](duration_stress/results/reference_5/seed_0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [reference_5/seed_1/test/across_seed_summary.csv](duration_stress/results/reference_5/seed_1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [reference_5/seed_1/test/episodes.csv](duration_stress/results/reference_5/seed_1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [reference_5/seed_1/test/manifest.json](duration_stress/results/reference_5/seed_1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [reference_5/seed_1/test/per_run_summary.csv](duration_stress/results/reference_5/seed_1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [reference_5/seed_1/test/performance.pdf](duration_stress/results/reference_5/seed_1/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [reference_5/seed_1/test/performance.png](duration_stress/results/reference_5/seed_1/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [reference_5/seed_1/test/recoveries.csv](duration_stress/results/reference_5/seed_1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [reference_5/seed_2/test/across_seed_summary.csv](duration_stress/results/reference_5/seed_2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [reference_5/seed_2/test/episodes.csv](duration_stress/results/reference_5/seed_2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [reference_5/seed_2/test/manifest.json](duration_stress/results/reference_5/seed_2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [reference_5/seed_2/test/per_run_summary.csv](duration_stress/results/reference_5/seed_2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [reference_5/seed_2/test/performance.pdf](duration_stress/results/reference_5/seed_2/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [reference_5/seed_2/test/performance.png](duration_stress/results/reference_5/seed_2/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [reference_5/seed_2/test/recoveries.csv](duration_stress/results/reference_5/seed_2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [reference_5/seed_3/test/across_seed_summary.csv](duration_stress/results/reference_5/seed_3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [reference_5/seed_3/test/episodes.csv](duration_stress/results/reference_5/seed_3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [reference_5/seed_3/test/manifest.json](duration_stress/results/reference_5/seed_3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [reference_5/seed_3/test/per_run_summary.csv](duration_stress/results/reference_5/seed_3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [reference_5/seed_3/test/performance.pdf](duration_stress/results/reference_5/seed_3/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [reference_5/seed_3/test/performance.png](duration_stress/results/reference_5/seed_3/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [reference_5/seed_3/test/recoveries.csv](duration_stress/results/reference_5/seed_3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [reference_5/seed_4/test/across_seed_summary.csv](duration_stress/results/reference_5/seed_4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [reference_5/seed_4/test/episodes.csv](duration_stress/results/reference_5/seed_4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [reference_5/seed_4/test/manifest.json](duration_stress/results/reference_5/seed_4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [reference_5/seed_4/test/per_run_summary.csv](duration_stress/results/reference_5/seed_4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [reference_5/seed_4/test/performance.pdf](duration_stress/results/reference_5/seed_4/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [reference_5/seed_4/test/performance.png](duration_stress/results/reference_5/seed_4/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [reference_5/seed_4/test/recoveries.csv](duration_stress/results/reference_5/seed_4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [shifted_10/seed_0/test/across_seed_summary.csv](duration_stress/results/shifted_10/seed_0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [shifted_10/seed_0/test/episodes.csv](duration_stress/results/shifted_10/seed_0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [shifted_10/seed_0/test/manifest.json](duration_stress/results/shifted_10/seed_0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [shifted_10/seed_0/test/per_run_summary.csv](duration_stress/results/shifted_10/seed_0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [shifted_10/seed_0/test/performance.pdf](duration_stress/results/shifted_10/seed_0/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [shifted_10/seed_0/test/performance.png](duration_stress/results/shifted_10/seed_0/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [shifted_10/seed_0/test/recoveries.csv](duration_stress/results/shifted_10/seed_0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [shifted_10/seed_1/test/across_seed_summary.csv](duration_stress/results/shifted_10/seed_1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [shifted_10/seed_1/test/episodes.csv](duration_stress/results/shifted_10/seed_1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [shifted_10/seed_1/test/manifest.json](duration_stress/results/shifted_10/seed_1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [shifted_10/seed_1/test/per_run_summary.csv](duration_stress/results/shifted_10/seed_1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [shifted_10/seed_1/test/performance.pdf](duration_stress/results/shifted_10/seed_1/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [shifted_10/seed_1/test/performance.png](duration_stress/results/shifted_10/seed_1/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [shifted_10/seed_1/test/recoveries.csv](duration_stress/results/shifted_10/seed_1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [shifted_10/seed_2/test/across_seed_summary.csv](duration_stress/results/shifted_10/seed_2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [shifted_10/seed_2/test/episodes.csv](duration_stress/results/shifted_10/seed_2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [shifted_10/seed_2/test/manifest.json](duration_stress/results/shifted_10/seed_2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [shifted_10/seed_2/test/per_run_summary.csv](duration_stress/results/shifted_10/seed_2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [shifted_10/seed_2/test/performance.pdf](duration_stress/results/shifted_10/seed_2/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [shifted_10/seed_2/test/performance.png](duration_stress/results/shifted_10/seed_2/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [shifted_10/seed_2/test/recoveries.csv](duration_stress/results/shifted_10/seed_2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [shifted_10/seed_3/test/across_seed_summary.csv](duration_stress/results/shifted_10/seed_3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [shifted_10/seed_3/test/episodes.csv](duration_stress/results/shifted_10/seed_3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [shifted_10/seed_3/test/manifest.json](duration_stress/results/shifted_10/seed_3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [shifted_10/seed_3/test/per_run_summary.csv](duration_stress/results/shifted_10/seed_3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [shifted_10/seed_3/test/performance.pdf](duration_stress/results/shifted_10/seed_3/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [shifted_10/seed_3/test/performance.png](duration_stress/results/shifted_10/seed_3/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [shifted_10/seed_3/test/recoveries.csv](duration_stress/results/shifted_10/seed_3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [shifted_10/seed_4/test/across_seed_summary.csv](duration_stress/results/shifted_10/seed_4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [shifted_10/seed_4/test/episodes.csv](duration_stress/results/shifted_10/seed_4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [shifted_10/seed_4/test/manifest.json](duration_stress/results/shifted_10/seed_4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [shifted_10/seed_4/test/per_run_summary.csv](duration_stress/results/shifted_10/seed_4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [shifted_10/seed_4/test/performance.pdf](duration_stress/results/shifted_10/seed_4/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [shifted_10/seed_4/test/performance.png](duration_stress/results/shifted_10/seed_4/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [shifted_10/seed_4/test/recoveries.csv](duration_stress/results/shifted_10/seed_4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |
| [summary.csv](duration_stress/results/summary.csv) | Method-level outcomes, success variation, returns, and episode-average and pooled exposure by arm. |


## isolated_freeze

Compares a single five-step action freeze at step 41 with a no-fault replay on the same fresh layouts and fixed policies. It measures time-limited geometric support confirmation, floor contact, and goal attainment.

Start with [README.md](isolated_freeze/README.md), [protocol.json](isolated_freeze/protocol.json), [results/across_seed_effects.csv](isolated_freeze/results/across_seed_effects.csv), [results/paired_confirmation_latency.csv](isolated_freeze/results/paired_confirmation_latency.csv).

### Top-level files

| File | What it contains |
| --- | --- |
| [analyze_timing.py](isolated_freeze/analyze_timing.py) | Checks support endpoints and tabulates exploratory confirmation rates 5, 10, 15, and 25 steps after actuation resumes. |
| [audit_confirmation_latency.py](isolated_freeze/audit_confirmation_latency.py) | Recomputes paired confirmation latencies from the step-41 fault and no-fault records. |
| [audit_isolated_results.py](isolated_freeze/audit_isolated_results.py) | Verifies recorded software, checkpoint, and protocol hashes, audits paired branches, and rebuilds the summaries. |
| [protocol.json](isolated_freeze/protocol.json) | Defines checkpoint selection, layout and freeze seeds, the scheduled fault, support endpoint, eligibility, and validation. |
| [README.md](isolated_freeze/README.md) | Describes the paired replay, geometric support endpoint, eligible layouts, and reproduction commands. |
| [run_isolated_freeze.py](isolated_freeze/run_isolated_freeze.py) | Loads archived policies and runs matched one-fault and no-fault branches with exact prefix checks. |

### results

| File | What it contains |
| --- | --- |
| [across_seed_effects.csv](isolated_freeze/results/across_seed_effects.csv) | Equally weighted seed averages of fault-minus-no-fault support confirmation and the contrast between input designs. |
| [C0-native_derived.csv](isolated_freeze/results/C0-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 0, with the native-derived input control. |
| [C0-native_derived.json](isolated_freeze/results/C0-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 0, with the native-derived input control. |
| [C0-native_derived.log](isolated_freeze/results/C0-native_derived.log) | Worker log with the audited branch count for method C, seed 0, with the native-derived input control. |
| [C0-real.csv](isolated_freeze/results/C0-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 0, with real teammate input. |
| [C0-real.json](isolated_freeze/results/C0-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 0, with real teammate input. |
| [C0-real.log](isolated_freeze/results/C0-real.log) | Worker log with the audited branch count for method C, seed 0, with real teammate input. |
| [C1-native_derived.csv](isolated_freeze/results/C1-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 1, with the native-derived input control. |
| [C1-native_derived.json](isolated_freeze/results/C1-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 1, with the native-derived input control. |
| [C1-native_derived.log](isolated_freeze/results/C1-native_derived.log) | Worker log with the audited branch count for method C, seed 1, with the native-derived input control. |
| [C1-real.csv](isolated_freeze/results/C1-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 1, with real teammate input. |
| [C1-real.json](isolated_freeze/results/C1-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 1, with real teammate input. |
| [C1-real.log](isolated_freeze/results/C1-real.log) | Worker log with the audited branch count for method C, seed 1, with real teammate input. |
| [C2-native_derived.csv](isolated_freeze/results/C2-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 2, with the native-derived input control. |
| [C2-native_derived.json](isolated_freeze/results/C2-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 2, with the native-derived input control. |
| [C2-native_derived.log](isolated_freeze/results/C2-native_derived.log) | Worker log with the audited branch count for method C, seed 2, with the native-derived input control. |
| [C2-real.csv](isolated_freeze/results/C2-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 2, with real teammate input. |
| [C2-real.json](isolated_freeze/results/C2-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 2, with real teammate input. |
| [C2-real.log](isolated_freeze/results/C2-real.log) | Worker log with the audited branch count for method C, seed 2, with real teammate input. |
| [C3-native_derived.csv](isolated_freeze/results/C3-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 3, with the native-derived input control. |
| [C3-native_derived.json](isolated_freeze/results/C3-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 3, with the native-derived input control. |
| [C3-native_derived.log](isolated_freeze/results/C3-native_derived.log) | Worker log with the audited branch count for method C, seed 3, with the native-derived input control. |
| [C3-real.csv](isolated_freeze/results/C3-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 3, with real teammate input. |
| [C3-real.json](isolated_freeze/results/C3-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 3, with real teammate input. |
| [C3-real.log](isolated_freeze/results/C3-real.log) | Worker log with the audited branch count for method C, seed 3, with real teammate input. |
| [C4-native_derived.csv](isolated_freeze/results/C4-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 4, with the native-derived input control. |
| [C4-native_derived.json](isolated_freeze/results/C4-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 4, with the native-derived input control. |
| [C4-native_derived.log](isolated_freeze/results/C4-native_derived.log) | Worker log with the audited branch count for method C, seed 4, with the native-derived input control. |
| [C4-real.csv](isolated_freeze/results/C4-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method C, seed 4, with real teammate input. |
| [C4-real.json](isolated_freeze/results/C4-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 4, with real teammate input. |
| [C4-real.log](isolated_freeze/results/C4-real.log) | Worker log with the audited branch count for method C, seed 4, with real teammate input. |
| [D0-native_derived.csv](isolated_freeze/results/D0-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 0, with the native-derived input control. |
| [D0-native_derived.json](isolated_freeze/results/D0-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 0, with the native-derived input control. |
| [D0-native_derived.log](isolated_freeze/results/D0-native_derived.log) | Worker log with the audited branch count for method D, seed 0, with the native-derived input control. |
| [D0-real.csv](isolated_freeze/results/D0-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 0, with real teammate input. |
| [D0-real.json](isolated_freeze/results/D0-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 0, with real teammate input. |
| [D0-real.log](isolated_freeze/results/D0-real.log) | Worker log with the audited branch count for method D, seed 0, with real teammate input. |
| [D1-native_derived.csv](isolated_freeze/results/D1-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 1, with the native-derived input control. |
| [D1-native_derived.json](isolated_freeze/results/D1-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 1, with the native-derived input control. |
| [D1-native_derived.log](isolated_freeze/results/D1-native_derived.log) | Worker log with the audited branch count for method D, seed 1, with the native-derived input control. |
| [D1-real.csv](isolated_freeze/results/D1-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 1, with real teammate input. |
| [D1-real.json](isolated_freeze/results/D1-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 1, with real teammate input. |
| [D1-real.log](isolated_freeze/results/D1-real.log) | Worker log with the audited branch count for method D, seed 1, with real teammate input. |
| [D2-native_derived.csv](isolated_freeze/results/D2-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 2, with the native-derived input control. |
| [D2-native_derived.json](isolated_freeze/results/D2-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 2, with the native-derived input control. |
| [D2-native_derived.log](isolated_freeze/results/D2-native_derived.log) | Worker log with the audited branch count for method D, seed 2, with the native-derived input control. |
| [D2-real.csv](isolated_freeze/results/D2-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 2, with real teammate input. |
| [D2-real.json](isolated_freeze/results/D2-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 2, with real teammate input. |
| [D2-real.log](isolated_freeze/results/D2-real.log) | Worker log with the audited branch count for method D, seed 2, with real teammate input. |
| [D3-native_derived.csv](isolated_freeze/results/D3-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 3, with the native-derived input control. |
| [D3-native_derived.json](isolated_freeze/results/D3-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 3, with the native-derived input control. |
| [D3-native_derived.log](isolated_freeze/results/D3-native_derived.log) | Worker log with the audited branch count for method D, seed 3, with the native-derived input control. |
| [D3-real.csv](isolated_freeze/results/D3-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 3, with real teammate input. |
| [D3-real.json](isolated_freeze/results/D3-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 3, with real teammate input. |
| [D3-real.log](isolated_freeze/results/D3-real.log) | Worker log with the audited branch count for method D, seed 3, with real teammate input. |
| [D4-native_derived.csv](isolated_freeze/results/D4-native_derived.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 4, with the native-derived input control. |
| [D4-native_derived.json](isolated_freeze/results/D4-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 4, with the native-derived input control. |
| [D4-native_derived.log](isolated_freeze/results/D4-native_derived.log) | Worker log with the audited branch count for method D, seed 4, with the native-derived input control. |
| [D4-real.csv](isolated_freeze/results/D4-real.csv) | Raw paired step-41 fault and no-fault branch outcomes for method D, seed 4, with real teammate input. |
| [D4-real.json](isolated_freeze/results/D4-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 4, with real teammate input. |
| [D4-real.log](isolated_freeze/results/D4-real.log) | Worker log with the audited branch count for method D, seed 4, with real teammate input. |
| [exploratory_timing_across_seeds.csv](isolated_freeze/results/exploratory_timing_across_seeds.csv) | Training-seed averages of paired support-confirmation differences at four post-release windows. |
| [exploratory_timing_by_seed.csv](isolated_freeze/results/exploratory_timing_by_seed.csv) | Per-seed support-confirmation counts and paired contrasts at four post-release windows. |
| [manifest.json](isolated_freeze/results/manifest.json) | Run-level record of seeds, fit and branch counts, and the hashes of the protocol, runner, and source files. |
| [paired_confirmation_latency.csv](isolated_freeze/results/paired_confirmation_latency.csv) | Per-input and seed counts of earlier, tied, or later fault confirmations among pairs that both confirmed, with median latencies and a return comparison. |
| [paired_input_effects.csv](isolated_freeze/results/paired_input_effects.csv) | Per-seed difference of the two input designs on layouts active before the event for both policies. |
| [per_policy.csv](isolated_freeze/results/per_policy.csv) | Assigned and active layouts, competing endpoints, returns, and support confirmation counts for each fitted policy and branch. |


## isolated_timing_holdout

Tests the timing observation on fresh layouts with prespecified fault onsets at steps 101 and 201. The primary window is 10 post-release steps and the secondary window is 25.

Start with [README.md](isolated_timing_holdout/README.md), [protocol.json](isolated_timing_holdout/protocol.json), [results/summary.csv](isolated_timing_holdout/results/summary.csv), [results/paired_by_seed.csv](isolated_timing_holdout/results/paired_by_seed.csv).

### Top-level files

| File | What it contains |
| --- | --- |
| [audit_timing_holdout.py](isolated_timing_holdout/audit_timing_holdout.py) | Verifies the recorded source and design hashes, then rebuilds the tables from archived branch results. |
| [check_holdout.py](isolated_timing_holdout/check_holdout.py) | Independently recalculates the held-out timing tables from the raw replay CSVs. |
| [protocol.json](isolated_timing_holdout/protocol.json) | Defines the fresh layouts, scheduled fault onsets, prespecified endpoints, contrasts, and validation rules. |
| [README.md](isolated_timing_holdout/README.md) | Explains held-out onset groups, eligible layouts, paired outcomes, and how to rerun or audit the test. |
| [run_timing_followup.py](isolated_timing_holdout/run_timing_followup.py) | Reuses the isolated-fault mechanics to evaluate paired branches at the two held-out onsets. |

### results

| File | What it contains |
| --- | --- |
| [C0-native_derived.csv](isolated_timing_holdout/results/C0-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 0, with the native-derived input control on both held-out onsets. |
| [C0-native_derived.json](isolated_timing_holdout/results/C0-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 0, with the native-derived input control. |
| [C0-native_derived.log](isolated_timing_holdout/results/C0-native_derived.log) | Worker log with the audited branch count for method C, seed 0, with the native-derived input control. |
| [C0-real.csv](isolated_timing_holdout/results/C0-real.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 0, with real teammate input on both held-out onsets. |
| [C0-real.json](isolated_timing_holdout/results/C0-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 0, with real teammate input. |
| [C0-real.log](isolated_timing_holdout/results/C0-real.log) | Worker log with the audited branch count for method C, seed 0, with real teammate input. |
| [C1-native_derived.csv](isolated_timing_holdout/results/C1-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 1, with the native-derived input control on both held-out onsets. |
| [C1-native_derived.json](isolated_timing_holdout/results/C1-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 1, with the native-derived input control. |
| [C1-native_derived.log](isolated_timing_holdout/results/C1-native_derived.log) | Worker log with the audited branch count for method C, seed 1, with the native-derived input control. |
| [C1-real.csv](isolated_timing_holdout/results/C1-real.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 1, with real teammate input on both held-out onsets. |
| [C1-real.json](isolated_timing_holdout/results/C1-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 1, with real teammate input. |
| [C1-real.log](isolated_timing_holdout/results/C1-real.log) | Worker log with the audited branch count for method C, seed 1, with real teammate input. |
| [C2-native_derived.csv](isolated_timing_holdout/results/C2-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 2, with the native-derived input control on both held-out onsets. |
| [C2-native_derived.json](isolated_timing_holdout/results/C2-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 2, with the native-derived input control. |
| [C2-native_derived.log](isolated_timing_holdout/results/C2-native_derived.log) | Worker log with the audited branch count for method C, seed 2, with the native-derived input control. |
| [C2-real.csv](isolated_timing_holdout/results/C2-real.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 2, with real teammate input on both held-out onsets. |
| [C2-real.json](isolated_timing_holdout/results/C2-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 2, with real teammate input. |
| [C2-real.log](isolated_timing_holdout/results/C2-real.log) | Worker log with the audited branch count for method C, seed 2, with real teammate input. |
| [C3-native_derived.csv](isolated_timing_holdout/results/C3-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 3, with the native-derived input control on both held-out onsets. |
| [C3-native_derived.json](isolated_timing_holdout/results/C3-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 3, with the native-derived input control. |
| [C3-native_derived.log](isolated_timing_holdout/results/C3-native_derived.log) | Worker log with the audited branch count for method C, seed 3, with the native-derived input control. |
| [C3-real.csv](isolated_timing_holdout/results/C3-real.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 3, with real teammate input on both held-out onsets. |
| [C3-real.json](isolated_timing_holdout/results/C3-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 3, with real teammate input. |
| [C3-real.log](isolated_timing_holdout/results/C3-real.log) | Worker log with the audited branch count for method C, seed 3, with real teammate input. |
| [C4-native_derived.csv](isolated_timing_holdout/results/C4-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 4, with the native-derived input control on both held-out onsets. |
| [C4-native_derived.json](isolated_timing_holdout/results/C4-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 4, with the native-derived input control. |
| [C4-native_derived.log](isolated_timing_holdout/results/C4-native_derived.log) | Worker log with the audited branch count for method C, seed 4, with the native-derived input control. |
| [C4-real.csv](isolated_timing_holdout/results/C4-real.csv) | Raw paired fault and no-fault branch outcomes for method C, seed 4, with real teammate input on both held-out onsets. |
| [C4-real.json](isolated_timing_holdout/results/C4-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method C, seed 4, with real teammate input. |
| [C4-real.log](isolated_timing_holdout/results/C4-real.log) | Worker log with the audited branch count for method C, seed 4, with real teammate input. |
| [D0-native_derived.csv](isolated_timing_holdout/results/D0-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 0, with the native-derived input control on both held-out onsets. |
| [D0-native_derived.json](isolated_timing_holdout/results/D0-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 0, with the native-derived input control. |
| [D0-native_derived.log](isolated_timing_holdout/results/D0-native_derived.log) | Worker log with the audited branch count for method D, seed 0, with the native-derived input control. |
| [D0-real.csv](isolated_timing_holdout/results/D0-real.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 0, with real teammate input on both held-out onsets. |
| [D0-real.json](isolated_timing_holdout/results/D0-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 0, with real teammate input. |
| [D0-real.log](isolated_timing_holdout/results/D0-real.log) | Worker log with the audited branch count for method D, seed 0, with real teammate input. |
| [D1-native_derived.csv](isolated_timing_holdout/results/D1-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 1, with the native-derived input control on both held-out onsets. |
| [D1-native_derived.json](isolated_timing_holdout/results/D1-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 1, with the native-derived input control. |
| [D1-native_derived.log](isolated_timing_holdout/results/D1-native_derived.log) | Worker log with the audited branch count for method D, seed 1, with the native-derived input control. |
| [D1-real.csv](isolated_timing_holdout/results/D1-real.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 1, with real teammate input on both held-out onsets. |
| [D1-real.json](isolated_timing_holdout/results/D1-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 1, with real teammate input. |
| [D1-real.log](isolated_timing_holdout/results/D1-real.log) | Worker log with the audited branch count for method D, seed 1, with real teammate input. |
| [D2-native_derived.csv](isolated_timing_holdout/results/D2-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 2, with the native-derived input control on both held-out onsets. |
| [D2-native_derived.json](isolated_timing_holdout/results/D2-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 2, with the native-derived input control. |
| [D2-native_derived.log](isolated_timing_holdout/results/D2-native_derived.log) | Worker log with the audited branch count for method D, seed 2, with the native-derived input control. |
| [D2-real.csv](isolated_timing_holdout/results/D2-real.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 2, with real teammate input on both held-out onsets. |
| [D2-real.json](isolated_timing_holdout/results/D2-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 2, with real teammate input. |
| [D2-real.log](isolated_timing_holdout/results/D2-real.log) | Worker log with the audited branch count for method D, seed 2, with real teammate input. |
| [D3-native_derived.csv](isolated_timing_holdout/results/D3-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 3, with the native-derived input control on both held-out onsets. |
| [D3-native_derived.json](isolated_timing_holdout/results/D3-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 3, with the native-derived input control. |
| [D3-native_derived.log](isolated_timing_holdout/results/D3-native_derived.log) | Worker log with the audited branch count for method D, seed 3, with the native-derived input control. |
| [D3-real.csv](isolated_timing_holdout/results/D3-real.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 3, with real teammate input on both held-out onsets. |
| [D3-real.json](isolated_timing_holdout/results/D3-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 3, with real teammate input. |
| [D3-real.log](isolated_timing_holdout/results/D3-real.log) | Worker log with the audited branch count for method D, seed 3, with real teammate input. |
| [D4-native_derived.csv](isolated_timing_holdout/results/D4-native_derived.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 4, with the native-derived input control on both held-out onsets. |
| [D4-native_derived.json](isolated_timing_holdout/results/D4-native_derived.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 4, with the native-derived input control. |
| [D4-native_derived.log](isolated_timing_holdout/results/D4-native_derived.log) | Worker log with the audited branch count for method D, seed 4, with the native-derived input control. |
| [D4-real.csv](isolated_timing_holdout/results/D4-real.csv) | Raw paired fault and no-fault branch outcomes for method D, seed 4, with real teammate input on both held-out onsets. |
| [D4-real.json](isolated_timing_holdout/results/D4-real.json) | Checkpoint, configuration, and code provenance for the raw replay records for method D, seed 4, with real teammate input. |
| [D4-real.log](isolated_timing_holdout/results/D4-real.log) | Worker log with the audited branch count for method D, seed 4, with real teammate input. |
| [manifest.json](isolated_timing_holdout/results/manifest.json) | Run-level record of fit and branch counts, fresh-layout checks, and hashes for the protocol, runner, and reused replay source. |
| [paired_by_seed.csv](isolated_timing_holdout/results/paired_by_seed.csv) | Per-seed differences between input designs for both windows, with shared at-risk layout counts and fault and no-fault outcomes. |
| [per_policy.csv](isolated_timing_holdout/results/per_policy.csv) | Assigned and eligible layouts, support and competing outcome counts, return, and the fault-minus-no-fault gap for each fit. |
| [summary.csv](isolated_timing_holdout/results/summary.csv) | Across-seed paired support-confirmation and competing-endpoint results by method, onset, and 10- or 25-step window. |


## unified_primary_p001

Adds the planned 1% freeze-start test condition to the primary panel, using 20 fixed unified policies and 100 matched cases per policy.

Start with [README.md](unified_primary_p001/README.md), [protocol.json](unified_primary_p001/protocol.json), [summary/summary.csv](unified_primary_p001/summary/summary.csv), [summary/paired_contrasts.csv](unified_primary_p001/summary/paired_contrasts.csv).

### Top-level files

| File | What it contains |
| --- | --- |
| [analyze_primary_p001.py](unified_primary_p001/analyze_primary_p001.py) | Checks matched cases, event streams, and run provenance, then computes per-seed statistics, pooled summaries, and paired contrasts. |
| [protocol.json](unified_primary_p001/protocol.json) | Locked 1% trigger rate, archived model set and source hashes, primary seed ranges, and evaluation endpoints. |
| [README.md](unified_primary_p001/README.md) | Test design, fixed checkpoint selection, audit requirements, and commands to repeat or summarize this condition. |
| [run_primary_p001.py](unified_primary_p001/run_primary_p001.py) | Runs the fixed-policy evaluations and records the completed jobs. Keeps completed jobs when a run resumes. |

### results

| File | What it contains |
| --- | --- |
| [run_plan.json](unified_primary_p001/results/run_plan.json) | Run start time, protocol hash, and model list with checkpoint and configuration hashes. |

### results/A0

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/A0/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/A0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/A0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/A0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/A0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/A0/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/A0/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/A0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/A1

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/A1/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/A1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/A1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/A1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/A1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/A1/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/A1/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/A1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/A2

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/A2/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/A2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/A2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/A2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/A2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/A2/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/A2/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/A2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/A3

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/A3/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/A3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/A3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/A3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/A3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/A3/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/A3/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/A3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/A4

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/A4/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/A4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/A4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/A4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/A4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/A4/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/A4/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/A4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/B0

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/B0/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/B0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/B0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/B0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/B0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/B0/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/B0/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/B0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/B1

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/B1/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/B1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/B1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/B1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/B1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/B1/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/B1/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/B1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/B2

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/B2/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/B2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/B2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/B2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/B2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/B2/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/B2/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/B2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/B3

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/B3/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/B3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/B3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/B3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/B3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/B3/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/B3/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/B3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/B4

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/B4/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/B4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/B4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/B4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/B4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/B4/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/B4/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/B4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/C0

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/C0/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/C0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/C0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/C0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/C0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/C0/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/C0/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/C0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/C1

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/C1/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/C1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/C1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/C1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/C1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/C1/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/C1/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/C1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/C2

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/C2/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/C2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/C2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/C2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/C2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/C2/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/C2/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/C2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/C3

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/C3/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/C3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/C3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/C3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/C3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/C3/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/C3/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/C3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/C4

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/C4/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/C4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/C4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/C4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/C4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/C4/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/C4/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/C4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/D0

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/D0/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/D0/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/D0/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/D0/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/D0/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/D0/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/D0/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/D0/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/D1

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/D1/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/D1/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/D1/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/D1/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/D1/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/D1/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/D1/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/D1/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/D2

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/D2/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/D2/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/D2/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/D2/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/D2/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/D2/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/D2/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/D2/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/D3

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/D3/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/D3/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/D3/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/D3/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/D3/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/D3/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/D3/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/D3/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### results/D4

| File | What it contains |
| --- | --- |
| [runner.log](unified_primary_p001/results/D4/runner.log) | Per-model runner completion record with the output location and completed episode count. |
| [test/across_seed_summary.csv](unified_primary_p001/results/D4/test/across_seed_summary.csv) | Means and available standard deviations of episode metrics across the training seeds included in this run. |
| [test/episodes.csv](unified_primary_p001/results/D4/test/episodes.csv) | One row per evaluated episode, with layout and freeze seeds, terminal outcome, step count, return, and freeze exposure. |
| [test/manifest.json](unified_primary_p001/results/D4/test/manifest.json) | Evaluation settings and completion record, including policy identifiers, seed choices, and the test conditions. |
| [test/per_run_summary.csv](unified_primary_p001/results/D4/test/per_run_summary.csv) | Episode metrics aggregated by method, training seed, and freeze probability, including completion and failure rates. |
| [test/performance.pdf](unified_primary_p001/results/D4/test/performance.pdf) | PDF plot of success rate and mean team return at the tested freeze probabilities. |
| [test/performance.png](unified_primary_p001/results/D4/test/performance.png) | PNG copy of the success-rate and team-return plot. |
| [test/recoveries.csv](unified_primary_p001/results/D4/test/recoveries.csv) | One row per recorded freeze event, with the selected robot, start and resume steps, support changes, and recovery or terminal status. |

### summary

| File | What it contains |
| --- | --- |
| [audit.json](unified_primary_p001/summary/audit.json) | Audit totals for models, case pairs, episodes and freeze events, plus the protocol hash and run-plan verification. |
| [paired_contrasts.csv](unified_primary_p001/summary/paired_contrasts.csv) | Paired B–A and D–C seed-level success and return differences on the same 1% cases. |
| [per_seed.csv](unified_primary_p001/summary/per_seed.csv) | Outcome counts, success rates, returns, and realized frozen-step exposure by method and training seed. |
| [summary.csv](unified_primary_p001/summary/summary.csv) | Mean outcome, return, and exposure measures and sample variation across training seeds for each method. |


## evidence

Holds the crossed scene and freeze-stream evaluation. The four cells cross primary and second-panel layout seeds with primary and second-panel freeze seeds.

Start with [crossed_scene_freeze/README.md](evidence/crossed_scene_freeze/README.md), [crossed_scene_freeze/protocol.json](evidence/crossed_scene_freeze/protocol.json), [crossed_scene_freeze/results/paired_contrasts.csv](evidence/crossed_scene_freeze/results/paired_contrasts.csv), [crossed_scene_freeze/results/source_shifts.csv](evidence/crossed_scene_freeze/results/source_shifts.csv).

### crossed_scene_freeze

| File | What it contains |
| --- | --- |
| [protocol.json](evidence/crossed_scene_freeze/protocol.json) | Defines the crossed cells, seed offsets, checkpoint identities, episode count, metrics, and source-shift estimands. |
| [README.md](evidence/crossed_scene_freeze/README.md) | Explains the four crossed cells, the matched layout and freeze keys, the contrasts, and the recovery of the interrupted SP jobs. |

### crossed_scene_freeze/results

| File | What it contains |
| --- | --- |
| [crossed_episodes_4000.csv](evidence/crossed_scene_freeze/results/crossed_episodes_4000.csv) | Episode outcomes across PP, PS, SP and SS, combining the reused diagonal cases and newly evaluated hybrid cases. |
| [freeze_stream_audit.json](evidence/crossed_scene_freeze/results/freeze_stream_audit.json) | Records how many episodes, shared streams, and event records were checked for matching freeze schedules. |
| [paired_contrasts.csv](evidence/crossed_scene_freeze/results/paired_contrasts.csv) | Paired success-rate contrasts B-A, D-C, C-A, and D-B for each crossed cell, with five training-seed estimates. |
| [per_seed.csv](evidence/crossed_scene_freeze/results/per_seed.csv) | Outcome counts, success rates, and mean returns for each cell, method, and training seed. |
| [source_shifts.csv](evidence/crossed_scene_freeze/results/source_shifts.csv) | Effects associated with switching scene sources or freeze-stream sources and their interaction for each method contrast. |
| [summary.csv](evidence/crossed_scene_freeze/results/summary.csv) | Cell- and method-level success, floor failure, timeout, and return summaries across the available fits. |

### crossed_scene_freeze/results/PS

| File | What it contains |
| --- | --- |
| [seed_0/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_0/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in the original PS run with primary layouts and second-panel freeze streams. |
| [seed_0/test/episodes.csv](evidence/crossed_scene_freeze/results/PS/seed_0/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_0/test/manifest.json](evidence/crossed_scene_freeze/results/PS/seed_0/test/manifest.json) | Evaluation settings and run provenance for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_0/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_0/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_0/test/performance.pdf](evidence/crossed_scene_freeze/results/PS/seed_0/test/performance.pdf) | PDF performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_0/test/performance.png](evidence/crossed_scene_freeze/results/PS/seed_0/test/performance.png) | PNG preview of the performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_0/test/recoveries.csv](evidence/crossed_scene_freeze/results/PS/seed_0/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_1/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/episodes.csv](evidence/crossed_scene_freeze/results/PS/seed_1/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/manifest.json](evidence/crossed_scene_freeze/results/PS/seed_1/test/manifest.json) | Evaluation settings and run provenance for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_1/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/performance.pdf](evidence/crossed_scene_freeze/results/PS/seed_1/test/performance.pdf) | PDF performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/performance.png](evidence/crossed_scene_freeze/results/PS/seed_1/test/performance.png) | PNG preview of the performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_1/test/recoveries.csv](evidence/crossed_scene_freeze/results/PS/seed_1/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_2/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/episodes.csv](evidence/crossed_scene_freeze/results/PS/seed_2/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/manifest.json](evidence/crossed_scene_freeze/results/PS/seed_2/test/manifest.json) | Evaluation settings and run provenance for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_2/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/performance.pdf](evidence/crossed_scene_freeze/results/PS/seed_2/test/performance.pdf) | PDF performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/performance.png](evidence/crossed_scene_freeze/results/PS/seed_2/test/performance.png) | PNG preview of the performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_2/test/recoveries.csv](evidence/crossed_scene_freeze/results/PS/seed_2/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_3/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/episodes.csv](evidence/crossed_scene_freeze/results/PS/seed_3/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/manifest.json](evidence/crossed_scene_freeze/results/PS/seed_3/test/manifest.json) | Evaluation settings and run provenance for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_3/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/performance.pdf](evidence/crossed_scene_freeze/results/PS/seed_3/test/performance.pdf) | PDF performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/performance.png](evidence/crossed_scene_freeze/results/PS/seed_3/test/performance.png) | PNG preview of the performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_3/test/recoveries.csv](evidence/crossed_scene_freeze/results/PS/seed_3/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_4/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/episodes.csv](evidence/crossed_scene_freeze/results/PS/seed_4/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/manifest.json](evidence/crossed_scene_freeze/results/PS/seed_4/test/manifest.json) | Evaluation settings and run provenance for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/PS/seed_4/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/performance.pdf](evidence/crossed_scene_freeze/results/PS/seed_4/test/performance.pdf) | PDF performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/performance.png](evidence/crossed_scene_freeze/results/PS/seed_4/test/performance.png) | PNG preview of the performance plots from the original PS run with primary layouts and second-panel freeze streams. |
| [seed_4/test/recoveries.csv](evidence/crossed_scene_freeze/results/PS/seed_4/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the original PS run with primary layouts and second-panel freeze streams. |

### crossed_scene_freeze/results/recovery

| File | What it contains |
| --- | --- |
| [assembled/SP/seed_0/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_0/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_0/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_0/test/manifest.json) | Evaluation settings and run provenance for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_0/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_0/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_1/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_1/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_1/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_1/test/manifest.json) | Evaluation settings and run provenance for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_1/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_1/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_2/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_2/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_2/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_2/test/manifest.json) | Evaluation settings and run provenance for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_2/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_2/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_3/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_3/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_3/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_3/test/manifest.json) | Evaluation settings and run provenance for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_3/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_3/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_4/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_4/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_4/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_4/test/manifest.json) | Evaluation settings and run provenance for the assembled SP run combining its original prefix and verified suffixes. |
| [assembled/SP/seed_4/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/assembled/SP/seed_4/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the assembled SP run combining its original prefix and verified suffixes. |
| [resume_plan.json](evidence/crossed_scene_freeze/results/recovery/resume_plan.json) | Lists the preserved SP episode count, missing episode count, and suffix jobs needed to complete the interrupted cell. |
| [suffix/SP/seed_0/D_0_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_0/D_0_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_0/D_0_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_0/D_0_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_0/D_0_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_0/D_0_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_0/D_0_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_0/D_0_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/C_39_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/C_39_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_1/D_0_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_1/D_0_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/C_44_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/C_44_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_2/D_0_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_2/D_0_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_3/D_1_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_3/D_1_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/C_30_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/C_30_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/across_seed_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/across_seed_summary.csv) | Evaluator summary by method and trigger rate across the training seeds in an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/episodes.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/manifest.json](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/manifest.json) | Evaluation settings and run provenance for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/per_run_summary.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/per_run_summary.csv) | Success, floor failure, timeout, return, and recovery summaries by method and training seed for an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/performance.pdf](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/performance.pdf) | PDF performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/performance.png](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/performance.png) | PNG preview of the performance plots from an SP suffix job that evaluated missing episodes. |
| [suffix/SP/seed_4/D_0_49/test/recoveries.csv](evidence/crossed_scene_freeze/results/recovery/suffix/SP/seed_4/D_0_49/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for an SP suffix job that evaluated missing episodes. |

### crossed_scene_freeze/results/SP

| File | What it contains |
| --- | --- |
| [seed_0/test/episodes.csv](evidence/crossed_scene_freeze/results/SP/seed_0/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the retained prefix of the interrupted SP run. |
| [seed_0/test/manifest.json](evidence/crossed_scene_freeze/results/SP/seed_0/test/manifest.json) | Evaluation settings and run provenance for the retained prefix of the interrupted SP run. |
| [seed_0/test/recoveries.csv](evidence/crossed_scene_freeze/results/SP/seed_0/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the retained prefix of the interrupted SP run. |
| [seed_1/test/episodes.csv](evidence/crossed_scene_freeze/results/SP/seed_1/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the retained prefix of the interrupted SP run. |
| [seed_1/test/manifest.json](evidence/crossed_scene_freeze/results/SP/seed_1/test/manifest.json) | Evaluation settings and run provenance for the retained prefix of the interrupted SP run. |
| [seed_1/test/recoveries.csv](evidence/crossed_scene_freeze/results/SP/seed_1/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the retained prefix of the interrupted SP run. |
| [seed_2/test/episodes.csv](evidence/crossed_scene_freeze/results/SP/seed_2/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the retained prefix of the interrupted SP run. |
| [seed_2/test/manifest.json](evidence/crossed_scene_freeze/results/SP/seed_2/test/manifest.json) | Evaluation settings and run provenance for the retained prefix of the interrupted SP run. |
| [seed_2/test/recoveries.csv](evidence/crossed_scene_freeze/results/SP/seed_2/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the retained prefix of the interrupted SP run. |
| [seed_3/test/episodes.csv](evidence/crossed_scene_freeze/results/SP/seed_3/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the retained prefix of the interrupted SP run. |
| [seed_3/test/manifest.json](evidence/crossed_scene_freeze/results/SP/seed_3/test/manifest.json) | Evaluation settings and run provenance for the retained prefix of the interrupted SP run. |
| [seed_3/test/recoveries.csv](evidence/crossed_scene_freeze/results/SP/seed_3/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the retained prefix of the interrupted SP run. |
| [seed_4/test/episodes.csv](evidence/crossed_scene_freeze/results/SP/seed_4/test/episodes.csv) | Per-episode outcomes, returns, and freeze exposure for the retained prefix of the interrupted SP run. |
| [seed_4/test/manifest.json](evidence/crossed_scene_freeze/results/SP/seed_4/test/manifest.json) | Evaluation settings and run provenance for the retained prefix of the interrupted SP run. |
| [seed_4/test/recoveries.csv](evidence/crossed_scene_freeze/results/SP/seed_4/test/recoveries.csv) | Per-freeze onset, agent, return to support, and outcome records for the retained prefix of the interrupted SP run. |


## code

Contains the scripts that build, audit, and recover the crossed layout and freeze-stream evaluation.

Start with [analysis/evaluate_crossed_scene_freeze.py](code/analysis/evaluate_crossed_scene_freeze.py).

### analysis

| File | What it contains |
| --- | --- |
| [evaluate_crossed_scene_freeze.py](code/analysis/evaluate_crossed_scene_freeze.py) | Runs the two hybrid layout and freeze-stream combinations, checks them against the two archived combinations, and summarizes the four cells. |
| [recover_crossed_scene_freeze.py](code/analysis/recover_crossed_scene_freeze.py) | Recovers the interrupted SP evaluation by retaining validated prefix episodes, running only the remaining suffix, and assembling the completed cell. |
