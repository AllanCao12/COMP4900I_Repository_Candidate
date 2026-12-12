"""Pair scenario outcomes without re-running simulation.
Usage: python paired_outcomes.py <audited all-episode CSV> [new output CSV]
"""
from collections import Counter
from pathlib import Path
import csv,sys
rates=(0,.05,.1,.2)
outcomes=('success','failure','timeout')
comparisons=(('A','B'),('C','D'),('A','C'),('B','D'))
with Path(sys.argv[1]).open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==4800
lookup={}
for r in rows:
    k=(r['method'],int(r['training_seed']),float(r['probability']))
    pair=(int(r['episode_seed']),int(r['freeze_seed']))
    sub=lookup.setdefault(k,{})
    assert pair not in sub and r['outcome'] in outcomes
    sub[pair]=r['outcome']
expected=set(lookup[('A',0,0)])
assert len(expected)==100 and len(lookup)==48
assert all(set(d)==expected for d in lookup.values())
output=[]
for ref,new in comparisons:
    for rate in rates:
        pooled=Counter()
        for seed in range(3):
            left,right=lookup[ref,seed,rate],lookup[new,seed,rate]
            counts=Counter((left[k],right[k]) for k in expected)
            gain=sum(counts[a,'success'] for a in outcomes[1:])
            loss=sum(counts['success',b] for b in outcomes[1:])
            assert gain-loss==sum(v=='success' for v in right.values())-sum(v=='success' for v in left.values())
            pooled.update(counts)
            output.append(dict(contrast=f'{new}-{ref}',p=rate,seed=seed,n=100,success_gains=gain,success_losses=loss,
                               net_successes=gain-loss,**{f'{a}_to_{b}':counts[a,b] for a in outcomes for b in outcomes}))
        gain=sum(pooled[a,'success'] for a in outcomes[1:])
        loss=sum(pooled['success',b] for b in outcomes[1:])
        output.append(dict(contrast=f'{new}-{ref}',p=rate,seed='pooled',n=300,success_gains=gain,success_losses=loss,
                           net_successes=gain-loss,**{f'{a}_to_{b}':pooled[a,b] for a in outcomes for b in outcomes}))
        print(f'{new}-{ref} p={rate:.0%}: +{gain} / -{loss}, net {gain-loss:+d}; '
              f'floor failure to timeout {pooled["failure","timeout"]}, timeout to floor failure {pooled["timeout","failure"]}')
if len(sys.argv)>2:
    with Path(sys.argv[2]).open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(output[0])); w.writeheader(); w.writerows(output)

