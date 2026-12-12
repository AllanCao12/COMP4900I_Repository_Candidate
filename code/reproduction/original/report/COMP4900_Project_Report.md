# Cooperative Ball Transport Under Temporary Action Freezes

COMP4900I project report

Allan Jialin Cao and Jia Ling Lin

## Abstract

We study cooperative ball transport by three MAPPO agents in VMAS Balance. A shared-recipe factorial varies mixed-freeze training and a mean-pooled teammate encoder. The completed factorial uses seven training seeds at the clean and 20% endpoints. Mixed training reduced mean clean success under both actor designs. At a 20% freeze-start probability, its mean success differences for native-input actors were +6.9, +8.9 and +5.2 percentage points across the primary, second and fresh layout panels. The joint exploratory 95% bootstrap range excluded zero on the primary panel and included zero on the second and fresh panels. The clean and mixed encoder variants tied on the fresh panel. At matched actor size, D with real teammate input averaged +6.6, +6.3 and +1.0 percentage points above its native-derived control on the three panels. All three joint exploratory 95% ranges included zero. Later isolated faults showed a smaller mean deficit in ten-step geometric support confirmation with real inputs. With the payload mass increased by 25% on a second-panel subset, success fell from 29.3% to 8.6% for D and from 21.4% to 3.6% for its input control. The results quantify completion and geometric support in the tested simulator conditions.

## 1. Introduction

Carrying a load on a shared beam requires robots to coordinate both movement and support. When one robot temporarily loses actuation, the remaining robots must keep the load stable while continuing toward the goal. A simulator lets us test this disturbance repeatedly under matched starting conditions. We ask three questions: does mixed-freeze training trade clean performance for resilience under heavier interruptions, does the teammate observation and encoder help, and which failure modes limit completion? Separately tuned policies provide context; the shared-recipe factorial comparison is the main evidence for the first two questions.

## 2. Background

Proximal policy optimization (PPO) limits the incentive for large policy changes through a clipped surrogate objective [1]. MAPPO adapts PPO to cooperative multi-agent problems by using a centralized value critic during training and decentralized actor inputs during execution [2]. We use generalized advantage estimation (GAE) to form advantage targets [3] and implement the variants in BenchMARL [4] with VMAS for vectorized two-dimensional physics [5]. For teammate information, we use a shared encoder followed by mean pooling. This design is inspired by Deep Sets [6]: changing the order of the two teammate observations leaves their pooled embedding unchanged.

Prior work on teammate malfunction uses learned inter-agent relationships to help teams adapt [7]. Our question is whether relative teammate motion and exposure to randomized freezes help a fixed MAPPO policy complete a cooperative transport task. Li et al. distinguish maintaining performance during disturbances from recovering afterward [8]. We measure task completion under repeated freezes separately from the return of geometric support after an individual agent regains control. The repeated-freeze diagnostic includes interruptions that can preempt recovery. Separate isolated-fault replays measure the timing of geometric support following one interruption.

## 3. Model

### 3.1 Task and intervention

Three agents move a ball supported by a beam to a goal, starting from the native randomized VMAS Balance layout. The default package mass is 5 (simulator units). Section 4.19 tests sensitivity to a mass of 6.25. During each simulator step, each agent requests a continuous two-dimensional action in [-1, 1]². With no event in progress, a Bernoulli trial with parameter p starts a freeze and chooses one agent uniformly. A freeze lasts five simulator steps including the triggering step, unless the episode ends sooner. A new event can start immediately after the preceding one. Only the frozen agent's executed input is set to zero. Its observations, inertia and contacts continue to evolve. The simulator state includes the physical state, the active agent, the freeze timer, the episode's value of p and the step counter. The joint transition advances physics using the overridden actions. Each policy conditions on the agent's own observation, and the team objective is to maximize expected discounted shared return. The scheduler publishes the actor's own freeze flag before the action for that step. Teammates' flags, the remaining duration and p are hidden from the actor. This design assumes immediate knowledge of one's own actuation loss. The trigger probability p is evaluated on steps with no active freeze.

Let d_t be the ball-to-goal distance. The native shared reward is progress, 100(d_t − d_{t+1}), with a −10 penalty on ground contact. We classify beam or ball contact with the floor as failure, ball–goal overlap in the absence of failure as success, and reaching 450 steps without either terminal event as timeout. Evaluation uses the native reward for all configurations. In the earlier, separately tuned comparison, D alone adds +5 on successful training transitions. The unified comparison uses the native reward for all four methods during both training and evaluation.

### 3.2 Observations and architecture

For each configuration, all three agents use the same actor parameters, with no explicit messages or agent-specific policy. All four configurations share the same native observation and own-status input. The table separates the actor's execution-time information from the training-only centralized critic input.

| Input block | Contents | Scope |
|:--|:--|:--|
| Native physical observation (16 scalars) | Own position and velocity (4); own position minus ball and beam positions (4); ball position minus goal position (2); ball and beam velocities (4); beam angular velocity and beam orientation modulo pi (2). | All actors; the critic concatenates one such block per agent. |
| Own freeze flag (1 scalar) | Whether this agent's requested action is overridden at this step. | All actors, including A and C at test time; not the critic. |
| Relative teammate motion (2 x 4 scalars) | Teammate position minus own position and teammate velocity minus own velocity, for each of the two teammates. | C and D actors only; no explicit teammate IDs or freeze flags. |

A and B feed 17 scalars to the actor head. C and D start with 25 raw scalars. A shared 4-to-32-to-16 Tanh encoder maps each teammate vector; averaging the two embeddings yields a 16-feature vector. Concatenating it with the 17 common inputs gives 33 actor-head features. Swapping the rows leaves the pooled embedding unchanged. All four actor heads have two 64-unit Tanh hidden layers and parameterize a bounded continuous action distribution. The original proposal described a teammate-encoded critic. The training-only centralized critic follows the updated presentation. It receives 48 native scalars (3 x 16) and uses two 64-unit Tanh hidden layers. No actor receives the start probability or remaining duration.

The same per-agent flag drives both observation and override on that step. Every agent whose action is applied sees its own flag at zero. For a fixed feedforward policy with an unchanged override, clamping that input to zero at evaluation would therefore leave executed deterministic actions unchanged. This does not predict the effect of retraining without the flag. Active agents can react to visible physical motion instead.

The additional inputs may help a policy respond to a teammate's motion before the beam tilts, but the native inputs already expose tilt and angular velocity. Small gains would not show that teammate sensing is irrelevant: the experiment changes both the information and how it is encoded, and teammate motion alone does not uniquely identify a freeze.

### 3.3 Optimization and earlier tuned configurations

PPO retains each requested action and its recorded policy log probability. An agent-step whose action was overridden contributes zero to the direct policy and entropy losses. The reduction and any actor advantage normalization use the included terms. GAE and critic targets retain every transition. Goal and floor outcomes are terminal states. A step-limit timeout is a truncation. The value estimator can bootstrap at a truncation, and its advantage trace stops at either boundary. The same freeze mask rule applies to the original four methods. Original A and C retain every actor term during training because their scheduled freeze probability is zero.

| Method | Teammate encoder | Training p | GAE λ | Actor adv. normalization | Learning rate | Train-only success bonus |
|:--|:--|:--|--:|:--|:--|--:|
| A (baseline) | No | 0 | .950 | No | .0003 fixed | 0 |
| B | No | Mixed | .950 | Yes | .0003 → .0001 | 0 |
| C | Yes | 0 | .900 | No | .0003 fixed | 0 |
| D | Yes | Mixed | .925 | Yes | .0003 → .0001 | +5 |

Mixed means sampling p uniformly from {0, .01, .05, .10, .20} at each episode reset. B and D start the linear learning-rate decay after the first 25% of the frame budget. Common settings include γ=.99, PPO clip=.20, entropy coefficient=.005, 15 PPO epochs, a 4,096-frame batch (64 environments × 64 steps), and 1,024-frame minibatches. All runs start from fresh weights for their training seed. The recipes were developed on earlier scenarios and locked before formal evaluation. Because some optimizer settings and the training reward differ, comparisons are between complete configurations rather than controlled estimates of the separate effects of freeze exposure, teammate sensing or reward shaping.

## 4. Experiments

