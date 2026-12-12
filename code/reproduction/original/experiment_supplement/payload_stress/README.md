# Paired payload-mass sensitivity

The archived D real-teammate and equally sized native-derived actors were compared at package masses 5 and 6.25 in VMAS. The trained policies and the first 20 indexed second-panel layouts and freeze streams are shared across masses. The heavy-payload rollouts use five-step freezes at a 20% start probability and the original 450-step deadline. The archived mass-5 results were available before the test. [The locked protocol](protocol.json) specifies the selection and endpoints.

The runner changes the package-mass argument during construction of the perturbed VMAS instance. It audits the package mass and inertia and the other entity masses and inertias. Initial physical state and freeze state match bitwise. Actor observations match between masses within each input design. Every heavy rollout agrees with the archived reference in freeze start times and selected robots through the shorter episode, while the physical trajectories and stopping times can diverge. The first two mass-5 episodes of every fit are also replayed to verify their outcomes, returns and complete freeze-event logs.

`paired_episodes.csv` preserves the old and new endpoint for each matched layout, seed and input design. `per_fit.csv`, `by_mass.csv`, `paired_seed_contrasts.csv`, `mean_contrasts.csv` and `paired_shift_by_seed.csv` report the terminal outcomes, paired differences and seed-level shifts. The two transition tables show all paired outcome changes between input designs and between masses. `prefix_audit.csv` records the observed common freeze prefix length and matching initial-state hashes. Each fit directory contains the raw new and integrity-replay records, freeze events and source, checkpoint and reference-data provenance.

Floor contact is a competing terminal outcome within the fixed deadline. It can be compared alongside success and timeout. The mass shift is a physical sensitivity check on fixed policies in this simulator and reused panel subset.

From the archive root, use the pinned project environment.

```powershell
python -B experiment_supplement/payload_stress/run_payload.py --archive . --output payload-rerun --workers 2
```

Use `--smoke` with a separate output folder to test a reduced set of reference and heavy replays. Use `--analyze-only` with an existing result directory to confirm the paired matrix and regenerate the aggregates without new simulations.
