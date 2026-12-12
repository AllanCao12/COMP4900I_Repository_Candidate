# Parameter-matched teammate-observation control

The archived C and D policies encode real teammate motion. The new C and D controls have the same 7,284-parameter actor and encode two state-varying vectors built from the native observation. The vectors are the ball's and beam's positions and velocities relative to the observing agent in global axes. No new information, simulator state, random inputs or actor parameters are added to the control. The centralized critic, task, training settings and schedule follow the archived unified run.

The comparison pairs each control fit with the archived real-teammate fit for the same training seed. It uses seeds 0-4, the final 4,096,000-frame checkpoints, 50 paired scene and freeze seeds per panel, and test trigger probabilities of 0% and 20%. The original C/D results and both scene panels were available before controls 0-2 were trained. The protocol was extended to the remaining two original seeds before controls 3-4 were trained, after the results for seeds 0-2 were available. The original protocol remains in protocol_initial.json, and the extended protocol and both paired seed offsets are in protocol.json.

The two panels reuse the same five fits. The analysis reports the paired input contrasts, the difference between C and D input contrasts at each rate, and the change in each input contrast from 0% to 20%. These secondary comparisons are descriptive and operate on five independent training seeds.

Both arms can use the full encoder, but the distributions of ball, beam and teammate motion differ. The contrast measures the value of the two feature constructions within the tested architecture and training recipe. The original and new fits use four CPU threads. A 16,384-frame diagnostic on original D seed 0 found numerical differences between two- and four-thread training. The initially launched two-thread controls were stopped before any final checkpoint or control test result, and all reported fits were started over with four threads.

## Reproduce the control

From this folder, use the same Python environment as the main archive and set BALANCE_PYTHON to its executable. An explicit --archive path can precede the train or evaluate subcommand. Defaults work with this folder inside experiment_supplement or in the standalone supplement beside the main archive.

    "%BALANCE_PYTHON%" -B control.py train --method C --seed 3 --output .\new_C3

The final checkpoint is in the run folder next to its matching config and observation_control.json. Evaluating a control requires the control evaluator so the two slots use the same native-derived transform as training.

    "%BALANCE_PYTHON%" -B control.py evaluate --checkpoint models\C3\checkpoints\checkpoint_4096000.pt --output .\eval_C3
    "%BALANCE_PYTHON%" -B audit_checkpoints.py
    "%BALANCE_PYTHON%" -B analyze.py
    "%BALANCE_PYTHON%" -B audit_freeze_prefix.py
    "%BALANCE_PYTHON%" -B -m pytest -q -p no:cacheprovider test_control.py

Archived controls 0-2 were tagged with the SHA-256 of protocol_initial.json. To re-evaluate those weights, work in a separate copy of this folder and copy protocol_initial.json over protocol.json before running control.py evaluate. For all-seed verification and analysis use the bundled extended protocol.

The checkpoint audit checks the model and configuration hashes, full training signatures, BenchMARL training source hashes, and completed optimizer and GAE updates against the original real-teammate fits. Analyze reads the two archived panels and the evaluations/ directory and refreshes the summary CSVs. The freeze-prefix audit compares freeze events through the earlier stopping time in each episode pair and checks each episode's recorded frozen-step exposure. A native observation test checks the patched slots against the simulator objects after movement, verifies their invariance to the unused teammate tensors, and checks the actor's common inputs and critic state, including the original own-freeze flag.
