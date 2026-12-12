# Course report review

Compared against the project materials in project_requirements/ and the updated speaker notes.

| Requirement | Covered in |
|---|---|
| Title, abstract and motivation/goal | Title, Abstract and Section 1; the paper explains the shared-load motivation without inventing a personal story. |
| Related work and choice of algorithms/baseline | Section 2; PPO/MAPPO, GAE, BenchMARL, VMAS and anonymous mean pooling. |
| Problem, environment and solution algorithm | Sections 3.1–3.3; termination precedence, fault process, centralized critic, actor inputs, shared parameters, masking and reward. |
| Performance graphs, comparative experiments and baseline | Figures 1-4 and Section 4. Figures 3-4 use all five training seeds. Section 4.3 contains the 20-scene trained-versus-untrained sanity check. |
| Difficulties, how they were handled and takeaways | Sections 4.3, 4.5, 4.6 and Conclusion cover actor-loss masking, timeouts, differing tuned recipes and the limits of each comparison. |
| Reproducible code and matching weights | Appendix, model_index.csv, portable check/evaluation/replay commands and evidence. |

The report documents the 450-step main deadline, the joint native-observation critic and the actor's own freeze flag. The primary unified comparison now covers all five proposed trigger rates, with the later 1% run reported in Section 4.14. Figure 5 includes the three clean baseline learning curves from the original training rollouts. Sections 4.9-4.14 document the crossed-panel, matched-input, extended-deadline, isolated-fault, longer-fault and 1% evaluations.

## Rigor review

The updated audit reconstructs outcomes, returns and paired seed contrasts from the 8,000 primary-panel records, and reconstructs support confirmation from 180,403 freeze events. The primary charts and tables use seeds 0–4. The training-seed follow-up retains its original and new fit results at 20%. The scene-panel follow-up separately evaluates the same 20 checkpoints on 50 new paired draws so the conclusions can distinguish training variation from scene-sample variation. The 200-step diagnostic uses cumulative completion on the 450-step trajectories.

The archived implementation suite yielded 52 passes and one CUDA-only skip on each of the unified and tuned evaluation snapshots. The latest unified rerun with the matched-input test yielded 53 passes and one CUDA-only skip. The source and logs are under verification/implementation_tests and experiment_supplement/capacity_control. The main A/B versus C/D comparison changes both input and architecture. The ten parameter-matched controls compare two input constructions using the same actor architecture.

## Before submission

The [COMP4900I course outline](https://outline.scs.carleton.ca/media/2026/F/COMP4900IF2026/COMP-4900-I-F-2026.pdf#page=3) asks groups to submit a credit statement that identifies each member's responsibilities. It also asks students to cite AI tools where used. The revised disclosure covers code implementation and debugging as well as the experiments and report. Review it for any additional tools or work not covered.

For the individual contribution statement, Jia Ling Lin can verify this starting point: "I proposed the common-recipe comparison to control for differences in PPO settings and reward, and set the evaluation budget at 100 matched scenarios per model and condition." Each author should then add the work they actually performed. Allan Jialin Cao's responsibilities have not been recorded in this package; do not infer them from the byline.

Use the course submission instructions to determine where the report, properly packaged code and contribution statement go. Nothing has been submitted.
