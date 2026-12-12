"""Threshold completion, outcome composition, and speed: no new simulations.

Run on the independently audited episode CSV. The partial local CSVs are useful
for a smoke test only. Each curve uses ALL episodes as its denominator.
"""
import csv
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

groups = defaultdict(list)
for f in sys.argv[2:]:
    with Path(f).open(newline='', encoding='utf-8-sig') as src:
        for r in csv.DictReader(src):
            r['outcome'] = {'failure': 'floor_failure'}.get(r['outcome'], r['outcome'])
            groups[r['method'], int(r['training_seed']), float(r['probability'])].append(r)

seed_rows = []
for (method, seed, p), rows in sorted(groups.items()):
    if len(rows) != 100 or len({int(r['episode_seed']) for r in rows}) != 100:
        continue
    outcomes = Counter(r['outcome'] for r in rows)
    assert set(outcomes) <= {'success', 'floor_failure', 'timeout'}, outcomes
    successes = [int(r['steps']) for r in rows if r['outcome'] == 'success']
    assert all(1 <= int(r['steps']) <= 450 for r in rows)
    assert all(int(r['steps']) == 450 for r in rows if r['outcome'] == 'timeout')
    seed_rows.append(dict(method=method, seed=seed, p=p, n=len(rows),
                          **{f'success_by_{t}': sum(s <= t for s in successes)
                             for t in (200, 300, 400, 450)},
                          floor_failure=outcomes['floor_failure'],
                          timeout=outcomes['timeout'],
                          median_success_steps=st.median(successes) if successes else '',
                          unfrozen_pct=100*(1-st.mean(float(r['frozen_fraction']) for r in rows))))
if not seed_rows:
    raise ValueError('No full seed-rate cells')
out = sys.stdout if sys.argv[1] == '-' else Path(sys.argv[1]).open('x', newline='', encoding='utf-8')
try:
    wr = csv.DictWriter(out, fieldnames=list(seed_rows[0]))
    wr.writeheader()
    wr.writerows(seed_rows)
finally:
    if out is not sys.stdout:
        out.close()
