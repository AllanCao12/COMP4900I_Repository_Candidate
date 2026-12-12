# Targeted replication on two new training seeds

The locked protocol adds seeds 5 and 6 for the A/B training contrast and the D real-teammate versus native-derived input contrast. All eight models are fresh full-budget CPU fits with the archived training settings. The design targets these two comparisons. The other comparisons in the main factorial and capacity study retain their original five seeds.

For A/B, the primary panel uses the original 100 cases. For the D input comparison, it uses the original first 50 cases. For both contrasts, the second panel uses 50 cases. Both evaluate the 0% and 20% test conditions on the same cases used by the earlier fits.

`models/` contains the audited checkpoints and training records. `evaluation/` contains the raw per-panel cases and their summaries. N denotes the native-derived D control. The audit matches task settings, optimizer and GAE invariants against the archived unified fits. It verifies the actual D encoder and actor parameter counts, the completed episode matrix and each matched freeze prefix through the earlier endpoint.

Use the archive's Python environment. From the archive root, the following commands rerun the fits or verify the existing evaluation. The first command needs an empty output directory for new training.

```text
python -B experiment_supplement/independent_replication/train_replication.py --output fresh_replication_runs --workers 4
python -B experiment_supplement/independent_replication/audit_dependencies.py
python -B experiment_supplement/independent_replication/evaluate_replication.py --output experiment_supplement/independent_replication/evaluation --summarize-only
python -B experiment_supplement/independent_replication/audit_targeted_uncertainty.py
```

To rerun evaluation of the included checkpoints, omit `--summarize-only` and supply a fresh output directory. To import newly trained checkpoints, use a working copy without an existing `models/` directory and add `--import-training` pointing to the fresh training output.
