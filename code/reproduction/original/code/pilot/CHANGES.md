# Method A: critic-only widening, seed 0

- Change: centralized critic MLP hidden widths 64,64 -> 128,128. Keep Tanh, two hidden layers, state features (48), scalar value output, and critic objective unchanged.
- Purpose: see whether more value-function capacity helps, without confounding it with a deeper network, changed activation, changed observations, or new PPO settings. Wider does not guarantee better policy performance.
- Controls: fresh seed 0, actor architecture and initial tensors verified against A81; neither actor weights nor optimizer loaded from a checkpoint. Original simulation, reward, and source snapshot. Same 4,096,000 frames, 450-step cap, 64x64 rollout, fixed LR .0003, gamma .99, lambda .95, clip .20, entropy .005, 15 PPO epochs, minibatch 1024, actor advantage normalization off. No freezing or team observation.
- The wider critic may consume a different number of RNG draws during setup; do not claim identical training trajectories. Use identical fixed scenario seed pairs in evaluation.
- Compare the final checkpoint to A81 on 100 matched p=0 development episodes, and evaluate both on a second, separate set of 100 episodes. Only one training seed was tested. Keep old files untouched.
- Artifacts: training-settings.json, training/training-job.json, training/progress.json, comparison.csv, and individual evaluation manifests and episodes.
