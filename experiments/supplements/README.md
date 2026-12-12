# Supplementary experiments

Each folder contains the recorded protocol or evaluation data. Summary tables and audit scripts are under [analysis/supplements](../../analysis/supplements/).

| Folder | What it covers |
| --- | --- |
| [actor_mask_count](actor_mask_count/) | Tests whether using fewer actor-loss samples can explain the cost of training with freezes. |
| [capacity_control](capacity_control/) | Compares real teammate motion with native-derived inputs using actors of the same size. |
| [crossed_scene_freeze](crossed_scene_freeze/) | Crosses initial layouts and freeze random streams to check sensitivity to both sources of variation. |
| [duration_stress](duration_stress/) | Compares five- and ten-step freezes at matched nominal frozen-step exposure. |
| [factorial_completion](factorial_completion/) | Completes the seven-seed comparisons across the primary, second, and fresh test sets for Tables 19–20. |
| [horizon_diagnostic](horizon_diagnostic/) | Extends matched evaluations from 450 to 500 steps to see which timeouts later finish. |
| [independent_replication](independent_replication/) | Adds training seeds 5 and 6 for the A/B training contrast and D input contrast. |
| [isolated_freeze](isolated_freeze/) | Pairs a single scheduled freeze with a no-fault replay to measure geometric support afterward. |
| [isolated_timing_holdout](isolated_timing_holdout/) | Tests the isolated-freeze result on new layouts at two later fault timings. |
| [payload_stress](payload_stress/) | Compares two payload masses with the same fitted policies for Table 21. |
| [uncertainty_audit](uncertainty_audit/) | Estimates exploratory ranges by resampling paired training seeds and test cases. |
| [unified_primary_p001](unified_primary_p001/) | Evaluates the 20 fixed unified policies at a 1% freeze-start probability. |

For detailed instructions, [prepare a reproduction workspace](../../README.md#reproduce-the-report-and-run-the-archived-tests) and open the original study README under `experiment_supplement/`. The crossed study is under `experiment_supplement/evidence/crossed_scene_freeze/` in that workspace.
