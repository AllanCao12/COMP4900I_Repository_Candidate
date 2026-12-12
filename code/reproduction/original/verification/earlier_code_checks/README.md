# Verification

23 distinct checkpoint/config pairs loaded on CPU through 26 rows in the model index. Each passed file hash, method, training seed, trained frame count, horizon, freeze duration, input architecture and finite policy parameters checks.

- unified A0, scenario seed 3081743: success at 259 steps; outcome, step count and return match archive.
- tuned B0, scenario seed 3041357: timeout at 450 steps; outcome, step count and return match archive.
- Tuned-Native-Clean-s0 pilot, episode 2020058 / freeze 2520058: 500-step timeout; distances 1.699526310 at step 450 and 1.739225507 at 500.
- Pilot-Native-Clean-WideCritic-s0, episode 2020084 / freeze 2520084: 500-step timeout; distances 0.107065596 at step 450 and 0.109933153 at 500.

The earlier `audit_package.py` recalculated the two main summary tables and controlled contrasts from 9,600 recorded episodes. That script expects the earlier 26-row model index and 23 checkpoint/config pairs, so it applies to the earlier package. These smoke cases check the copied evaluation paths. The current archive also contains the [targeted implementation tests and their rerun logs](../implementation_tests/README.md).
