# Reproduce the COMP4900I experiments

<a name="reproduce-the-report-and-run-the-archived-tests"></a>

## Setup

Open **Windows Command Prompt** in the repository root. Install the CPU environment once, or set `PY` to the absolute path of an existing Python 3.11 environment with these packages.

```cmd
py -3.11 -m venv .venv
set "PY=%CD%\.venv\Scripts\python.exe"
"%PY%" -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.9.1+cpu torchvision==0.24.1+cpu
"%PY%" -m pip install -r code\requirements.txt pytest==9.2.0
```

Run this block once per session. It verifies the 2,293 code and data files needed by the experiments and restores their original paths in a temporary workspace. Use the same CMD window below. In a batch file, double the percent signs on loop variables (`%D`, `%M`, `%S`).

```cmd
set "ROOT=%CD%"
set "RUN=%TEMP%\COMP4900_%RANDOM%_%RANDOM%"
set "PYTHONDONTWRITEBYTECODE=1"
mkdir "%RUN%\inputs" "%RUN%\figures"
for %D in (code agents experiments analysis) do @xcopy "%D" "%RUN%\inputs\%D" /E /I /Q
findstr /L /C:"original_path,organized_path,sha256" /C:",code/" /C:",agents/" /C:",experiments/" /C:",analysis/" code\reproduction\layout.csv > "%RUN%\inputs\code\reproduction\layout.csv"
"%PY%" -B "%RUN%\inputs\code\prepare_archive.py" "%RUN%\workspace"
cd /d "%RUN%\workspace"
set "SUP=experiment_supplement"
```

## Reproduce by paper section


### §3 Model

- §3.1 Environment, intervention and objective — [environment](code/unified/source/robust_balance/environment.py) and [freeze scheduler](code/unified/source/robust_balance/freeze.py).
- §3.2 Local actors and a training-only critic — [policy networks](code/unified/source/robust_balance/models.py) and [training adapter](code/unified/source/robust_balance/benchmarl_adapter.py).
- §3.3 Learning from an overridden action — [action masking](code/unified/source/robust_balance/masking.py).

Run the CPU implementation tests:

```cmd
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "PYTHONPATH=%CD%\code\unified\source"
"%PY%" -B -m pytest -q -p no:cacheprovider verification\implementation_tests %SUP%\capacity_control\test_control.py
set "PYTHONPATH="
```

### §4 Experiments

#### §4.1 From tuned baselines to a controlled comparison

**Table 1.** The [protocol](experiments/evidence/seed_extension/protocol.json) defines A–D. For the earlier baselines, see the [tuned results](analysis/evidence/tuned/verified_summary.csv). The [model index](agents/model_index.csv) pairs saved weights with run configs. Check the saved fits with `"%PY%" -B "%ROOT%\code\run_model.py" verify`.

**Optional full training.** This fits one A policy at seed 0 for 4,096,000 frames using the [common settings](code/unified/selected_settings.json). The run folder under `train_A0` contains the checkpoint and its matching `config.pkl`.

```cmd
set "OMP_NUM_THREADS=4"
set "MKL_NUM_THREADS=4"
"%PY%" -B code\unified\reproduce_training.py --method A --seed 0 --device cpu --save-folder "%RUN%\train_A0"
```

#### §4.2 Did the clean baseline learn the task?

**Figure 1.** Plot the [archived training windows](analysis/evidence/historical_analysis/baseline_a_training_windows.csv) for A, seeds 0–2. The second command evaluates trained A0 and an untrained actor on the same 20 clean cases. Compare `sanity\test\episodes.csv` under `%RUN%` with the [archived cases](experiments/evidence/untrained_sanity/test/episodes.csv). For a quick smoke test, use `--episodes 1` and a fresh output folder.

```cmd
"%PY%" -B code\analysis\make_baseline_curve.py evidence\historical_analysis\baseline_a_training_windows.csv "%RUN%\figures\figure_5_training.svg"
"%PY%" -B "%ROOT%\code\run_model.py" evaluate unified A0 --episodes 20 --probabilities 0 --include-untrained --output "%RUN%\sanity"
```

