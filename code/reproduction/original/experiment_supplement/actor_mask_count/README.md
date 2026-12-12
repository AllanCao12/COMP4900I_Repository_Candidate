# Actor-loss sample-count control

The control trains the clean native-observation actor with the original A environment and recipe. In each rollout, it draws a separate random subset of collected agent-steps and masks them from the actor and entropy terms. The number masked equals the number of actual frozen agent-steps in the original B rollout with the same training seed and batch index. The experiment retains every transition for critic and GAE estimation. The recorded mask is checked in the PPO buffer before all 15 epochs.

The locked protocol specifies seeds 0–2, 4,096,000 environment frames, and the same first 50 primary and 50 second-panel cases at 0% and 20%. The included learning curves are from the exact archived original B checkpoint fits. Their SHA-256 hashes are recorded in the protocol. At training and analysis time, the scripts check them against the recorded hashes and also verify the corresponding B checkpoint and configuration against the archive index.

Use the CPU environment from the paper archive. From this folder, run each training seed with its own new output directory. Replace the quoted paths with local paths.

```text
python -B train_actor_thinning.py --seed 0 --output "PATH_TO_FITS/seed_0"
python -B train_actor_thinning.py --seed 1 --output "PATH_TO_FITS/seed_1"
python -B train_actor_thinning.py --seed 2 --output "PATH_TO_FITS/seed_2"
python -B evaluate_actor_thinning.py --training "PATH_TO_FITS" --evaluation "PATH_TO_EVALS"
python -B evaluate_actor_thinning.py --training "PATH_TO_FITS" --evaluation "PATH_TO_EVALS" --summary "PATH_TO_SUMMARY"
```

The training checks include the per-batch masked and retained counts, the fixed mask at each subsequent epoch, the archived optimizer settings and completed update counts. The primary comparisons are A-thin minus the original A and the original B minus A-thin, at each test rate and panel. The analysis uses five-step freezes, the original 450-step deadline and deterministic actions. Each panel reuses the same three fitted seed pairs.

The bundled fits are under `models/` and the 600 control episode evaluations are under `evaluations/`. The analysis verifies 1,200 shared frozen-event prefixes and reconciles 13,394 control freeze events. The `summary/` folder includes seed-level and panel-level outcomes, paired differences and the audit record. To independently recompute the packaged summaries, run:

```text
python -B evaluate_actor_thinning.py --training models --evaluation evaluations --summary "PATH_TO_NEW_SUMMARY"
```

The matching unit is the number of eligible actor terms in each collected rollout batch. Random thinning leaves the underlying environment clean and produces a different pattern of retained terms from physical freezes. The experiments can show how reducing the number of clean actor terms affects these fits, but the residual difference does not separate the effects of learned behavior, encountered states or the intervention's selective masking. The control covers the native actor configuration.
