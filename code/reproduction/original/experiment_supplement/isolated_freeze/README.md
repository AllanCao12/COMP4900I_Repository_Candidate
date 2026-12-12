# Paired isolated-freeze diagnostic

Each archived C or D checkpoint is tested on 51 fresh VMAS layouts. Each layout is replayed under one assigned five-step freeze and a sham, using the same fixed deterministic policy for both branches. The assigned agent is selected by the layout index modulo three. The freeze starts on step 41 and actuation resumes on step 46. The last observed step is 70. Training, policy choice and the native physics are held fixed within each pair. [The protocol](protocol.json) fixes the design and outcome definitions.

The primary endpoint is the first instance of three consecutive supporting geometric states of the assigned agent during steps 46–70. Floor contact and terminal goal attainment before confirmation are separate endpoints. This endpoint measures time-limited geometric support, and an already supportive sham agent can satisfy it. It is distinct from regaining support after a verified loss. The secondary loss-subset counts describe the trajectories in that subset, whose membership can differ across policies and branches.

Each fixed-policy contrast uses layouts still active before the assigned freeze. The between-input contrast uses layouts active beforehand for both input policies within each method and training seed. The corresponding seed means give equal weight to each independently fitted seed. All assigned layouts, including early terminal cases, are retained in the raw records.

## Reproduction

From the archive root, activate the project environment from `requirements.txt` and run the following command. Choose an output directory outside the submitted archive when rerunning the experiment.

```powershell
python experiment_supplement/isolated_freeze/run_isolated_freeze.py --archive . --output isolated-rerun --workers 4
```

`--smoke` runs a separate three-layout seed-0 check on different layout seeds. `--seeds` selects a subset of training seeds. Use the same complete set of five seed IDs for the reported diagnostics. Use the verified analysis entry point below for the packaged records or any completed run. It compares the recorded dependency hashes with the current source before regenerating summaries, and uses the recorded seed set and case count. The original runner is retained byte-for-byte because each raw run records its hash.

```powershell
python -B experiment_supplement/isolated_freeze/audit_isolated_results.py --archive . --output experiment_supplement/isolated_freeze/results
```

The audit checks paired prefix digests, enacted freeze timing and actions, checkpoint and configuration provenance, matched training signatures, and row identities. The results folder holds paired branch records and a manifest. `per_policy.csv` gives absolute counts and within-policy contrasts, `paired_input_effects.csv` gives per-seed contrasts on shared eligible layouts, and `across_seed_effects.csv` averages those contrasts across training seeds. Each raw file has a checkpoint and software provenance record.

After the provenance audit, the timing analysis checks the endpoint and latency fields and makes an exploratory tabulation at 5, 10 and 15 post-release steps, alongside the protocol's 25-step endpoint. This tabulation helps interpret results at a 25-step ceiling without treating it as another prespecified endpoint. Floor and goal before confirmation remain in the denominator at every time point.

```powershell
python experiment_supplement/isolated_freeze/analyze_timing.py experiment_supplement/isolated_freeze/results
```