In the earlier tuned comparison (Sections 4.1 and 4.2), each method uses the checkpoint at 4,096,000 environment frames for three independent training seeds (0, 1 and 2). At each of four evaluation rates (0%, 5%, 10%, 20%), we run 100 cases per checkpoint, yielding 4,800 episode evaluations. The same 100 scenario seed/freeze seed pairs are reused across all 12 checkpoints and all rates; this pairs scenario draws but does not guarantee the same realized event schedule across rates or different episode lengths. The test pairs were not used for recipe selection. Evaluation has no learning, uses deterministic actions, and preserves the 450-step horizon. The 1% condition from the planning document is in the mixed-training distribution. Section 4.14 evaluates it with the unified policies.

Policy labels A–D are shorthand for the four configurations, not single checkpoint files. The appendix identifies the files underlying both comparisons and the pilot.

The primary metrics are task success and undiscounted team return, counting the shared reward once per step. The tuned comparison summarizes three seed-level scores. The original unified rate sweep summarizes five. Section 4.18 completes a seven-seed comparison at the clean and 20% endpoints. Reusing scenes across policies pairs the evaluations, and the units of training replication are the fitted seeds. We report floor failures and timeouts separately. A terminal event on step 450 supersedes timeout; if floor contact and target overlap coincide, floor failure takes precedence. The realized frozen-step fraction counts simulator steps with any agent frozen, divided by the episode length and averaged across episodes. The behavioral diagnostics use beam tilt, projected spacing imbalance and the return of geometric support after control resumes (three consecutive contacts from below, using gap tolerance 0.01). This metric also counts re-confirmed support when contact was never lost; an interrupted event is recorded separately. These proxies are descriptive and conditioned on the observed trajectories. Unrecovered or interrupted events are not assigned a zero recovery time.

### 4.1 Success and return in the earlier tuned comparison

| Freeze-start probability | A | B | C | D |
|:--|--:|--:|--:|--:|
| 0% | 82.0 ± 12.1 | 49.7 ± 14.0 | 76.0 ± 13.9 | 60.0 ± 5.6 |
| 5% | 68.0 ± 12.5 | 47.7 ± 14.0 | 67.3 ± 9.1 | 60.3 ± 1.5 |
| 10% | 55.0 ± 7.0 | 42.3 ± 13.7 | 53.0 ± 3.0 | 50.0 ± 2.6 |
| 20% | 34.3 ± 4.2 | 39.0 ± 6.2 | 31.3 ± 8.0 | 39.0 ± 1.7 |

Table 1. Episode success (%), mean ± sample standard deviation across training seeds, with 100 episodes per seed and condition.

![Success under action freezes](figure_1_success.svg)

Figure 1. Task success at each tested freeze-start probability. Small points are individual training seeds; whiskers are ±1 sample standard deviation, not confidence intervals.

A led at the three lower probabilities. C ran close to A at 5% (67.3% vs. 68.0%), while the advantage did not reverse at higher p. At 20%, B and D each succeeded in 117 of 300 episodes, 14 more than A and 23 more than C. The mean drop from 0% to 20% was 47.7 percentage points for A and 44.7 for C, versus 10.7 for B and 21.0 for D. That smaller decline coincided with lower starting performance: at 0%, B and D trailed A by 32.3 and 22.0 points, respectively. A's lead is therefore specific to the tested lower rates; the mixed configurations did not dominate overall.

| Freeze-start probability | A | B | C | D |
|:--|--:|--:|--:|--:|
| 0% | 141.3 ± 2.2 | 137.4 ± 6.9 | 141.1 ± 2.9 | 140.5 ± 0.6 |
| 5% | 138.5 ± 2.1 | 137.7 ± 5.0 | 140.1 ± 3.3 | 140.9 ± 0.8 |
| 10% | 134.6 ± 2.7 | 132.8 ± 6.3 | 134.9 ± 4.5 | 137.5 ± 1.6 |
| 20% | 125.1 ± 3.8 | 126.9 ± 5.8 | 124.2 ± 7.2 | 130.8 ± 2.3 |

Table 2. Undiscounted shared team return, mean ± sample standard deviation across training seeds.

![Team return under action freezes](figure_2_return.svg)

Figure 2. Team return under the same evaluation reward for all four configurations. The D training bonus is excluded for every plotted point.

D had the highest mean team return at the three nonzero rates, despite lower success than A at 5% and 10%. The native reward values progress toward the goal as well as penalizing floor contact, so an unsuccessful episode can still earn substantial return. At 20%, D scored 130.8 versus B's 126.9 while matching B's success count. In the clean condition, the observed seed-level ranges were 69% to 93% for A and 67% to 92% for C. In contrast, the observed D success rates at 20% were 38%, 38% and 41%. Three seeds are too few to establish that D is intrinsically less variable.

The progress terms cancel when summed over an episode: the undiscounted native return is 100 times the reduction in ball-to-goal distance, minus 10 if the episode ends on floor contact. There is no separate speed term. In the earlier tuned comparison at 20%, D's mean return exceeded B's by 3.89 despite equal success counts. Only 0.37 units came from 11 fewer floor failures out of 300. With matched starting layouts, the remaining 3.52 units correspond to ending approximately 0.035 simulator units closer to the goal on average across all outcomes; this calculation does not isolate timeouts.

### 4.2 Failure modes and behavioral diagnostics in the earlier tuned comparison

| Method | Freeze p | Success | Floor failure | Timeout | Mean frozen-step exposure |
|:--|--:|--:|--:|--:|--:|
| A | 0% | 246 | 4 | 50 | 0.0% |
| A | 5% | 204 | 7 | 89 | 20.9% |
| A | 10% | 165 | 8 | 127 | 35.6% |
| A | 20% | 103 | 13 | 184 | 55.1% |
| B | 0% | 149 | 5 | 146 | 0.0% |
| B | 5% | 143 | 4 | 153 | 21.0% |
| B | 10% | 127 | 10 | 163 | 35.7% |
| B | 20% | 117 | 14 | 169 | 55.4% |
| C | 0% | 228 | 1 | 71 | 0.0% |
| C | 5% | 202 | 2 | 96 | 20.9% |
| C | 10% | 159 | 6 | 135 | 35.8% |
| C | 20% | 94 | 15 | 191 | 55.3% |
| D | 0% | 180 | 0 | 120 | 0.0% |
| D | 5% | 181 | 1 | 118 | 21.0% |
| D | 10% | 150 | 2 | 148 | 35.7% |
| D | 20% | 117 | 3 | 180 | 55.3% |

Table 3. Outcomes over 300 evaluations per method and rate; exposure is averaged over the individual episodes.

Timeouts were the dominant unsuccessful outcome (2,140 of 2,235 unsuccessful episodes, or 95.7%). The low floor-failure count of D is therefore not equivalent to high completion reliability. At 20% p, about 55% of team steps had one agent frozen, rather than 20%. For a fixed p > 0 and k-step events, an uninterrupted run has on average (1 - p)/p unfrozen steps between events, giving a long-run frozen fraction of kp / (1 + (k - 1)p). For k = 5, this predicts 20.8%, 35.7% and 55.6% exposure at p = 5%, 10% and 20%, respectively. The measured rates are similar across configurations. Finite episodes and early termination can shift them away from the long-run values.

We also logged absolute beam tilt, projected spacing imbalance, the distance between the projected ball position and the centre of geometrically supporting agents, and event-level support recovery. Re-confirmed support occurred for 28–30% of logged freezes at 20% p (depending on method), versus 68–70% at 5%. This comparison does not show that recovery itself slowed: the opportunity to confirm support changes with interruption frequency, and a new freeze can interrupt tracking before support is confirmed. Conditional recovery time among completed events alone would omit interrupted events. We make no causal claim that spacing, tilt or recovery drove the success differences.

### 4.3 Development, challenges and reproducibility

Both formal comparisons keep native randomized starts. The original written proposal specified a 200-step limit and no freeze flag. The updated project presentation specified the actor's own flag, with other agents' flags hidden. We used a 450-step horizon in both formal comparisons after exploratory evaluation. A separate pilot compared 450- and 500-step evaluations of the same checkpoints. In this pilot, Tuned-Native-Clean-s0 reached the goal in steps 451–500 in 4 of 30 original timeouts across two 100-case panels, and Pilot-Native-Clean-WideCritic-s0 did so in 6 of 75. The replay for Pilot-Native-Clean-WideCritic-s0 (scenario seed 2020084, freeze seed 2520084) stayed near the goal, with distance 0.107 at step 450 and 0.110 at 500. A Tuned-Native-Clean-s0 replay (scenario seed 2020058, freeze seed 2520058) remained farther away, with distances 1.700 and 1.739. These examples illustrate two timeout trajectories. The pilot informed the treatment of timeouts and the decision to fix critic width at 64 units per layer for the formal comparison. Evaluation uses the native reward for all four methods, with success and return reported separately.

