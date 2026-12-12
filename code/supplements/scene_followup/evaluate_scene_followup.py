"""Run the prospectively specified scene-panel follow-up and validate its results."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path, PureWindowsPath
from statistics import mean, stdev
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
PANEL = ROOT / 'evidence' / 'scene_followup'
PROTOCOL = json.loads((PANEL / 'protocol.json').read_text(encoding='utf-8'))
sys.path.insert(0, str(ROOT))
from run_model import files, index, reset_env


def read_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def write_rows(path, rows):
    with path.open('w', encoding='utf-8', newline='') as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run_seed(seed, output):
    checkpoints = [str(files(index['unified', f'{method}{seed}']))
                   for method in PROTOCOL['methods']]
    command = [sys.executable, '-B', '-m', 'robust_balance.evaluate',
               '--checkpoints', *checkpoints, '--output-dir', str(output / f'seed_{seed}'),
               '--split', PROTOCOL['split'], '--device', 'cpu',
               '--episode-seed', str(PROTOCOL['episode_seed_offset']),
               '--freeze-seed', str(PROTOCOL['freeze_seed_offset']),
               '--episodes', str(PROTOCOL['episodes_per_checkpoint_and_rate']),
               '--probabilities', *map(str, PROTOCOL['probabilities'])]
    subprocess.run(command, cwd=ROOT / 'code' / 'unified' / 'source',
                   env=reset_env(), check=True)


def expected_pairs():
    scene = 3000000 + PROTOCOL['episode_seed_offset']
    freeze = 3500000 + PROTOCOL['freeze_seed_offset']
    return {(scene + i, freeze + i) for i in range(PROTOCOL['episodes_per_checkpoint_and_rate'])}


def validate_distinct_panel(pairs):
    prior_paths = [ROOT / 'evidence' / 'all_episodes.csv',
                   ROOT / 'evidence' / 'seed_extension' / 'controlled_episodes_8000.csv']
    fresh_scene, fresh_freeze = map(set, zip(*pairs))
    for path in prior_paths:
        rows = read_rows(path)
        assert not fresh_scene.intersection(int(row['episode_seed']) for row in rows), path
        assert not fresh_freeze.intersection(int(row['freeze_seed']) for row in rows), path


def summarize(output, pairs):
    groups = defaultdict(list)
    for seed in PROTOCOL['training_seeds']:
        result = output / f'seed_{seed}' / 'test'
        manifest = json.loads((result / 'manifest.json').read_text(encoding='utf-8'))
        assert manifest['status'] == 'complete' and not manifest['learning'], result
        assert manifest['split'] == PROTOCOL['split'], result
        assert manifest['episodes_per_condition'] == len(pairs), result
        assert manifest['completed_episodes'] == (
            len(PROTOCOL['methods']) * len(PROTOCOL['probabilities']) * len(pairs)
        ), result
        assert manifest['deterministic_action'] == 'TanhNormal.deterministic_sample', result
        assert manifest['probabilities'] == PROTOCOL['probabilities'], result
        assert manifest['freeze_duration_override'] is None, result
        assert Counter((row['episode_seed'], row['freeze_seed']) for row in manifest['seeds']) == Counter(pairs)
        assert Counter(policy['method'] for policy in manifest['policies']) == Counter(PROTOCOL['methods'])
        for policy in manifest['policies']:
            entry = index['unified', f'{policy["method"]}{seed}']
            signature = policy['training_signature']
            assert policy['policy_type'] == 'trained' and policy['training_seed'] == seed, policy
            assert signature['frames'] == int(entry['frames']), policy
            assert signature['freeze_duration'] == PROTOCOL['freeze_duration'], policy
            assert signature['max_steps'] == PROTOCOL['horizon'], policy
            assert PureWindowsPath(policy['checkpoint']).name == Path(entry['checkpoint']).name, policy
        for row in read_rows(result / 'episodes.csv'):
            assert int(row['training_seed']) == seed, row
            assert row['outcome'] in ('success', 'failure', 'timeout'), row
            steps = int(row['steps'])
            assert 1 <= steps <= PROTOCOL['horizon'], row
            assert row['outcome'] != 'timeout' or steps == PROTOCOL['horizon'], row
            groups[row['method'], seed, float(row['probability'])].append(row)
    expected_cells = {(method, seed, p) for method in PROTOCOL['methods']
                      for seed in PROTOCOL['training_seeds'] for p in PROTOCOL['probabilities']}
    assert set(groups) == expected_cells, groups.keys()
    per_seed = []
    for (method, seed, p), rows in sorted(groups.items()):
        assert Counter((int(row['episode_seed']), int(row['freeze_seed'])) for row in rows) == Counter(pairs)
        counts = Counter(row['outcome'] for row in rows)
        per_seed.append(dict(method=method, training_seed=seed, probability=p, episodes=len(rows),
                             success=counts['success'], floor_failure=counts['failure'],
                             timeout=counts['timeout'], success_pct=100 * counts['success'] / len(rows),
                             mean_return=mean(float(row['team_return']) for row in rows)))
    observations = {(row['method'], row['training_seed'], row['probability']): row for row in per_seed}
    summary, contrasts = [], []
    for p in PROTOCOL['probabilities']:
        for method in PROTOCOL['methods']:
            results = [observations[method, seed, p] for seed in PROTOCOL['training_seeds']]
            success = [row['success_pct'] for row in results]
            returns = [row['mean_return'] for row in results]
            summary.append(dict(method=method, probability=p, success_mean=mean(success),
                                success_sd=stdev(success), return_mean=mean(returns), return_sd=stdev(returns),
                                **{key: sum(row[key] for row in results)
                                   for key in ('episodes', 'success', 'floor_failure', 'timeout')}))
        for contrast in PROTOCOL['primary_contrasts'] + ['C-A', 'D-B']:
            first, second = contrast.split('-')
            diffs = {f'seed_{seed}_pp': observations[first, seed, p]['success_pct']
                     - observations[second, seed, p]['success_pct'] for seed in PROTOCOL['training_seeds']}
            contrasts.append(dict(probability=p, contrast=contrast, mean_pp=mean(diffs.values()), **diffs))
    write_rows(output / 'per_seed.csv', per_seed)
    write_rows(output / 'summary.csv', summary)
    write_rows(output / 'paired_contrasts.csv', contrasts)
    print(f'Validated {sum(len(rows) for rows in groups.values())} episode rows.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New run folder, or an existing run to summarize')
    parser.add_argument('--workers', type=int, default=5)
    parser.add_argument('--summarize-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    pairs = expected_pairs()
    validate_distinct_panel(pairs)
    if not args.summarize_only:
        output.mkdir(parents=True, exist_ok=False)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run_seed, seed, output) for seed in PROTOCOL['training_seeds']]
            for future in futures:
                future.result()
    summarize(output, pairs)


if __name__ == '__main__':
    main()
