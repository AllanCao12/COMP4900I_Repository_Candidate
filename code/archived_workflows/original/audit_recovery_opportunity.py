"""Audit five-step freeze logs and group recovery by a fixed observation window."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys

W = Path(sys.argv[1])
OUT = sys.argv[2]
CELLS = sys.argv[3:] or [f'{m}{s}' for m in 'ABCD' for s in range(3)]
K, WINDOW, PERSIST = 5, 10, 3

def read(p):
    with p.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def key(r):
    return tuple(r[c] for c in ('method', 'training_seed', 'probability', 'episode',
                                'episode_seed', 'freeze_seed'))

def opt(v):
    return int(v) if v else None

grouped = defaultdict(Counter)
events_total = 0
for cell in CELLS:
    folder = W / 'results' / cell / 'evaluation' / 'test'
    episodes = {key(e): e for e in read(folder / 'episodes.csv')}
    assert len(episodes) == 400, cell
    raw_events = defaultdict(list)
    for r in read(folder / 'recoveries.csv'):
        assert key(r) in episodes
        raw_events[key(r)].append(r)
    for k, ep in episodes.items():
        es = sorted(raw_events[k], key=lambda r: int(r['start_step']))
        end = int(ep['steps'])
        actual_frozen = 0
        for i, e in enumerate(es):
            agent, start = int(e['agent']), int(e['start_step'])
            nxt = int(es[i+1]['start_step']) if i+1 < len(es) else None
            resume, recovered, latency = (opt(e[f]) for f in
                 ('resume_step', 'recovered_step', 'recovery_steps'))
            assert 0 <= agent < 3 and 1 <= start <= end
            release = start + K
            assert not nxt or nxt >= release
            actual_frozen += min(K, end-start+1)
            status = e['status']
            assert status in {'recovered', 'new_freeze', 'failure', 'episode_end'}
            assert (resume == release) if resume is not None else (
                end < release or (status == 'new_freeze' and nxt == release))
            assert (status == 'recovered') == (recovered is not None)
            assert e['support_lost_during_freeze'] in ('True', 'False')
            if status != 'recovered':
                assert latency is None
            if status == 'recovered':
                assert resume is not None and latency == recovered-resume+1 and latency >= PERSIST
                assert recovered < end and (nxt is None or recovered < nxt)
                cat = 'confirmed_within_10' if recovered < release+WINDOW else 'unresolved_at_10'
            elif status == 'new_freeze':
                assert nxt is not None and not e['terminal_outcome']
                cat = ('next_freeze_before_resume' if resume is None else
                       'next_freeze_within_10' if nxt < release+WINDOW else 'unresolved_at_10')
            else:
                assert nxt is None and e['terminal_outcome'] == ep['outcome']
                assert (status == 'failure') == (ep['outcome'] == 'failure')
                cat = ('ended_mid_freeze' if end < release-1 else
                       'ended_at_last_frozen_step' if end == release-1 else
                       'terminal_'+ep['outcome']+'_within_10' if end < release+WINDOW else
                       'unresolved_at_10')
            for g in ((k[0], k[1], float(k[2]), e['support_lost_during_freeze']),
                      (k[0], 'all', float(k[2]), e['support_lost_during_freeze'])):
                grouped[g][cat] += 1
            events_total += 1
        assert actual_frozen == int(ep['frozen_steps']), (cell, k)
cats = ('ended_mid_freeze', 'ended_at_last_frozen_step', 'next_freeze_before_resume',
        'confirmed_within_10', 'next_freeze_within_10', 'terminal_success_within_10',
        'terminal_failure_within_10', 'terminal_timeout_within_10', 'unresolved_at_10')
f = sys.stdout if OUT == '-' else Path(OUT).open('x', newline='', encoding='utf-8')
writer = csv.writer(f)
writer.writerow(('method', 'training_seed', 'probability', 'support_lost_during_freeze',
                 'all_events', *cats))
for g, cs in sorted(grouped.items()):
    writer.writerow((*g, sum(cs.values()), *(cs[c] for c in cats)))
if f is not sys.stdout:
    f.close()
print(f'Audited {events_total} events across {len(CELLS)} checkpoint evaluations', file=sys.stderr)
