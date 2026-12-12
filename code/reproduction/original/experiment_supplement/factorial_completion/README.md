# Seven-seed factorial completion

`protocol.json` fixes the comparison matrix, checkpoint selection and case offsets. Seeds 0–4 use the archived unified A/B/C/D checkpoints and capacity-control C/D checkpoints. Seeds 5–6 use the archived independent-replication A/B/D and D-control checkpoints and the newly fitted C and C-control checkpoints in `models/`. `CN` and `DN` denote C and D fitted with the native-derived input control. Raw evaluator rows retain the underlying method (`C` or `D`).

Run these commands with the archived environment installed and the archive directory as the working directory. Use a fresh output directory to reproduce the archived test outputs.

```powershell
python -B experiment_supplement/factorial_completion/evaluate_completion.py --phase all --workers 6 --output ../factorial_evaluation_reproduction
python -B experiment_supplement/factorial_completion/evaluate_completion.py --phase all --audit-only --output ../factorial_evaluation_reproduction
python -B experiment_supplement/factorial_completion/audit_completion.py --evaluation ../factorial_evaluation_reproduction --summary ../factorial_audit_reproduction.json
```

To refit the four added checkpoints, use the following commands in a writable copy of the archive with `experiment_supplement/factorial_completion/models/` moved aside. Training uses four CPU threads per worker. Import checks the full frame budget, actor shape and saved training invariants and records the resulting hashes. A refit produces its own model hashes.

```powershell
python -B experiment_supplement/factorial_completion/train_completion.py --output ../factorial_training_reproduction --workers 4
python -B experiment_supplement/factorial_completion/evaluate_completion.py --import-training ../factorial_training_reproduction --import-only
```

Each evaluation branch has its own `provenance.json` and `test/` directory. The sidecar records archive-relative checkpoint and configuration paths and SHA-256 hashes, together with the protocol, source and raw-table hashes. The archived evaluator's raw manifest can retain a host-specific checkpoint path. Pair episodes using the `episode_seed` and `freeze_seed` columns. The standalone D5/D6 primary suffix has local episode indices 0–49 and aligns with primary case indices 50–99.

The 38 previously fitted models and four added models contribute 30 fresh cases each at $p=0.20$. At $p=0$ and $p=0.20$, each added C seed contributes 100 primary and 50 second-panel cases, each added C-control seed contributes 50 primary-prefix and 50 second-panel cases, and each D seed 5–6 contributes 50 primary-suffix cases. The evaluator's audit checks raw branches against the fixed matrix, including seed ranges, result counts, termination fields and freeze-event accounting. The matched-panel analyses combine these rows with previously archived evaluations.
