"""Recompute the unified COMP4900 results independently. Python 3.11 stdlib only."""
from collections import Counter
from pathlib import Path
from statistics import mean, stdev
import csv, hashlib, json, math, sys

W=Path(sys.argv[1]).resolve()
O=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None
PROBS=(0.,.05,.1,.2)
CELLS={f'{m}{s}' for m in 'ABCD' for s in range(3)}
CONTRASTS={'B-A': ('B','A'), 'D-C': ('D','C'), 'C-A': ('C','A'), 'D-B': ('D','B'),
           'interaction': ('D','C','A','B')}
def j(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def c(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,data):
    with (O/n).open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
def close(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-10),(a,b)

p=j(W/'protocol.json')
assert sha(W/'run_factorial.py')==p['runner_sha256']
assert all(sha(W/'common'/f)==d for f,d in p['train_source_sha256'].items())
assert p['training_seeds']==[0,1,2] and p['probabilities']==list(PROBS)
assert p['conditions']==dict(A=[False,False],B=[True,False],C=[False,True],D=[True,True])
assert p['mixture']==[0,.01,.05,.1,.2] and p['frames']==4096000
assert p['seed_offset']==81743 and p['horizon']==450 and p['freeze_duration']==5 and p['episodes_per_rate']==100
scene=list(range(3081743,3081843))
freeze=[k+500000 for k in scene]
assert p['seeds']==scene and p['freeze_seeds']==freeze
wanted={(rate,e,f) for rate in PROBS for e,f in zip(scene,freeze,strict=True)}
statuses=[json.loads(x) for x in (W/'status.jsonl').read_text().splitlines()]
done=[f'{x["method"]}{x["seed"]}' for x in statuses if x['phase']=='model_complete']
assert done and len(done)==len(set(done)) and set(done)<=CELLS
if O:
    assert set(done)==CELLS and statuses[-1]['phase']=='complete' and statuses[-1]['episodes']==4800

all_ep, checks, seedrows = [], [], []
for k in sorted(done):
    m,s=k[0],int(k[1])
    d=W/'results'/k
    a=j(d/'checkpoint_audit.json')
    cp=Path(a['checkpoint'])
    assert a['sha256']==sha(cp) and a['reused']==(k in ('A1','A2'))
    assert a['frames']==4096000 and a['method']==m and a['seed']==s
    assert a['task']['max_steps']==450 and a['task']['freeze_duration']==5 and a['task']['freeze_seed']==s+10000
    invariants=a['invariants']
    assert invariants['spec']==p['invariants'] and invariants['frames']==4096000
    assert len(invariants['optimizer_rates'])==2 and all(r['lr']==.0003 for r in invariants['optimizer_rates'])
    assert a['update_audit']['totals']==dict(completed_batches=1000,initial_gae_calls=1000,refresh_calls=0,epoch_records=15000,actor_steps=60000,critic_steps=60000)
    checks.append(dict(method=m,seed=s,checkpoint=str(cp),sha256=a['sha256'],reused=a['reused']))
    test=d/'evaluation'/'test'
    manifest=j(test/'manifest.json')
    assert manifest['status']=='complete' and manifest['split']=='test'
    assert manifest['probabilities']==list(PROBS) and manifest['learning'] is False
    assert manifest['episodes_per_condition']==100 and manifest['completed_episodes']==400 and manifest['freeze_duration_override'] is None
    assert manifest['deterministic_action']=='TanhNormal.deterministic_sample'
    policy,=manifest['policies']
    assert policy['method']==m and policy['training_seed']==s and policy['checkpoint']==str(cp)
    assert policy['training_signature']==a['signature']
    common=policy['training_signature']
    assert common['frames']==4096000 and common['max_steps']==450 and common['freeze_duration']==5
    assert 'num_cells=[64, 64]' in common['critic'] and 'Tanh' in common['critic']
    for k0,v in dict(lmbda=.95,entropy_coef=.005,clip_epsilon=.2).items(): assert common['algorithm'][k0]==v
    ep=c(test/'episodes.csv')
    assert len(ep)==400
    assert {(float(x['probability']),int(x['episode_seed']),int(x['freeze_seed'])) for x in ep}==wanted
    a0=c(d/'per_seed.csv')
    assert len(a0)==4
    for x in ep:
        assert x['method']==m and int(x['training_seed'])==s
        n,f=int(x['steps']),int(x['frozen_steps'])
        assert 1<=n<=450 and 0<=f<=n and math.isfinite(float(x['team_return']))
        assert abs(float(x['frozen_fraction'])-f/n)<5e-8
        assert x['outcome'] in {'success','failure','timeout'}
        assert x['outcome']!='timeout' or n==450
        assert float(x['probability'])!=0 or f==0
    all_ep.extend(ep)
    for r in PROBS:
        sub=[x for x in ep if float(x['probability'])==r]
        counts=Counter(x['outcome'] for x in sub)
        row=dict(method=m,seed=s,p=r,n=len(sub),success=counts['success'],floor_failure=counts['failure'],timeout=counts['timeout'],
            success_pct=100*counts['success']/len(sub),team_return=mean(float(x['team_return']) for x in sub),
            frozen_fraction=mean(float(x['frozen_fraction']) for x in sub))
        raw=next(x for x in a0 if float(x['p'])==r)
        for name,v in row.items():
            if name=='method': assert raw[name]==v
            else: close(raw[name],v)
        seedrows.append(row)
    print(k, 'passed:', '/'.join(str(x['success']) for x in seedrows[-4:]))
if not O: sys.exit(0)
assert len(all_ep)==4800
score={(x['method'],x['p'],x['seed']): x['success_pct'] for x in seedrows}
summary=[]
saved=j(W/'results'/'summary.json')
assert len(saved)==16
for m in 'ABCD':
    for r in PROBS:
        sub=[x for x in seedrows if x['method']==m and x['p']==r]
        ss=[x['success_pct'] for x in sub]; ts=[x['team_return'] for x in sub]
        row=dict(method=m,p=r,n=sum(x['n'] for x in sub),seed0=ss[0],seed1=ss[1],seed2=ss[2],
                 success_mean_pct=mean(ss),success_sd_pp=stdev(ss),
                 success=sum(x['success'] for x in sub),floor_failure=sum(x['floor_failure'] for x in sub),
                 timeout=sum(x['timeout'] for x in sub),return_mean=mean(ts),return_sd=stdev(ts),
                 frozen_fraction=mean(x['frozen_fraction'] for x in sub))
        old=next(x for x in saved if x['method']==m and x['p']==r)
        for key in row:
            if key!='method': close(row[key],old[key])
        assert row['success']+row['floor_failure']+row['timeout']==300
        summary.append(row)
contrasts=[]
old=c(W/'results'/'paired_contrasts.csv')
assert len(old)==20
for r in PROBS:
    for name,terms in CONTRASTS.items():
        ds=[sum((-1)**i*score[m,r,s] for i,m in enumerate(terms)) for s in range(3)]
        row=dict(p=r,contrast=name,seed0_pp=ds[0],seed1_pp=ds[1],seed2_pp=ds[2],mean_pp=mean(ds),sample_sd_pp=stdev(ds))
        prev=next(x for x in old if float(x['p'])==r and x['contrast']==name)
        for key in row:
            if key!='contrast': close(row[key],prev[key])
        contrasts.append(row)
O.mkdir(parents=True,exist_ok=True)
for n,d in [('unified_episodes.csv',all_ep),('unified_checkpoint_manifest.csv',checks),('unified_per_seed.csv',seedrows),
            ('unified_summary.csv',summary),('unified_paired_contrasts.csv',contrasts)]:
    save(n,d)
print('Full audit passed: 4800 episodes, 12 hashes, 48 evaluation conditions, and 20 paired contrasts.')

