# Targeted implementation tests

The four test modules reproduce the CPU suite described in Section 4.3. The archived [original test log](historical_tuned_test_log.txt) records 52 passed and one CUDA-only test skipped against the tuned C evaluator snapshot. The same suite was rerun against the packaged [unified source](unified_test_log.txt) and [tuned C evaluator source](tuned_test_log.txt), with the same results for both.

`test_components_actual.py` and `test_environment_actual.py` are the original report-specific copies. They test nonpositive horizon rejection and outcome precedence at the explicit 450-step boundary. `test_random_streams.py` and `test_physics_rng.py` are unchanged project tests. Together the four modules cover native no-freeze behavior, the scheduler, reset and RNG isolation, teammate-order invariance, and the terminal boundary.

From the archive root, use the Python 3.11 CPU environment described in the top-level README, with `pytest==9.2.0` installed. In Windows CMD, run:

```cmd
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "PYTHONPATH=%CD%\code\unified\source"
"%BALANCE_PYTHON%" -B -m pytest -q -p no:cacheprovider verification\implementation_tests
set "PYTHONPATH=%CD%\code\tuned\C\source"
"%BALANCE_PYTHON%" -B -m pytest -q -p no:cacheprovider verification\implementation_tests
```

The suite checks implementation behavior without loading report checkpoints or repeating training. It does not cover all historical tests or CUDA execution.

The [latest host run](host_followup_test_log.txt) included the unified suite and the native-derived observation check.

```cmd
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "PYTHONPATH=%CD%\code\unified\source"
"%BALANCE_PYTHON%" -B -m pytest -q -p no:cacheprovider verification\implementation_tests experiment_supplement\capacity_control\test_control.py
```