#### §4.3 A five-seed sweep across freeze rates

**Figures 2–3.** Recompute success and return from [8,000 archived episodes](experiments/evidence/seed_extension/controlled_episodes_8000.csv). The two plots are `figure_3_success.svg` and `figure_4_return.svg` under `%RUN%\figures`.

```cmd
"%PY%" -B code\analysis\analyze_unified_five_seed.py --archive .
"%PY%" -B code\analysis\make_unified_figures.py --archive . --output "%RUN%\figures"
```

**Optional full primary evaluation.** This reruns the simulator with 20 saved policies, four rates and 100 cases per condition. Each fit writes its own `primary_…\test\episodes.csv`.

```cmd
for %M in (A B C D) do @for %S in (0 1 2 3 4) do @"%PY%" -B "%ROOT%\code\run_model.py" evaluate unified %M%S --episodes 100 --probabilities 0 .05 .10 .20 --output "%RUN%\primary_%M%S"
```

#### §4.4 Seven-seed endpoints and uncertainty

**Tables 2, 3 and A4.** Audit and assemble the [paired evaluations](analysis/supplements/factorial_completion/tables/assembled_episodes.csv). Under `%RUN%\factorial`, `absolute_summary.csv` gives success rates and `headline.csv` gives paired gaps and bootstrap intervals.

```cmd
"%PY%" -B %SUP%\factorial_completion\audit_completion.py --archive . --summary "%RUN%\factorial_audit.json"
"%PY%" -B %SUP%\factorial_completion\assemble_factorial.py --archive . --output "%RUN%\factorial"
```

#### §4.5 What changed with the input and the mask?

Use §4.4 for C−CN and D−DN. The commands below recompute [support opportunities](analysis/evidence/primary/five_seed_support_opportunity.csv), [isolated-freeze outcomes](analysis/supplements/isolated_freeze/tables/) and [count-matched mask contrasts](analysis/supplements/actor_mask_count/tables/paired_contrasts.csv) from archived records.

```cmd
"%PY%" -B code\analysis\five_seed_support_opportunity.py --output "%RUN%\support.csv"
"%PY%" -B %SUP%\isolated_freeze\audit_isolated_results.py --archive . --output %SUP%\isolated_freeze\results
"%PY%" -B %SUP%\actor_mask_count\evaluate_actor_thinning.py --archive . --training %SUP%\actor_mask_count\models --evaluation %SUP%\actor_mask_count\evaluations --summary "%RUN%\mask"
```

#### §4.6 Separating starting layouts from freeze schedules

Rebuild the four layout/stream contrasts ([Table A1](analysis/supplements/crossed_scene_freeze/tables/paired_contrasts.csv)) and the five- vs ten-step freeze comparison ([Table A3](analysis/supplements/duration_stress/tables/summary.csv)) from the archived episodes in the temporary workspace.

```cmd
"%PY%" -B %SUP%\code\analysis\evaluate_crossed_scene_freeze.py --archive . --summarize-only
"%PY%" -B %SUP%\duration_stress\run_duration_stress_portable.py --archive . --summarize-only
```

#### §4.7 What did a timeout mean?

Recompute the 450- and 500-step outcomes on [1,000 matched episodes](experiments/supplements/horizon_diagnostic/results/matched_episodes.csv). Pool the [counts by panel and method](analysis/supplements/horizon_diagnostic/tables/per_panel_method.csv) across panels for **Table A2**.

```cmd
"%PY%" -B %SUP%\horizon_diagnostic\run_horizon_diagnostic.py --archive . summarize %SUP%\horizon_diagnostic\results
```

Note: The requested implementation details are in IMPLEMENTATION_DETAILS.md

#### §4.8 Changing the payload and checking the evidence

Recompute [Table A5 by mass and input design](analysis/supplements/payload_stress/tables/by_mass.csv) from the [paired payload episodes](experiments/supplements/payload_stress/results/paired_episodes.csv). For the implementation tests and evidence audit, use §§3 and 4.4.

```cmd
"%PY%" -B %SUP%\payload_stress\run_payload.py --archive . --output %SUP%\payload_stress\results --analyze-only
```
