# Experiment evidence

> Commands in this guide use the [reproduction workspace](../../README.md#reproduce-the-report-and-run-the-archived-tests). File links below point to the organized archive.

Start with the [reviewed project report](../../report/COMP4900_Project_Report_Reviewed.html) for the findings and the [archive README](../../README.md) for reproduction commands.

| Folder | What it contains |
| --- | --- |
| [seed_extension/](seed_extension) | The five-seed primary panel, including [8,000 episode records](seed_extension/controlled_episodes_8000.csv) and the summaries behind Figures 3–4 and Tables 4–7. |
| [scene_followup/](scene_followup) | The second panel, with 2,000 evaluations of the same 20 checkpoints on new matched cases. See the [panel summary](../../analysis/evidence/second/summary.csv). |
| [raw_evaluations/](raw_evaluations) | Per-checkpoint episode and freeze-event records. The recorded protocols are stored beside their results. See the [original tuned run](raw_evaluations/tuned_primary/protocol.json), [100-case tuned extension](raw_evaluations/tuned_extended/protocol_100.json), and [original unified run](raw_evaluations/unified_original/protocol.json). |
| [historical_analysis/](../../analysis/evidence/historical_analysis) | Earlier three-seed summaries, checkpoint manifests, and the archived report review. It also contains the three Unified A learning curves and the [windowed values for Figure 5](../../analysis/evidence/historical_analysis/baseline_a_training_windows.csv). |
| [mixed_training_counts/](mixed_training_counts) | Original B/D training logs and a count of samples eligible for the actor loss. |
| [pilot/](pilot) and [untrained_sanity/](untrained_sanity) | The early deadline check and the matched-case comparison between trained and untrained A. |

The final seven-seed analysis combines the primary and second panels with additional fits and fresh cases. Its files are in the [factorial supplement](../supplements/factorial_completion).

## Earlier tuned and unified evidence

These filenames are used by the existing scripts or linked from the archive README.

| File | What it contains |
| --- | --- |
| [all_episodes.csv](all_episodes.csv) | The 4,800 episode records from the earlier separately tuned comparison. |
| [verified_summary.csv](../../analysis/evidence/tuned/verified_summary.csv) and [verified_per_seed.csv](../../analysis/evidence/tuned/verified_per_seed.csv) | The tuned comparison summaries used to build Figures 1–2. |
| [unified_episodes.csv](unified_episodes.csv) | The original three-seed unified episode records, which are included in the 8,000-episode primary panel. |
| [tuned_recovery_events.csv](tuned_recovery_events.csv) and [unified_original_recovery_events.csv](unified_original_recovery_events.csv) | Freeze-event and support-confirmation records for the earlier tuned and original unified comparisons. |