The main model index lists 34 model references and 31 distinct checkpoint/configuration pairs. Its file checks compare SHA-256 hashes and load each actor and its saved task configuration. The parameter-matched control models have a separate audit. The tuned tables were reconstructed from 24 raw evaluation outputs, including both 50-case batches for each model. The packaged implementation suite checks native no-freeze behavior, scheduler/reset behavior, teammate-order invariance and the 450-step terminal boundary. It yielded 52 passes and one CUDA-only skip on each of the archived unified and tuned evaluation code snapshots. Rerunning the unified suite together with the native-derived observation test yielded 53 passes and one CUDA-only skip. Commands, test sources and logs are in verification/implementation_tests and experiment_supplement/capacity_control.

Baseline check. Unified-Native-Clean-s0 completed 16/20 clean scenarios, versus 0/20 for a fresh, untrained actor with the same architecture and deterministic action rule. Their mean native team returns were 145.9 and -13.2, respectively. Figure 5 in the appendix shows the available learning curves for A seeds 0–2. The 20 scenes are a fixed prefix of the controlled no-freeze evaluation panel. The untrained weights are regenerated with seed 0 and serve as a sanity check alongside the trained A baseline.

### 4.4 Controlled comparison with a shared training recipe

The tuned comparison asks how four selected configurations perform. The additional 2 x 2 comparison asks a different question: what changes when we add freeze exposure in training, teammate sensing with its encoder, or both, while using the same optimizer settings and reward? The common recipe came from earlier development on A and was then fixed across methods. A is the clean-training baseline with native observations plus its own status flag. B differs from A by drawing an episode-level freeze-start probability uniformly from {0, .01, .05, .10, .20}. C differs from A by adding relative teammate motion and the shared mean-pooled encoder. D includes both changes. This defines four contrasts: B minus A and D minus C for freeze training, and C minus A and D minus B for the observation-and-encoder package. The difference between the two freeze-training contrasts describes whether their size depends on the encoder condition.

All four conditions use the native progress and floor-contact reward. Runs used VMAS 1.5.2, BenchMARL 1.5.2, TorchRL 0.10.1, TensorDict 0.10.0 and CPU PyTorch 2.9.1. One environment frame is one transition in one simulator instance. Each run uses the 64-by-64 critic, fixed learning rate .0003, discount .99, GAE lambda .95, no actor advantage normalization, PPO clip .20, entropy coefficient .005, 15 epochs, 4,096 frames per batch and 1,024 frames per minibatch. GAE is computed once per rollout batch. The budget is 4,096,000 environment frames per fit. The freeze mask and critic targets follow Section 3.3. Mixed training changes which states the policy encounters and excludes frozen agent-steps from the actor-loss reduction. The teammate input and encoder also change together. The actor has 5,572 parameters in A/B and 7,284 in C/D, including the larger input layer and the encoder.

Each unified training run collected 12,288,000 agent-steps across the three agents. The archived mixed-training logs show that B's freeze mask excluded 7.76–7.93% of collected actor terms and D's excluded 7.73–7.87%. Training used equal environment frame budgets and optimizer update counts. The direct policy losses used different numbers and compositions of collected agent-steps. The batch-level logs and checkpoint identities are in evidence/mixed_training_counts.

The experiment started with seeds 0-2, then added seeds 3-4 using the same fixed recipe. A seeds 1 and 2 reuse two audited baseline checkpoints that match the common recipe. The other 18 fits started from fresh weights. A seed 0 was trained again because the earlier archive had insufficient training metadata for an exact audit. All 20 fits were evaluated at the full frame budget. The five seeds are training replicates within each method. Matching the numerical training seeds across methods pairs the reported scores, while actor architectures can initialize different weights.

The primary scene panel uses 100 scene seeds (3081743–3081842) with freeze seeds 500,000 higher. This panel differs from the development and tuned-comparison panels. Each checkpoint was evaluated on those same 100 paired draws at each of 0%, 5%, 10% and 20% freeze-start probability, with five-step freezes and a 450-step horizon. Evaluation uses the TanhNormal policy's deterministic action rule and one simulator environment per episode. The 8,000 evaluations therefore repeat the same 100 scenario/freeze-seed pairs across test rates and policies. Checkpoint weights stay fixed throughout evaluation.

| Test p | A | B | C | D |
| :-- | --: | --: | --: | --: |
| 0% | 75.2 ± 6.6 | 46.8 ± 7.6 | 61.8 ± 4.0 | 40.4 ± 8.0 |
| 5% | 63.6 ± 7.4 | 47.0 ± 9.8 | 57.4 ± 1.9 | 41.8 ± 8.8 |
| 10% | 46.6 ± 8.7 | 44.2 ± 9.9 | 43.8 ± 3.3 | 37.6 ± 8.6 |
| 20% | 24.2 ± 6.1 | 30.0 ± 6.3 | 23.0 ± 5.3 | 24.8 ± 5.0 |

Table 4. Controlled comparison on the primary scene panel. Success (%) is the mean ± sample standard deviation across five training seeds. Each seed contributes 100 episodes per test probability.

![Success in the controlled comparison](figure_3_success.svg)

Figure 3. Success on the primary scene panel under the shared training recipe. Individual scores for all five training seeds are shown alongside the mean and ±1 sample standard deviation.

| Test p | B − A | D − C | C − A | D − B | Interaction |
| :-- | --: | --: | --: | --: | --: |
| 0% | −28.4 | −21.4 | −13.4 | −6.4 | +7.0 |
| 5% | −16.6 | −15.6 | −6.2 | −5.2 | +1.0 |
| 10% | −2.4 | −6.2 | −2.8 | −6.6 | −3.8 |
| 20% | +5.8 | +1.8 | −1.2 | −5.2 | −4.0 |

Table 5. Mean paired success differences across five training seeds, in percentage points. Positive values favor the first method in each pairwise contrast. The interaction is the descriptive difference (D − C) − (B − A).

Mixed training reduced success for every seed at 0% and 5%, both with and without the encoder. At 10%, the direction of each contrast varied across seeds. At 20%, B had the highest mean success at 30.0%, compared with 24.2% for A. Four seeds favored B and one tied. D averaged 24.8% versus 23.0% for C, with three of five seeds favoring C. The observed 20% contrast was most consistent for B versus A.

Adding the teammate features and their encoder yielded no consistent success gain. For clean training, C trailed A by 13.4 points at 0% and by 1.2 points at 20%. At 20%, three seeds favored C. For mixed training, D trailed B by 5.2 points on average at 20%. The interaction at 20% averaged −4.0 points and ranged from −17 to +15 by seed. The experiment compares the feature-and-encoder package as implemented under this training recipe.

![Team return in the controlled comparison](figure_4_return.svg)

Figure 4. Undiscounted native team return on the primary scene panel across the same five seeds. Return credits physical progress even if the episode times out.

A had the highest mean success at 0%, 5% and 10% in both comparisons. At 20%, tuned B and D tied on success, while unified B led on both success and return. The tuned comparison uses different optimization settings, a training reward change for D, and a separate test panel. Two baseline checkpoints (A seeds 1 and 2) are shared. This comparison supplies context for the controlled experiment.

### 4.5 What the episode and freeze logs explain

| Method | Success | Floor failure | Timeout | Mean return |
| :-- | --: | --: | --: | --: |
| A | 121 | 33 | 346 | 121.1 |
| B | 150 | 20 | 330 | 126.8 |
| C | 115 | 60 | 325 | 115.7 |
| D | 124 | 26 | 350 | 123.9 |

Table 6. Controlled outcomes on the primary panel at 20% freeze-start probability, out of 500 evaluations per method across five training seeds.

Across the primary panel, 4,082 of 4,459 unsuccessful episodes (91.5%) timed out. At 20%, B succeeded in 56 matched cases where A did not and missed 27 of A's successes. D gained 60 successes relative to C and missed 51 of C's successes. D had 34 fewer floor failures and 25 more timeouts than C, for a net gain of nine successes. Each method timed out in at least 325 of 500 evaluations at 20%.

Of 3,541 successes in these 450-step runs, 24 occurred by step 200 and all 24 were in the clean condition. At 20%, B trailed A by 19 cumulative successes at step 350, led by 3 at step 400 (90 versus 87), and led by 29 at step 450 (150 versus 121). Most of its net advantage emerged in the last 50 steps. These thresholds describe existing trajectories and keep all episodes in the denominator. The full evaluation horizon matters when interpreting the final success difference.

