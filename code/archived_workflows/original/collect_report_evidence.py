"""Assemble audited results and assets for the revised COMP4900I report.
Usage: python collect_report_evidence.py WORKDIR NEW_REPORT_DIR
Run only after the training runner has finished. The report prose is separate.
"""
from pathlib import Path
import csv
import json
import shutil
import subprocess
import sys

stage = Path(__file__).resolve().parent
prior = stage.parent / 'COMP4900_report_20261203'
work, dest = (Path(arg).resolve() for arg in sys.argv[1:])
assert work.name == 'ABCD_critic64_unified_factorial_20261203'
assert dest.parent == stage.parent and not dest.exists()
status = [json.loads(x) for x in (work/'status.jsonl').read_text(encoding='utf8').splitlines()]
assert {(r['method'],r['seed']) for r in status if r['phase']=='model_complete'} == {(m,s) for m in 'ABCD' for s in range(3)}
assert (work/'results'/'summary.json').is_file()
def run(script,*args):
    subprocess.run([sys.executable,'-B',str(script),*map(str,args)],check=True)
# The audit creates a new folder after independently verifying the entire experiment.
run(work/'audit_factorial.py',work,dest)
run(work/'paired_outcomes.py',dest/'unified_episodes.csv',dest/'unified_paired_outcomes.csv')
run(stage/'analyze_completion_timing.py',dest/'unified_completion_timing.csv',dest/'unified_episodes.csv')
run(stage/'audit_recovery_opportunity.py',work,dest/'unified_recovery_opportunity.csv')
run(stage/'make_unified_figures.py',dest)
for name in ['figure_1_success.svg','figure_2_return.svg','verified_summary.csv','verified_per_seed.csv',
             'all_episodes.csv','all_recovery_events.csv','audit_results_v2.py','make_figures.py']:
    shutil.copy2(prior/name,dest/name)
for name in ['audit_factorial.py','paired_outcomes.py','protocol.json','CHANGES.md']:
    shutil.copy2(work/name,dest/name)
for name in ['collect_report_evidence.py','analyze_completion_timing.py','audit_recovery_opportunity.py',
             'make_unified_figures.py','render_unified_report.py']:
    shutil.copy2(stage/name,dest/name)
timing=dest/'unified_completion_timing.csv'
with timing.open(encoding='utf-8-sig',newline='') as f:
    assert len(list(csv.DictReader(f)))==48
print(f'Verified evidence staged in {dest}; report prose and archive still to be assembled.')

