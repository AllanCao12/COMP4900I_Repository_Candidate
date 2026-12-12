# Earlier archive checks

The earlier archive verified 23 checkpoint and configuration pairs on the CPU. The two saved evaluations reproduced their original outcomes.

| Saved evaluation | Outcome |
| --- | --- |
| [Unified A0](unified_eval/test/), scene seed 3081743 | Success at step 259 |
| [Tuned B0](tuned_eval/test/), scene seed 3041357 | Timeout at step 450 |

These folders contain episode records, evaluation settings, and plots. See the [current model index](../../../agents/model_index.csv) and [implementation tests](../../../code/tests/implementation_tests/).