On the primary panel, the mean episode-level frozen-step fraction across methods ranged from 20.4% to 20.6%, 35.3% to 35.4%, and 55.1% to 55.4% at trigger probabilities of 5%, 10%, and 20%, respectively. The gap between the trigger probability and exposure arises because each event persists for five steps.

We analyzed post-freeze support confirmation among events in which the frozen agent lacked geometric support during at least one frozen step, regardless of whether it supported the beam before the freeze. The tracker logs the first confirmation of three consecutive below-beam geometric contacts after release. A new freeze on any agent or episode termination ends follow-up for that event. The analysis applies a ten-step window to those timestamps, starting at scheduled release.

On the primary panel, 20,042 of 30,367 eligible events (66.0%) at a 5% trigger probability met the confirmation criterion, compared with 20,397 of 81,336 (25.1%) at 20%. A new freeze preempted confirmation in 8,052 events (26.5%) at 5% and 58,449 (71.9%) at 20%, including events where the next freeze started immediately. Events are pooled across the five seeds, with multiple events per episode. These measurements describe the opportunity to confirm geometric support across recurring interruptions. They cannot isolate recovery speed following a single fault or measure load-bearing force.

### 4.6 Scope and reproducibility

The controlled comparison fixes the reward and optimizer and varies the two method components as implemented. Section 4.10 compares teammate motion with native-derived motion inputs at the same actor architecture and parameter count under the shared recipe. The four main test rates and the 1% follow-up are in the mixed-training distribution. Separate diagnostics test a single isolated fault and a recurring schedule that changes duration and frequency at equal nominal stationary exposure. The reported comparisons apply to the simulator, payload, robot count and fault conditions studied here.

The implementation also had to separate the action the policy requests from the action applied to the simulator. Replacing the stored sampled action with the executed zero would mismatch the action and its PPO log probability. Keeping the request and masking its actor and entropy terms handles that transition without discarding the physical consequences from the critic. A second difficulty was attributing differences after tuning each method separately; the separate shared-recipe experiment controls the optimizer and reward instead of comparing the best numbers across incompatible recipes.

The evidence package includes raw evaluation records, paired outcomes, training protocols, implementation tests and a checkpoint index. The five-seed primary tables and Figures 3-4 can be regenerated from the 8,000 controlled episode records. The unit of training replication is the seed. Means and standard deviations describe variation among these five fits per method. The uncertainty audit uses 40,000 seeded bootstrap draws to resample paired training seeds and matched evaluation cases. It also resamples the two dimensions separately. Within each panel, a sampled case keeps all of its paired outcomes together. A sampled training seed keeps the corresponding policies aligned across panels. The resulting percentile ranges are exploratory and describe sensitivity to the available fits and cases.

### 4.7 Independent training-seed follow-up

Seeds 3 and 4 were added after the initial comparison at seeds 0–2. All four configurations were trained from scratch with the same fixed budget and settings. The protocol fixed B−A and D−C at 20% as the primary contrasts before the extra fits. Evaluation used the primary scene panel and contributed 3,200 of its 8,000 episode evaluations.

Paired success differences at 20% (percentage points; positive favors the first method).

| Contrast | Seed 0 | Seed 1 | Seed 2 | Seed 3 | Seed 4 | Original mean | New mean | All five mean |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| B-A | +0.0 | +6.0 | +11.0 | +10.0 | +2.0 | +5.7 | +6.0 | +5.8 |
| D-C | +15.0 | +10.0 | -6.0 | -6.0 | -4.0 | +6.3 | -5.0 | +1.8 |
| C-A | -16.0 | -10.0 | +7.0 | +4.0 | +9.0 | -6.3 | +6.5 | -1.2 |
| D-B | -1.0 | -6.0 | -10.0 | -12.0 | +3.0 | -5.7 | -4.5 | -5.2 |

Table 7. Paired success contrasts at 20% on the primary panel, grouped by the original and follow-up training seeds.

B−A averaged +6.0 percentage points across the two new seeds, close to the original +5.7. D−C averaged −5.0 points across the new seeds, reversing the original +6.3. C−A also reversed between the two batches. All five training seeds contribute to the primary analysis.

### 4.8 Second scene-panel evaluation

We evaluated all 20 fixed unified checkpoints on a second panel to check how the two endpoint contrasts depend on the sampled scenes and freeze streams. The protocol fixed 50 paired draws per checkpoint and condition, with scene seeds 3093671–3093720 and freeze seeds 3567201–3567250. These ranges are disjoint from the primary and tuned evaluation panels. Evaluation used 0% and 20% freeze-start probabilities, the same five-step freeze and the same 450-step horizon. The 2,000 episodes come from the same five training seeds and simulator distribution as the primary comparison. We report the two panels separately.

| Test p | A | B | C | D |
| :-- | --: | --: | --: | --: |
| 0% | 75.6 ± 10.9 | 51.6 ± 6.2 | 71.2 ± 2.7 | 44.8 ± 6.6 |
| 20% | 21.2 ± 6.4 | 28.8 ± 4.4 | 18.0 ± 5.8 | 28.4 ± 4.3 |

Table 8. Second-panel success (%), mean ± sample standard deviation across five training seeds. Each seed contributes 50 episodes per method and test probability.

| Test p | Contrast | Primary panel mean | Second panel mean | Second-panel differences, seeds 0–4 |
| :-- | :-- | --: | --: | :-- |
| 0% | B−A | −28.4 | −24.0 | −28, −12, −40, −6, −34 |
| 0% | D−C | −21.4 | −26.4 | −16, −20, −24, −36, −36 |
| 20% | B−A | +5.8 | +7.6 | +2, +8, +12, +16, 0 |
| 20% | D−C | +1.8 | +10.4 | +4, +22, +6, +8, +12 |

Table 9. Paired success contrasts in percentage points across the two evaluation panels.

At 0%, mixed training reduced success at every seed in both actor configurations, as on the primary panel. At 20%, four seeds favored B and one tied on each panel. D−C was positive for all five seeds on the second panel, including seeds 3 and 4, which had been negative on the primary panel. The descriptive training-by-encoder interaction changed from −4.0 to +2.8 points. Both seed sources changed between the panels. Section 4.9 crosses those sources to quantify their contributions within the chosen samples.

The teammate-feature comparison remained small at 20% on the second panel (C−A = −3.2 points and D−B = −0.4). B and D finished within one success of each other (72 versus 71 of 250). Their mean returns were 128.5 and 127.0, compared with 124.2 for A and 115.4 for C. Across both test rates on the second panel, 1,055 of 1,151 unsuccessful episodes (91.7%) timed out. The full outcome table and run records are in evidence/scene_followup/results.

### 4.9 Crossed scene and freeze-stream evaluation

We crossed the two scene-seed sources and two freeze-seed sources at a 20% freeze-start probability. The matched-source cells use the first 50 primary-panel cases and all 50 second-panel cases. At each of the 50 case indices, the two scene seeds and two freeze seeds produce four pairings. All four cells use the same 20 policies, five-step freezes and 450-step horizon. Each cell contains 1,000 episode evaluations. The four cells total 4,000 evaluations, including 2,000 new episodes. The reused primary cases form a 50-case subset, so their contrasts differ from the full primary-panel estimates in Table 9.

| Scene source | Freeze-stream source | B − A (pp) | D − C (pp) |
| :-- | :-- | --: | --: |
| Primary | Primary | +5.2 | +1.2 |
| Primary | Second | +4.4 | −1.6 |
| Second | Primary | +9.2 | +6.8 |
| Second | Second | +7.6 | +10.4 |

Table 10. Paired success differences at a 20% freeze-start probability. Values average the five training-seed differences, each measured on 50 paired cases.

Mean B−A was positive in all four cells. Switching from primary to second scenes increased B−A by 3.6 points on average across the two freeze-stream sources. Switching from primary to second freeze streams changed it by −1.2 points on average. For D−C the corresponding shifts were +8.8 and +0.4 points. The D−C scene shift was +5.6 with primary streams and +12.0 with second streams. The stream shift changed sign across scene sets, from −2.8 on primary scenes to +3.6 on second scenes. These results describe the four paired combinations of these sampled seed sets and reuse the same five training seeds. Episode records, recovery provenance and seed-level contrasts are in experiment_supplement/evidence/crossed_scene_freeze/results. The logged freeze starts and agent identities matched for shared freeze streams up to each episode's stopping time.

