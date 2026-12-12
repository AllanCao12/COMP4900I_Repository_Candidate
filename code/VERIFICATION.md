# Candidate verification

Run context: Windows CMD on June, Python 3.11.8, CPU PyTorch 2.9.1+cpu and TorchVision 0.24.1+cpu. Package versions in the active environment matched [requirements.txt](requirements.txt); pytest was 9.2.0. The environment was already installed. Commands used this [candidate README](../README.md), fresh system-temp output, and, where specified, the disposable historical workspace.

| Entry exercised | Result |
| --- | --- |
| Indexed model verification | 34 index entries loaded and verified across unified, tuned and pilot. Reused models account for 31 distinct checkpoint/config pairs in this index. Supplement models have separate protocols and provenance. |
| Fixed A3, five primary clean cases | All five episode rows matched the archive field for field (four deliveries and one floor failure). |
| Fixed B0, two primary cases at 20% | Both episode rows and all 102 recovery-event rows matched the original B0 branch field for field, including seed keys. |
| Training entry point | One A/seed-0 batch of 4,096 CPU frames completed and produced a run-level config.pkl and checkpoint_4096.pt. The formal budget per fit is 4,096,000 frames. |
| Prepare and test | 2,298 manifest entries copied and hash-checked. The four unified implementation modules together with the native-derived observation test yielded 53 passes and one CUDA-only skip. |
| Five-seed analysis and figures | 8,000 matched episode rows verified. Five regenerated CSVs matched archived fields. All three regenerated SVGs matched the source plot files byte for byte. The Figure 1 entry starts from archived training windows. |
| Seven-seed audit and assembly | Audit covered 52 evaluation branches and 2,460 episode schedule prefixes. The assembler checked 12,460 selected rows and 312,081 freeze events. All six regenerated CSVs matched the archived tables field for field, including 160 paired contrast rows. |
| Appendix analyses | A1 checked four crossed cells (4,000 episodes), A2 checked 1,000 earlier-stop prefixes and A3 checked 2,000 schedule-stress episodes. The payload analyze-only entry completed. Recomputed A1, A2, A3 and A5 source tables matched the corresponding archived CSVs field for field. A4 is included in the seven-seed checks above. |

The two extra smoke runs use the same CMD setup as the root README. Run these from the candidate root with fresh destinations.

```cmd
"%BALANCE_PYTHON%" -B code\run_model.py evaluate unified B0 --episodes 2 --probabilities .20 --output "%BALANCE_RUN%\test_B0"
set "OMP_NUM_THREADS=4"
set "MKL_NUM_THREADS=4"
"%BALANCE_PYTHON%" -B code\unified\reproduce_training.py --method A --seed 0 --device cpu --frames 4096 --save-folder "%BALANCE_RUN%\fit_smoke"
```

Scope: verification reused an existing CPU environment and archived measurements. A clean installation, full-budget refits, a complete new simulation sweep, GPU execution, a remote clone and instructor access remain untested. The published fitted policies and evidence are included so the archived analyses can be reproduced independently of those longer runs.
