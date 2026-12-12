# COMP4900I VMAS Balance project archive

This archive contains the report, trained models, and evaluation records for the study of cooperative ball transport under temporary action freezes.

## Start here

| What you want to do | Where to start |
| --- | --- |
| Read the final report | [COMP4900I project report](report/COMP4900_Project_Report.html) |
| Run a saved model or watch an episode | [Windows quick start](#windows-quick-start) |
| Check the final comparison tables | [Reproduce Tables 19–21](#reproduce-the-final-tables) |
| Find the files for a reported model | [Model index](model_index.csv) |
| Look up what a file contains | [Key files](#key-files) and [largest data files](#largest-data-files) |

## Windows quick start

Open Command Prompt in the archive root. Use Python 3.11 and install PyTorch 2.9.1 from the CPU wheel index before installing [requirements.txt](requirements.txt). Set `BALANCE_PYTHON` to the full path of your Python executable. The example uses `.venv` under the archive root. On the original workstation, the existing environment is in `tmp/code-venv/` under the project root.

```cmd
set "BALANCE_PYTHON=%CD%\.venv\Scripts\python.exe"
"%BALANCE_PYTHON%" -B run_model.py verify
```

Evaluate the saved A3 checkpoint on five test episodes without freezes. Use a fresh output directory. The summary will be in `test_A3_0pct/test/per_run_summary.csv`.

```cmd
"%BALANCE_PYTHON%" -B run_model.py evaluate unified A3 --episodes 5 --probabilities 0 --output .\test_A3_0pct
```

To watch the first episode, add `--render-first` to the evaluation command. To replay a particular episode, pass the model name, layout seed, and freeze seed to `replay`. This example uses the wide-critic pilot checkpoint.

```cmd
"%BALANCE_PYTHON%" -B run_model.py replay Pilot-Native-Clean-WideCritic-s0 2020084 2520084 --render
```

Use `unified` for the original common-training-recipe checkpoints A0–D4 and `tuned` for the separately tuned checkpoints A0–D2. See the [model index](model_index.csv) for individual checkpoint names.

## Reproduce the final tables

**Tables 19 and 20** use the completed seven-seed comparison. The archived [analysis CSVs](experiment_supplement/factorial_completion/analysis/) contain results for the primary, second, and fresh test sets. The following commands audit the saved evaluations and regenerate the source CSVs in a separate output directory.

```cmd
"%BALANCE_PYTHON%" -B experiment_supplement\factorial_completion\audit_completion.py --archive . --summary .\factorial_audit.json
"%BALANCE_PYTHON%" -B experiment_supplement\factorial_completion\assemble_factorial.py --archive . --output .\factorial_analysis
```

The protocol, checkpoint selection, and commands for repeating the evaluations or refitting the added checkpoints are in the [seven-seed supplement](experiment_supplement/factorial_completion/README.md).

**Table 21** compares the same fitted D and matched-input policies at two payload masses. The [payload supplement](experiment_supplement/payload_stress/README.md) explains how to rerun or audit this experiment. Its [result files](experiment_supplement/payload_stress/results/) include paired episode records and model-level summaries.

## Where the files are

| Folder or file | Contents |
| --- | --- |
| [`report/`](report/) | Final report and its [Markdown source](report/COMP4900_Project_Report.md). The report covers the original five-seed study, the completed seven-seed analysis, and the follow-ups. |
| [`code/`](code/) | Source used for the report, training and evaluation entry points, and analysis scripts. The [archived tuned workflow](code/archived_workflows/tuned/README.md) documents the original machine-specific launchers. |
| [`models/`](models/) and [`model_index.csv`](model_index.csv) | 31 unique checkpoint/configuration pairs, including 20 unified models across seeds 0–4, earlier tuned models, and the 500-step wide-critic pilot. The index gives 34 report entries with paths and SHA-256 hashes. Some entries reuse files, and the untrained baseline is created at runtime. |
| [`evidence/`](evidence/) | [Primary-panel evidence](evidence/seed_extension/) for 8,000 evaluations across five seeds, [second-panel records](evidence/scene_followup/) for the same 20 fitted policies, and earlier tuned results covering 4,800 evaluations. Also includes checkpoint audits, baseline and pilot diagnostics, and [B/D rollout logs](evidence/mixed_training_counts/) with counts of samples eligible for actor updates. |
| [`experiment_supplement/`](experiment_supplement/) | Additional comparisons, evaluations, and diagnostic experiments listed below. Supplement scripts locate their checkpoints using their own records. |
| [Implementation tests](verification/implementation_tests/README.md) | Test suite, commands, and recorded CPU test results. |

### Key files

| File | What it is for |
| --- | --- |
| [Report HTML](report/COMP4900_Project_Report.html) and [report Markdown](report/COMP4900_Project_Report.md) | Open the HTML to read the report. The Markdown is its editable source. |
| [`requirements.txt`](requirements.txt) | Packages to install after setting up CPU PyTorch. |
| [`dependency_inventory.txt`](dependency_inventory.txt) | Record of the packages visible in the original Python environment, including inherited packages and duplicate versions. The quick start gives the installation requirements. |
| [`run_model.py`](run_model.py) | Entry point to verify model files, evaluate saved policies, or replay an episode. |
| [`model_index.csv`](model_index.csv) | Maps the model labels in the report to checkpoint and configuration paths and their SHA-256 hashes. |
| `checkpoint_*.pt` and `config.pkl` | The checkpoint stores the trained weights. The matching configuration records the settings needed to load that model. Keep the pair together. |
| [`absolute_summary.csv`](experiment_supplement/factorial_completion/analysis/absolute_summary.csv) | Episode counts, outcome rates, mean return, and mean freeze exposure by method and test set. |
| [`headline.csv`](experiment_supplement/factorial_completion/analysis/headline.csv) and [`paired_contrasts.csv`](experiment_supplement/factorial_completion/analysis/paired_contrasts.csv) | The headline comparison estimates and the full set of paired contrasts behind Tables 19 and 20. |

### Largest data files

| File | What it records |
| --- | --- |
| [`tuned_recovery_events.csv`](evidence/tuned_recovery_events.csv) and [`unified_original_recovery_events.csv`](evidence/unified_original_recovery_events.csv) | Freeze-by-freeze records for the tuned and original unified runs, respectively. They record which robot froze, when it resumed, and what happened to support afterward. |
| [`assembled_episodes.csv`](experiment_supplement/factorial_completion/analysis/assembled_episodes.csv) | The 12,460 episode rows used for the final seven-seed analysis, with test sets, model variants, outcomes, and paths to the underlying records. |
| [`controlled_episodes_8000.csv`](evidence/seed_extension/controlled_episodes_8000.csv) | The 8,000 primary-panel episode outcomes from the five-seed controlled comparison. |
| [`all_episodes.csv`](evidence/all_episodes.csv) and [`unified_episodes.csv`](evidence/unified_episodes.csv) | Two earlier episode-level result sets, each with 4,800 rows. `all_episodes.csv` covers the separately tuned models. `unified_episodes.csv` covers the original three-seed unified models. |
| [`crossed_episodes_4000.csv`](experiment_supplement/evidence/crossed_scene_freeze/results/crossed_episodes_4000.csv) | The 4,000 episode outcomes from the four combinations of starting-layout and freeze-stream panels at the 20% trigger rate. |
| `recoveries.csv` inside [raw evaluations](evidence/raw_evaluations/) | The event-level freeze and support records for an individual evaluation run. |

### Supplementary experiments

| Question | Where to look |
| --- | --- |
| How sensitive are results to the selected layouts and freeze streams? | [Crossed layouts and freeze streams](experiment_supplement/evidence/crossed_scene_freeze/README.md) combines two existing and two new pairings under 20% freeze starts. [Uncertainty audit](experiment_supplement/uncertainty_audit/README.md) resamples training seeds and test cases. |
| Does teammate motion help at the same network size? | [Matched-capacity controls](experiment_supplement/capacity_control/README.md) provides ten control checkpoints, training records, and paired evaluations. [Independent replication](experiment_supplement/independent_replication/README.md) adds two training seeds for A/B and the D input comparison. |
| Could using fewer samples in the actor loss explain the training results? | [Count-matched clean control](experiment_supplement/actor_mask_count/README.md) matches the number of samples used in the actor loss during clean and mixed training. |
| What changes when freezes are rarer, longer, or scheduled at a different step? | [1% freeze-start evaluation](experiment_supplement/unified_primary_p001/README.md) and [five- versus ten-step freezes](experiment_supplement/duration_stress/README.md) each contain 2,000 evaluations. [Isolated freezes](experiment_supplement/isolated_freeze/README.md) compares 2,040 fault and no-fault replay branches. [Held-out timing test](experiment_supplement/isolated_timing_holdout/README.md) repeats the paired comparison at other fault timings. |
| What changes when the team gets more time or a heavier load? | [Time-limit diagnostic](experiment_supplement/horizon_diagnostic/README.md) compares matched 450- and 500-step outcomes. [Payload stress test](experiment_supplement/payload_stress/README.md) compares two loads with fixed policies. |

## Reproduce earlier results and diagnostics

Run these commands from the archive root with `BALANCE_PYTHON` set as above.

### Original five-seed report

Refresh the five-seed summary tables and figures, print the support-confirmation CSV, and build a separate copy of the report HTML.

```cmd
"%BALANCE_PYTHON%" -B code\analysis\analyze_unified_five_seed.py
"%BALANCE_PYTHON%" -B code\analysis\make_unified_figures.py
"%BALANCE_PYTHON%" -B code\analysis\five_seed_support_opportunity.py
"%BALANCE_PYTHON%" -B code\analysis\render_unified_report.py report\COMP4900_Project_Report.md .\COMP4900_Project_Report_Rebuilt.html
```

### Second test set and crossed evaluation

The first command refreshes the archived second-panel summary CSVs in place. The second reruns the simulations into a new directory. The [second-panel protocol](evidence/scene_followup/protocol.json) records the test conditions and seed offsets. Each worker uses one CPU thread.

```cmd
"%BALANCE_PYTHON%" -B code\analysis\evaluate_scene_followup.py evidence\scene_followup\results --summarize-only
"%BALANCE_PYTHON%" -B code\analysis\evaluate_scene_followup.py .\scene_followup_rerun --workers 5
```

Regenerate the crossed-evaluation summaries from the archived records. See the [crossed-evaluation instructions](experiment_supplement/evidence/crossed_scene_freeze/README.md) to rerun the layout and freeze-stream pairings.

```cmd
"%BALANCE_PYTHON%" -B experiment_supplement\code\analysis\evaluate_crossed_scene_freeze.py --archive . --summarize-only
```

### Control and diagnostic checks

Check the matched-capacity models, their evaluation results, and their freeze schedules.

```cmd
"%BALANCE_PYTHON%" -B experiment_supplement\capacity_control\audit_checkpoints.py --archive .
"%BALANCE_PYTHON%" -B experiment_supplement\capacity_control\analyze.py --archive .
"%BALANCE_PYTHON%" -B experiment_supplement\capacity_control\audit_freeze_prefix.py --archive .
```

Regenerate summaries or check the archived records for the time limit, freeze duration, and isolated freezes. The duration check tests seed overlap against the prior panels bundled here. The isolated-freeze checks verify the archived input hashes and preserve the provenance manifests.

```cmd
"%BALANCE_PYTHON%" -B experiment_supplement\horizon_diagnostic\run_horizon_diagnostic.py --archive . summarize experiment_supplement\horizon_diagnostic\results
"%BALANCE_PYTHON%" -B experiment_supplement\duration_stress\run_duration_stress_portable.py --archive . --summarize-only
"%BALANCE_PYTHON%" -B experiment_supplement\isolated_freeze\audit_isolated_results.py --archive . --output experiment_supplement\isolated_freeze\results
"%BALANCE_PYTHON%" -B experiment_supplement\isolated_freeze\audit_confirmation_latency.py
"%BALANCE_PYTHON%" -B experiment_supplement\isolated_timing_holdout\audit_timing_holdout.py
```

Audit the independent replication and the counts of samples used in the actor loss. The replication command includes the earlier targeted seven-seed rows and writes to a separate directory.

```cmd
"%BALANCE_PYTHON%" -B experiment_supplement\independent_replication\audit_targeted_uncertainty.py --archive . --output .\uncertainty_full_rerun
"%BALANCE_PYTHON%" -B evidence\mixed_training_counts\audit_counts.py
```

## Train from scratch

This example fits method A with training seed 0 on the CPU.

```cmd
"%BALANCE_PYTHON%" -B code\unified\reproduce_training.py --method A --seed 0 --device cpu --save-folder .\runs\A0
```

At the full training budget, find `checkpoint_4096000.pt` in `runs/A0/<generated-run-folder>/checkpoints/`. Keep the matching `config.pkl` in the run folder, one level above `checkpoints/`. To test that checkpoint, set `MODEL` to its full path and run the evaluator.

```cmd
set "MODEL=C:\path\to\run\checkpoints\checkpoint_4096000.pt"
set "OUT=%CD%\test_new_A0_0pct"
pushd "code\unified\source"
"%BALANCE_PYTHON%" -B -m robust_balance.evaluate --checkpoints "%MODEL%" --output-dir "%OUT%" --episodes 5 --probabilities 0 --split test --episode-seed 81743 --freeze-seed 81743 --device cpu
popd
```

The Python environment and unrelated tuning checkpoints are kept outside the archive.
