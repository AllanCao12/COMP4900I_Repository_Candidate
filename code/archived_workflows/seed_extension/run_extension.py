"""Locked two-seed extension to the archived unified factorial."""
from collections import Counter
from pathlib import Path
from statistics import mean
import csv, os, sys
import run_factorial as f

W=f.W
SEEDS=(3,4)
RATES=f.RATES
def main():
    with (W/'runner.lock').open('x') as file:
        file.write(str(os.getpid()))
    prior=f.js(W/'baseline_protocol.json')
    assert f.sha(W/'run_factorial.py')==prior['runner_sha256']
    assert all(f.sha(f.COMMON/k)==v for k,v in prior['train_source_sha256'].items())
    assert prior['training_seeds']==[0,1,2] and prior['frames']==f.FRAMES
    assert prior['probabilities']==RATES and prior['episodes_per_rate']==100
    f.save(W/'protocol.json',dict(training_seeds=list(SEEDS), base_training_seeds=prior['training_seeds'],
        methods=list('ABCD'), frames=f.FRAMES, horizon=prior['horizon'], freeze_duration=prior['freeze_duration'],
        mixture=prior['mixture'], conditions=prior['conditions'], probabilities=RATES, episodes_per_rate=100,
        seed_offset=prior['seed_offset'], seeds=prior['seeds'], freeze_seeds=prior['freeze_seeds'],
        selection='Train every method from scratch at each new seed; evaluate only the full-budget checkpoint.',
        primary={'p':.20,'paired_differences':['B-A','D-C']}, secondary='Other rates and teammate contrasts are descriptive.',
        rationale='Reuse the locked controlled panel to assess training-seed replication, not generalization to unseen layouts.',
        hashes=prior['train_source_sha256'], baseline_protocol_sha256=f.sha(W/'baseline_protocol.json'),
        driver_sha256=f.sha(W/'run_extension.py'), invariants=prior['invariants']))
    f.status('plan_locked',models=8,episodes=3200,seeds=list(SEEDS))
    result=W/'results'
    result.mkdir()
    records=[]
    for s in SEEDS:
        for m in 'ABCD':
            f.check_stop()
            key=f'{m}{s}'
            d=result/key
            d.mkdir()
            f.status('training',method=m,seed=s,frames=f.FRAMES)
            cp=f.train(m,s,f.FRAMES,d/'training',key+'_train')
            f.save(d/'checkpoint_audit.json',f.audit_checkpoint(cp,m,s,f.FRAMES))
            f.status('evaluation',method=m,seed=s,checkpoint=str(cp))
            rows=f.evaluate(cp,m,s,d/'evaluation',key+'_eval',prior['seed_offset'],100,RATES)
            per=[]
            for p in RATES:
                block=[r for r in rows if float(r['probability'])==p]
                assert len(block)==100
                c=Counter(r['outcome'] for r in block)
                per.append(dict(method=m, seed=s, p=p, n=100, success=c['success'], floor_failure=c['failure'],
                                timeout=c['timeout'], success_pct=c['success'],
                                team_return=mean(float(r['team_return']) for r in block),
                                frozen_fraction=mean(float(r['frozen_fraction']) for r in block)))
            f.out(d/'per_seed.csv',per)
            records.extend(per)
            f.status('model_complete',method=m,seed=s,rows=per)
    assert len(records)==32 and sum(r['n'] for r in records)==3200
    f.out(result/'per_seed.csv',records)
    f.status('complete',models=8,episodes=3200)
if __name__=='__main__':
    try:
        main()
    except Exception as e:
        f.status('failed',error=repr(e))
        raise

