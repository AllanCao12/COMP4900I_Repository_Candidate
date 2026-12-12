# Historical tuned experiment launchers

`run_multiseed.py` and `run_extension_100.py` are exact copies from the original tuned experiment directory. The first driver trained or reused checkpoints and evaluated the first 50 cases. The second added 50 fixed test cases per checkpoint and rate. The [original tuned protocol](../../../evidence/raw_evaluations/tuned_primary/protocol.json) records method hashes for the original orchestration scripts `../../tuned/B/run_B64.py` and `../../tuned/D/run_D.py`.

These scripts preserve how the historical experiment was run. They assume that the original A-D snapshots, protocols, checkpoints and result folders are co-located in the original working layout. Some references are absolute paths from that computer. The archive stores each protocol beside its corresponding results. See the [original 50-case run](../../../evidence/raw_evaluations/tuned_primary/) and the [100-case extension protocol](../../../evidence/raw_evaluations/tuned_extended/protocol_100.json), which sits with the [added cases](../../../evidence/raw_evaluations/tuned_extended/).

From the complete archive root, use the CPU Python environment from the top-level README for portable evaluation. The example evaluates tuned model B0 on the contiguous 100-case test panel recorded by both 50-case batches. Pick a fresh output folder.

```cmd
"%BALANCE_PYTHON%" -B run_model.py evaluate tuned B0 --episodes 100 --probabilities 0 0.05 0.1 0.2 --output .\tuned_B0_rerun
```

| Historical script | SHA-256 |
| --- | --- |
| `run_multiseed.py` | `8f6f85a363ba05a1ef5213db5d6fd479943feac32261e82cbcfa37a1a3210abd` |
| `run_extension_100.py` | `f084917759ef63649454c8a8bddc6ce4f5879e1e7f9e8f90f3f9122025bbeb9a` |
| `../../tuned/B/run_B64.py` | `cea4837e58428d6df77758a950092a8c2478ef92cc62472270921502e71a5991` |
| `../../tuned/D/run_D.py` | `df105f07a0c6bc916846efb0993cf436b402523af11c846b6bec1e30e0379850` |