### 4.10 Parameter-matched observation control

We trained ten C and D controls using seeds 0-4, the shared recipe, four CPU threads and the full 4,096,000-frame budget. Each control retains the same encoder, actor head and 7,284 actor parameters as its real-teammate counterpart. The control encodes the ball and beam positions and velocities relative to the observing agent. Both vectors are reconstructed from its native observation. The common actor inputs, centralized critic, reward and training freeze condition are held fixed within each pair.

We evaluated the ten control checkpoints on the first 50 primary cases and all 50 second-panel cases at 0% and 20% freeze-start probability. Each control uses the same scenario and freeze seed as its archived counterpart. The first six controls were designed after the original C/D results were available. Controls for seeds 3 and 4 were specified before training those controls, with the first six results available. The 2,000 control episodes and 2,000 reused original episodes provide five paired training replications per method. Both panels reuse the same fitted policy pairs.

| Panel | Test p | Method | Real (%) | Control (%) | Difference (pp) | Seeds 0-4 (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Primary | 0% | C | 67.2 | 67.2 | 0.0 | -2/+12/0/-16/+6 |
| Primary | 20% | C | 27.6 | 30.4 | -2.8 | -16/-12/+6/-4/+12 |
| Primary | 0% | D | 40.0 | 34.0 | +6.0 | 0/+12/+12/+14/-8 |
| Primary | 20% | D | 28.8 | 22.0 | +6.8 | +4/+16/+8/0/+6 |
| Second | 0% | C | 71.2 | 73.2 | -2.0 | +4/+14/-16/-12/0 |
| Second | 20% | C | 18.0 | 21.2 | -3.2 | +2/-18/-4/-12/+16 |
| Second | 0% | D | 44.8 | 38.0 | +6.8 | +2/+6/+26/+8/-8 |
| Second | 20% | D | 28.4 | 23.6 | +4.8 | +4/+10/+4/0/+6 |

Table 11. Success in 450 steps. Each row covers 50 cases per training seed and 250 matched case-seed pairs per input design. Differences subtract native-derived control success from real-teammate success in the same seed and panel.

At 20%, the input differences in the primary and second panels were -2.8 and -3.2 percentage points for C and +6.8 and +4.8 for D. In both panels, D improved at four seeds and tied at seed 3. Its two additional training seeds averaged +3.0 points in each panel. For C, the first three seeds averaged negative differences in both panels and the additional seeds averaged +4.0 and +2.0 points. At 0%, D's panel differences were +6.0 and +6.8 points. At 20%, D with real teammate input recorded 8 floor failures to the control's 4 on the primary panel and 10 to the control's 2 on the second. Its mean native return was lower by 2.1 and 3.2 units, respectively.

| Panel | Secondary comparison | Mean (pp) | SD (pp) | Seeds 0-4 (pp) |
| --- | --- | --- | --- | --- |
| Primary | D minus C input contrast at 0% | +6.0 | 16.3 | +2/0/+12/+30/-14 |
| Primary | D minus C input contrast at 20% | +9.6 | 14.0 | +20/+28/+2/+4/-6 |
| Primary | 20% minus 0% input contrast in C | -2.8 | 15.4 | -14/-24/+6/+12/+6 |
| Primary | 20% minus 0% input contrast in D | +0.8 | 10.4 | +4/+4/-4/-14/+14 |
| Second | D minus C input contrast at 0% | +8.8 | 21.8 | -2/-8/+42/+20/-8 |
| Second | D minus C input contrast at 20% | +8.0 | 13.9 | +2/+28/+8/+12/-10 |
| Second | 20% minus 0% input contrast in C | -1.2 | 18.8 | -2/-32/+12/0/+16 |
| Second | 20% minus 0% input contrast in D | -2.0 | 13.6 | +2/+4/-22/-8/+14 |

Table 11a. Secondary paired contrasts, computed within training seed and test panel. SD is the sample standard deviation of five seed differences. The row comparing 20% and 0% subtracts the clean-test input contrast from the 20% input contrast.

At 20%, the D-minus-C input contrast averaged +9.6 and +8.0 points over five seeds. The two additional seeds averaged -1.0 and +1.0 points, respectively. D's change in the input contrast between 0% and 20% was +0.8 points on the primary panel and -2.0 on the second, with substantially larger variation across seeds. These comparisons describe two specific input constructions under one training recipe. The ball, beam and teammate motion vectors have different feature distributions. The protocol, checkpoints, training records, raw evaluations, seed-level comparisons and freeze-sequence audit are in experiment_supplement/capacity_control.

### 4.11 Effect of extending the evaluation deadline

We reran the first 25 cases from each original panel at a 20% freeze-start probability using the same 20 checkpoints. Each rerun uses a 500-step deadline, the archived policy's deterministic actions and the original scenario and freeze seeds. The 1,000 matched comparisons retain every prior success, floor failure and timeout in the denominator. We checked the outcome, return, frozen-step count and logged freeze sequence against the original records at their stopping time through step 450.

| Method | Success by 450 | Success by 500 | Timeout at 450 | Later success | Later floor failure | Still timed out at 500 |
| :-- | --: | --: | --: | --: | --: | --: |
| A | 62 | 94 | 175 | 32 | 0 | 143 |
| B | 73 | 120 | 168 | 47 | 1 | 120 |
| C | 55 | 86 | 170 | 31 | 1 | 138 |
| D | 69 | 102 | 177 | 33 | 2 | 142 |

Table 12. Outcomes across 250 matched episode evaluations per method. The final three columns partition the episodes timed out at 450 steps.

Of the 690 original timeouts, 143 (20.7%) succeeded in the additional 50 steps, 4 ended in floor contact, and 543 (78.7%) still timed out at 500. Across all 1,000 evaluations, success increased from 25.9% to 40.2%. The B-A success gap increased from 4.4 to 10.4 percentage points in the pooled subset. Its increase came from the primary subset, where B gained 26 successes and A gained 11. In the second subset both gained 21, leaving the gap at 4.0 points. In that subset, the pooled D count led B 41 to 39 at step 450, and the pooled B count led D 60 to 57 at step 500. D led B on the same three seeds at both deadlines, and one tie at 450 became a B lead. These comparisons show that deadline sensitivity can differ by method and scene sample. Full outcome counts and prefix checks are in experiment_supplement/horizon_diagnostic/results.

### 4.12 Support following a single isolated freeze

We evaluated the fixed C and D policies with real-teammate and native-derived inputs at seeds 0-4. We replayed each policy on 51 fresh layouts, once with a fault and once with no fault. The layout index was used to assign the interrupted robot, with 17 assignments per robot. The fault used the standard observation flag and zero-action override on steps 41-45. The recorded prefix of each branch pair agreed through step 40 or an earlier terminal step. We verified all 1,020 paired prefixes, the identity and action of the frozen agent, and the action requested and executed by every active agent within each branch.

We measured whether the assigned robot showed three consecutive supporting geometric states during steps 46-70. Floor contact and reaching the goal before confirmation were separate terminal outcomes. Early terminal episodes remain in the raw records. Four C pairs ended before the assigned event. One initiated fault was cut short by floor contact. For the between-input comparison, the table uses layouts that were active at step 41 for both input policies within the same method and seed.

| Method | Actor input | Layout-seed pairs | Confirmed with fault | Confirmed with no fault |
| --- | --- | --- | --- | --- |
| C | Real teammate | 252 | 245 | 245 |
| C | Native-derived | 252 | 234 | 242 |
| D | Real teammate | 255 | 249 | 249 |
| D | Native-derived | 255 | 250 | 250 |

Table 13. Geometric support confirmation within 25 post-release steps on the shared eligible layouts. The 2,040 raw branches also include the early terminations and the within-policy comparisons.

Taking the fault-minus-no-fault change within each input and then subtracting the native-derived change from the real-teammate change gave an equal-seed mean of +3.2 percentage points for C and 0.0 for D. For both D inputs, the 25-step confirmation status agreed within every eligible fault and no-fault pair. In the within-policy risk sets, fault and no-fault floor failures by step 70 were 3 and 2 for real C, 5 and 5 for control C, and 0 in both branches for both D inputs. Confirmation was common at 25 steps. An exploratory analysis at 10 post-release steps gave input differences in the fault change of +10.6 points for C and +9.4 for D, with variation across training seeds.

Among D case-seed pairs where both branches confirmed support within 25 steps after scheduled release, confirmation after the fault took longer in 247 of 249 real-input pairs and 245 of 250 native-derived pairs. The remaining pairs tied. The median post-release confirmation times were 5 and 6 steps after the fault, respectively, and 3 steps in both sham groups. These latency summaries condition on confirmation in both branches. The 10- and 25-step rates retain the eligible cases without confirmation.

The within-policy replay controls the pre-fault state, and both input policies use the same test layouts. Their learned actions can produce different states before the event. The endpoint includes agents that were already supporting and measures geometric contact. Counts conditional on having lost support are available in experiment_supplement/isolated_freeze along with the raw paired records, timing and provenance checks.

### 4.13 Longer freezes at matched nominal exposure

We tested the fixed 20 unified checkpoints on 50 fresh layout and freeze-seed pairs shared by both schedules. The reference uses a five-step freeze with a 20% start probability. The longer schedule uses ten steps with a start probability of 1/9 and lies outside the training schedule distribution. The nominal stationary frozen fraction is L p / [1 + (L - 1) p] for duration L and eligible-step trigger probability p, giving 5/9 in both schedules. The longer schedule changes how often episodes enter and leave a freeze. Measured exposure uses each rollout's actual stopping time. The test retains deterministic actions and a 450-step deadline.

| Test schedule | Method | Success % (mean ± SD) | Success / floor / timeout | Mean return | Mean frozen-step fraction (%) |
| --- | --- | --- | --- | --- | --- |
| 5 steps, 20% | A | 24.8 ± 6.4 | 62 / 19 / 169 | 119.5 | 54.96 |
| 5 steps, 20% | B | 30.0 ± 8.0 | 75 / 14 / 161 | 124.2 | 55.19 |
| 5 steps, 20% | C | 28.0 ± 9.1 | 70 / 33 / 147 | 112.9 | 55.20 |
| 5 steps, 20% | D | 22.8 ± 5.0 | 57 / 13 / 180 | 123.6 | 55.11 |
| 10 steps, 11.11% | A | 28.0 ± 6.3 | 70 / 17 / 163 | 120.3 | 55.24 |
| 10 steps, 11.11% | B | 32.0 ± 8.5 | 80 / 12 / 158 | 125.0 | 55.17 |
| 10 steps, 11.11% | C | 28.0 ± 9.1 | 70 / 29 / 151 | 115.8 | 55.44 |
| 10 steps, 11.11% | D | 21.6 ± 4.3 | 54 / 13 / 183 | 122.8 | 55.20 |

Table 14. Duration-stress results. Each row covers 250 case-seed pairs across five training seeds. The success standard deviations describe variation among those five seeds. The frozen-step fraction averages episode fractions.

The B-A contrast changed from +5.2 to +4.0 percentage points (-1.2 points). D-C changed from -5.2 to -6.4 points (-1.2 points). An independent replay matched the starts and assigned robots for all 67,467 logged freeze events and reconciled frozen steps to the episode endpoints. The paired contrasts describe a change of both duration and trigger probability on this fixed scene panel. The archived summary also gives the step-weighted frozen fraction and the seed-level contrasts. The protocol and episode records are in experiment_supplement/duration_stress.

### 4.14 Primary-panel evaluation at 1% freeze-start probability

We added the 1% trigger condition specified in the project plan. All 20 fixed unified checkpoints used the same 100 primary scene and freeze-seed pairs as in Section 4.4, with five-step freezes, deterministic actions and a 450-step deadline. The 2,000 evaluations use the same fitted policies and scene panel as the main comparison. The rate and pairing were fixed before these runs.

| Method | Success % (mean ± SD) | Native return (mean ± SD) | Mean frozen-step fraction (%) | Success / floor / timeout |
| --- | --- | --- | --- | --- |
| A | 75.2 ± 6.8 | 139.1 ± 6.4 | 4.63 | 376 / 17 / 107 |
| B | 46.6 ± 7.0 | 139.4 ± 2.1 | 4.62 | 233 / 7 / 260 |
| C | 63.0 ± 3.7 | 135.9 ± 4.2 | 4.49 | 315 / 24 / 161 |
| D | 42.0 ± 9.1 | 135.1 ± 3.0 | 4.63 | 210 / 12 / 278 |

Table 15. Unified primary-panel results at 1%. Means and sample standard deviations summarize five training-seed scores. The outcome counts total 500 episodes per method.

The mixed-training success differences were -28.6 percentage points for B minus A and -21.0 for D minus C. Each difference was negative for all five seed pairs. Actual mean frozen exposure ranged from 4.49% to 4.63% across methods. The approximately 4.8% theoretical stationary fraction reflects five frozen steps for each initiated event. The implementation audit reconciled 7,101 freeze events and verified matching event prefixes for 1,900 comparisons over the shared streams. The episode records and per-seed contrasts are in experiment_supplement/unified_primary_p001.

### 4.15 Targeted replication and paired uncertainty

We prespecified two additional training seeds, 5 and 6, for the A/B training contrast and the D real-teammate versus native-derived input contrast. The eight new policies were trained from fresh weights to 4,096,000 environment frames with the original CPU recipe and four threads. Evaluation reused the exact paired cases and used 100 primary cases for A/B, 50 primary cases for the D input contrast, and 50 second-panel cases for both. The 2,000 new trajectories were evaluated at 0% and 20%. The primary endpoints use 20%. The protocol and raw records are in experiment_supplement/independent_replication.

| Contrast | Panel | Test p | Seeds 0–4 | Seed 5 | Seed 6 | All 7 | Joint 95% range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-A | Primary | 0% | -28.4 | -8.0 | -15.0 | -23.6 | [-34.6, -13.0] |
| B-A | Primary | 20% | +5.8 | +15.0 | +4.0 | +6.9 | [+0.7, +13.7] |
| B-A | Second | 0% | -24.0 | -4.0 | -20.0 | -20.6 | [-34.0, -6.6] |
| B-A | Second | 20% | +7.6 | +16.0 | +8.0 | +8.9 | [-0.6, +19.1] |
| D real-native | Primary | 0% | +6.0 | -22.0 | +2.0 | +1.4 | [-10.3, +12.6] |
| D real-native | Primary | 20% | +6.8 | +14.0 | -2.0 | +6.6 | [-1.1, +14.9] |
| D real-native | Second | 0% | +6.8 | -20.0 | -8.0 | +0.9 | [-11.1, +13.7] |
| D real-native | Second | 20% | +4.8 | +22.0 | -2.0 | +6.3 | [-0.6, +15.1] |

Table 16. Paired success differences in percentage points. Joint ranges resample training seeds and matched evaluation cases. The earlier factorial and C/D input results use five seeds. The targeted rows in this table use seven. Section 4.18 completes the matched seven-seed endpoints.

Both additional A/B seeds favored A in clean operation and B at 20% on each panel. The increase in the B-A contrast from 0% to 20% was +30.4 and +29.4 points across seven seeds, with joint ranges of +20.0 to +41.0 and +14.3 to +44.6. For the D input comparison at 20%, the two additional seeds had opposite signs on both panels. The combined estimate was +6.4 points across the 100 cases on the two panels, with a joint range of +0.4 to +13.3 and the same seven fitted seed pairs. At 0%, both combined D input effects were close to zero. At 20%, D recorded 10 versus 7 floor failures with real and control inputs on the primary subset and 11 versus 9 on the second, out of 350 episodes per input in each panel. Mean native return differed by -0.82 and +0.22 units, respectively.

With the original five fits, the primary-panel B-A effect at 20% was +5.8 percentage points. The joint exploratory interval was -0.6 to +12.6 points. Holding cases fixed and resampling only seeds gave +2.0 to +9.6 points. The larger joint range reflects additional scenario uncertainty. By comparison, the five-seed primary clean B-A difference was -28.4 points with a joint interval of -39.4 to -17.2. Case-weighted across the three original five-step test panels at 20%, B-A averaged +6.1 points, with a joint range of +0.6 to +11.9 and the same five trained seed pairs. In the targeted seven-seed comparison, the change in D's input contrast from 0% to 20% was +5.1 [-9.1, +20.3] and +5.4 [-10.3, +22.0] points by panel, with the joint ranges in brackets. Seed values, focused follow-up comparisons, panel-pooling rules and the full set of exploratory intervals are in experiment_supplement/uncertainty_audit.

### 4.16 Clean training with matched actor-term counts

We trained three additional native-observation policies at seeds 0–2 in the clean A simulator. For each 4,096-frame rollout batch, the number of masked actor terms matched the original B fit at the same seed and batch index. A separate random stream chose the terms to mask. The stored mask was reused unchanged across all 15 PPO epochs. The intervention left executed actions and observations untouched and retained every transition for GAE and critic training. It matched the 4,096,000-frame budget and optimizer update counts.

| Panel | Test p | A success % | A-thin success % | B success % | A-thin − A (pp) | B − A-thin (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Primary | 0% | 80.0 | 82.0 | 51.3 | +2.0 | -30.7 |
| Primary | 20% | 36.0 | 30.7 | 40.7 | -5.3 | +10.0 |
| Second | 0% | 78.7 | 75.3 | 52.0 | -3.3 | -23.3 |
| Second | 20% | 24.0 | 17.3 | 31.3 | -6.7 | +14.0 |

Table 17. Three-seed clean actor-count control. Each cell uses 50 matched episodes per training seed. Differences are means of the paired training-seed differences.

Averaging the two panels at 0%, random thinning changed clean-trained success by -0.7 percentage points. B differed from this clean count-matched control by -27.0 points. At 20% the respective contrasts were -6.0 and +12.0 points. At 0%, B scored below A-thin for all three seed pairs on both panels. The clean control tests reducing the actor-term count by this amount. Physical freezes also change the states visited and which agent-steps are excluded. The B versus A-thin comparison retains those differences. Results and exact matching audits are in experiment_supplement/actor_mask_count.

### 4.17 Held-out isolated-fault timing

We fixed a ten-post-release-step confirmation endpoint and two later intervention steps before running on 36 previously unused layouts. The step-101 and step-201 onsets each use a separate 18-layout set. For each of the 20 fixed C and D policies spanning both input designs, we replayed each case with a scheduled five-step freeze and without a freeze, for 1,440 branches. Early terminal branches were retained in the raw records. Each paired branch uses the same recorded pre-fault prefix as its sham. The input contrast includes cases still active at the scheduled onset for both input policies within the same method and seed.

| Method | Onset | Shared cases | Seeds | Real fault − sham (pp) | Native fault − sham (pp) | Difference (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| C | 101 | 80 | 5 | -1.1 | -3.9 | +2.8 |
| C | 201 | 85 | 5 | -3.5 | -9.3 | +5.8 |
| D | 101 | 90 | 5 | -5.6 | -11.1 | +5.6 |
| D | 201 | 88 | 5 | -5.9 | -16.0 | +10.1 |

Table 18. Percentage-point effects on confirming three consecutive geometric support states within ten steps after scheduled release. Shared cases count layout-seed pairs. The last column subtracts the native-derived fault effect from the real-input fault effect. Each effect gives equal weight to the training seeds with shared eligible cases. Floor and goal events before confirmation remain in the denominator.

At both onsets the mean ten-step input contrast favored the real input for both C and D. Each contrast had three positive seed values, one negative value and one tie. At the secondary 25-step endpoint, the input contrasts for C were 0.0 and +1.2 points and those for D were -1.1 and +1.2 points at steps 101 and 201, respectively. Each fitted policy follows the same trajectory in its fault and sham replays until the scheduled onset. Across input designs, the learned policies can reach different pre-fault physical states even on the same layout. The two onsets also have distinct layout sets and risk sets. The results describe geometric confirmation among the scheduled cases for the fixed original fits. Per-seed results, competing terminal outcomes and the conditional summaries after observed support loss are in experiment_supplement/isolated_timing_holdout.

### 4.18 Completed factorial endpoints and a fresh layout panel

We completed the seven-seed design by fitting C and its native-derived control CN at seeds 5 and 6. These four fits used the same 4,096,000-frame CPU recipe as the archived policies. The A, B and D fits at these seeds already existed and their earlier results were known when the completion protocol was fixed. The completed factorial uses the original 100 primary cases at 0% and 20%, including D's newly evaluated primary cases 50 through 99, and the 50 second-panel cases. The matched-input design uses the 50-case primary prefix and all 50 second-panel cases. All six variants were also evaluated at 20% on a locked set of 30 layouts with case seed pairs disjoint from the archived evaluations. These comparisons use the original payload mass and five-step freeze duration. All endpoint estimates use the same seven fitted seeds.

| Panel | Trigger p | Cases per fit | A % | B % | C % | D % | B-A | D-C |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary | 0% | 100 | 72.4 | 48.9 | 64.3 | 42.1 | -23.6 | -22.1 |
| Primary | 20% | 100 | 24.3 | 31.1 | 21.4 | 25.9 | +6.9 | +4.4 |
| Second | 0% | 50 | 75.1 | 54.6 | 73.7 | 45.4 | -20.6 | -28.3 |
| Second | 20% | 50 | 21.1 | 30.0 | 18.3 | 29.1 | +8.9 | +10.9 |
| Fresh | 20% | 30 | 28.1 | 33.3 | 23.8 | 23.8 | +5.2 | 0.0 |

Table 19. Mean success across the completed seven-seed factorial. Differences are percentage points. The primary factorial uses 100 cases. The primary input comparison uses the first 50.

At 20%, the B-A contrasts on the primary, second and fresh panels were +6.9 [+0.7, +13.7], +8.9 [-0.6, +19.1], +5.2 [-3.8, +14.8] percentage points with joint exploratory 95% bootstrap ranges. D-C was +4.4 [-4.3, +12.9], +10.9 [+1.7, +20.6], 0.0 [-14.3, +13.3]. The training-by-observation-package interaction, (D-C)-(B-A), was -2.4 [-12.9, +8.1], +2.0 [-8.9, +12.6], -5.2 [-22.4, +11.0]. On the fresh panel, C and D each succeeded on 50 of 210 episodes. D had 14 fewer floor failures and 14 more timeouts.

| Panel | Trigger p | Cases per fit | C-CN | D-DN | Input interaction |
| --- | --- | --- | --- | --- | --- |
| Primary | 0% | 50 | +2.0 [-8.9, +11.7] | +1.4 [-10.3, +12.6] | -0.6 [-16.9, +16.6] |
| Primary | 20% | 50 | -7.4 [-18.3, +3.4] | +6.6 [-1.1, +14.9] | +14.0 [+0.3, +29.1] |
| Second | 0% | 50 | -0.6 [-10.6, +8.9] | +0.9 [-11.1, +13.7] | +1.4 [-14.6, +20.3] |
| Second | 20% | 50 | -6.6 [-17.4, +3.7] | +6.3 [-0.6, +15.1] | +12.9 [0.0, +27.7] |
| Fresh | 20% | 30 | -4.3 [-17.1, +8.6] | +1.0 [-7.6, +9.0] | +5.2 [-8.6, +19.5] |

Table 20. Matched-input differences in success in percentage points, with joint exploratory 95% ranges resampling matched cases and training seeds. CN and DN receive native-derived input at the same actor size as C and D, respectively. The input interaction is (D-DN)-(C-CN). The model's learned policy and its state visitation both contribute to these differences. Each range is marginal to its contrast and unadjusted for multiple comparisons. The same fits appear on all three panels, so the panels share training-level variability.

At 20%, the change in floor-failure probability for D-DN was +0.9 [-3.1, +5.1], +0.6 [-4.9, +6.3], +1.0 [-4.8, +7.6] points across the primary prefix, second and fresh panels, in that order. A positive floor difference means more floor-failure outcomes with the real teammate input. The raw assembly separately preserves success, floor failure, timeout and native return, including original and added seed estimates. Full contrasts, per-seed values and the audit of matched episode identities and freeze records are in experiment_supplement/factorial_completion.

### 4.19 Fixed-policy sensitivity to payload mass

We evaluated the seven existing D/DN fitted pairs at package mass 6.25, 25% above the training mass. We fixed the new mass and selected the first 20 indexed cases from the second panel before running the heavy arm. For each fit, these cases share the original layouts and freeze streams across masses. Both masses use the 450-step deadline and five-step freezes at a 20% trigger probability. The package inertia increases with its mass. Other bodies retain their original masses and inertias. For each layout, initial positions, velocities, orientations and angular velocities matched bit for bit across both masses, both input designs and all fitted seeds. Initial actor observations matched across masses and seeds within each input design. For each fixed policy and layout, freeze-start steps and selected agents matched between masses through the earlier stopping step of the two episodes. The first two reference episodes from each fit were replayed to check their outcomes, lengths, returns and complete event logs.

| Payload mass | Actor input | Success | Floor contact | Timeout | Mean return |
| --- | --- | --- | --- | --- | --- |
| 5 | Real teammate (D) | 41 | 0 | 99 | 133.1 |
| 5 | Native-derived (DN) | 30 | 4 | 106 | 131.3 |
| 6.25 | Real teammate (D) | 12 | 1 | 127 | 119.5 |
| 6.25 | Native-derived (DN) | 5 | 3 | 132 | 118.0 |

Table 21. Terminal outcomes for 140 episodes per input design and mass, with 20 matched cases per training seed. Mass 5 uses the archived reference records. Mass 6.25 contributes 280 new episodes.

The real-minus-native-derived difference in success was +7.9 points at mass 5 and +5.0 at mass 6.25. The floor-contact difference was -2.9 and -1.4 points, and the mean return difference was +1.8 and +1.5. The change in the success contrast between masses ranged from -15.0 to +15.0 points across the seven seeds. Of the original successes, 35 real-input episodes and 26 native-derived-input episodes ended in timeout at the heavier mass. These are descriptive paired comparisons on one indexed subset. Floor contact competes with success and timeout within the deadline. The archived paired episodes, outcome transitions and mass and event audits are in experiment_supplement/payload_stress.

## 5. Conclusion

Under the shared recipe, mixed-freeze training reduced clean success for all seven native-input seed pairs on each original panel. The mean clean B-A differences were -23.6 and -20.6 percentage points, and the corresponding D-C differences were -22.1 and -28.3 points. At a 20% trigger probability, the B-A means were +6.9, +8.9 and +5.2 points on the primary, second and fresh panels. The second and fresh ranges span zero. The corresponding D-C means were +4.4, +10.9 and 0.0 points, with exploratory joint ranges reported in Section 4.18. The crossed and longer-duration tests likewise produced different training contrasts across input designs and test conditions.

With three native-observation seed pairs, count-matched random thinning changed clean-trained success by +2.0 and -3.3 points on the two panels. B scored 30.7 and 23.3 points below the thinned clean control at 0%. The control estimates the effect of random count reduction in clean training. The comparison with B also retains differences in state visitation and in which steps are masked.

At matched actor size and a 20% trigger probability, the real-input contrasts were -7.4, -6.6 and -4.3 points for C and +6.6, +6.3 and +1.0 for D. The real-input contrast in D is small on the fresh panel (+1.0 [-7.6, +9.0] percentage points), and each panel's exploratory range includes zero. The input interaction was +14.0, +12.9 and +5.2 points. On the two added seeds, the fresh-panel interaction came from lower success with real inputs in C, with ties between the D input designs. The floor outcome varies across case collections and competes with success and timeout. In scheduled single-fault tests, the real teammate input had a smaller mean deficit in ten-step geometric support confirmation after later faults for both C and D. The input designs can visit different physical states before the fault, and 25-step differences were small.

Timeouts dominated unsuccessful outcomes. In the paired 500-step diagnostic, 143 of 690 original timeouts completed and 543 still timed out. With the heavier payload, 35 originally successful real-input episodes and 26 originally successful native-derived-input episodes instead reached the deadline. The results characterize the three-agent VMAS task, the tested payloads and the specified fault schedules.

## References

[1] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov. [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347). 2017.

[2] C. Yu, A. Velu, E. Vinitsky, J. Gao, Y. Wang, A. Bayen, and Y. Wu. [The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games](https://proceedings.neurips.cc/paper/2022/hash/9c1535a02f0ce079433344e14d910597-Abstract-Datasets_and_Benchmarks.html). NeurIPS, 2022.

[3] J. Schulman, P. Moritz, S. Levine, M. I. Jordan, and P. Abbeel. [High-Dimensional Continuous Control Using Generalized Advantage Estimation](https://arxiv.org/abs/1506.02438). ICLR, 2016.

[4] M. Bettini, A. Prorok, and V. Moens. [BenchMARL: Benchmarking Multi-Agent Reinforcement Learning](https://www.jmlr.org/papers/v25/23-1612.html). JMLR, 25(217):1-10, 2024.

[5] M. Bettini, R. Kortvelesy, J. Blumenkamp, and A. Prorok. [VMAS: A Vectorized Multi-Agent Simulator for Collective Robot Learning](https://arxiv.org/abs/2207.03530). 2022.

[6] M. Zaheer et al. [Deep Sets](https://papers.nips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html). NeurIPS, 2017.

[7] Y. Findik, H. Hasenfus, and R. Azadeh. [Collaborative Adaptation for Recovery from Unforeseen Malfunctions in Discrete and Continuous MARL Domains](https://ieeexplore.ieee.org/document/10885831/). IEEE Conference on Decision and Control, pp. 394–400, 2024. DOI: 10.1109/CDC56724.2024.10885831.

[8] S. Li et al. [Empirical Study on Robustness and Resilience in Cooperative Multi-Agent Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2025/hash/3e8d9bf1dd1eb9d3d9d500fb3543c87b-Abstract-Conference.html). NeurIPS, 2025.

## Appendix. Checkpoints used in the report

The names below match the checkpoint filenames (add the .pt extension). Native means no extra teammate observations; it still includes the common own-status flag. Team adds teammate motion and its encoder. Clean and Mixed describe training exposure. All files are at 4,096,000 frames. The model index lists relative paths and SHA-256 hashes for the weights and configuration. All trained checkpoints and their matching configurations are bundled. The ten parameter-matched controls and their own SHA-256 audit are in experiment_supplement/capacity_control.

| Experiment | Label | Seed 0 | Seed 1 | Seed 2 |
|:--|:--|:--|:--|:--|
| Unified | A | Unified-Native-Clean-s0 | Unified-Native-Clean-s1 | Unified-Native-Clean-s2 |
| Unified | B | Unified-Native-Mixed-s0 | Unified-Native-Mixed-s1 | Unified-Native-Mixed-s2 |
| Unified | C | Unified-Team-Clean-s0 | Unified-Team-Clean-s1 | Unified-Team-Clean-s2 |
| Unified | D | Unified-Team-Mixed-s0 | Unified-Team-Mixed-s1 | Unified-Team-Mixed-s2 |
| Tuned | A | Tuned-Native-Clean-s0 | Unified-Native-Clean-s1 | Unified-Native-Clean-s2 |
| Tuned | B | Tuned-Native-Mixed-s0 | Tuned-Native-Mixed-s1 | Tuned-Native-Mixed-s2 |
| Tuned | C | Tuned-Team-Clean-s0 | Tuned-Team-Clean-s1 | Tuned-Team-Clean-s2 |
| Tuned | D | Tuned-Team-Mixed-s0 | Tuned-Team-Mixed-s1 | Tuned-Team-Mixed-s2 |

The tuned and unified A1 and A2 entries reference the same two audited files, so the folder stores them once. The 500-step pilot in Section 4.3 uses Tuned-Native-Clean-s0 (also tuned A0) and Pilot-Native-Clean-WideCritic-s0. The wide-critic checkpoint is not part of either formal comparison. No other exploratory checkpoint is needed for this report.

The complete archive also includes the eight checkpoint/configuration pairs for training seeds 3 and 4.

| Method | Seed 3 | Seed 4 |
|:--|:--|:--|
| A | Unified-Native-Clean-s3 | Unified-Native-Clean-s4 |
| B | Unified-Native-Mixed-s3 | Unified-Native-Mixed-s4 |
| C | Unified-Team-Clean-s3 | Unified-Team-Clean-s4 |
| D | Unified-Team-Mixed-s3 | Unified-Team-Mixed-s4 |

For seeds 5 and 6, the A, B, D and DN checkpoints are in experiment_supplement/independent_replication/models. The C and CN checkpoints and their training logs are in experiment_supplement/factorial_completion/models. The training and evaluation provenance records there identify the exact checkpoint and configuration hashes used by the seven-seed analysis. The payload sensitivity test reuses the same seven D/DN pairs.

## Appendix. Baseline learning curves

![Training progress of the no-freeze baseline](figure_5_training.svg)

Figure 5. On-policy clean-training success for Unified A seeds 0–2, for which the archive contains training logs. Each point divides successes by the number of completed episodes in a non-overlapping 409,600-frame window, assigning episodes to windows by their terminal frame. These training curves use sampled actions.

Observed success across seeds rose from 4.1–6.4% in the first window (1,185–1,307 completions per seed) to 74.6–77.8% in the final window (1,205–1,233 completions per seed). This supports the baseline learning check using already-recorded training logs rather than selecting a different checkpoint. The window counts and original logs are in the evidence folder.
