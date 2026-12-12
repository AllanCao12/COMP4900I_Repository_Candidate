"""Recalculate paper results independently from both raw 50-episode panels.
Usage: python audit_results.py PATH_TO_RUN_DIRECTORY [OUTPUT_DIRECTORY]
"""
import csv, hashlib, json, math, sys
from collections import Counter
from pathlib import Path
from statistics import mean, stdev

W = Path(sys.argv[1]).resolve()
O = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent
P = (0., .05, .1, .2)
S = range(3)
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
def output(name, data):
    with (O/name).open('w', encoding='utf8', newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(data[0])); wr.writeheader(); wr.writerows(data)

am=js(W/'protocol_100.json')
assert sha(W/'protocol.json')==am['prior_protocol_sha256']
pro=js(W/'protocol.json')
assert pro['frames']==4096000 and pro['training_seeds']==[0,1,2]
for method in 'ABCD':
    entry=pro['methods'][method]
    for base, field in ((W/method,'runner_file_hashes'),(W/method/'source'/'robust_balance','training_source_hashes')):
        for name,expected in entry[field].items():
            assert sha(base/name)==expected,(method,name)
assert list(P)==am['freeze_probabilities'] and am['horizon']==450 and am['freeze_duration']==5
assert am['all_episode_seeds']==list(range(3041357,3041457))
assert am['all_freeze_seeds']==[x+500000 for x in am['all_episode_seeds']]
st=[json.loads(x) for x in (W/'extension_status.jsonl').read_text().splitlines()]
assert st[-1]['phase']=='complete' and st[-1]['episodes']==4800 and st[-1]['models']==12
per_seed, provenance, episodes, recs=[],[],[],[]
for m in 'ABCD':
    for s in S:
        key=f'{m}{s}'
        b=W/'results'/key
        e=W/'results_100'/key
        v,q=js(b/'verified.json'),js(e/'verified.json')
        assert v['sha256']==q['sha256']==sha(Path(v['checkpoint'])) and v['checkpoint']==q['checkpoint']
        provenance.append(dict(method=m, training_seed=s, checkpoint=v['checkpoint'], sha256=v['sha256'], reused=v['reused']))
        ps=[]
        for folder,seedrange in ((b,range(3041357,3041407)),(e,range(3041407,3041457))):
            mf=js(folder/'test/manifest.json')
            assert mf['status']=='complete' and mf['split']=='test' and mf['episodes_per_condition']==50 and mf['completed_episodes']==200
            assert mf['learning'] is False and mf['deterministic_action']=='TanhNormal.deterministic_sample'
            assert mf['probabilities']==list(P) and mf['freeze_duration_override'] is None
            policy,=mf['policies']
            signature=policy['training_signature']
            assert policy['checkpoint']==v['checkpoint'] and policy['method']==m and policy['training_seed']==s
            assert signature['frames']==4096000 and signature['max_steps']==450 and signature['freeze_duration']==5
            assert signature['n_agents']==3 and signature['package_mass']==5.0 and 'num_cells=[64, 64]' in signature['critic'] and 'Tanh' in signature['critic']
            assert signature['algorithm']['lmbda']=={'A':.95,'B':.95,'C':.9,'D':.925}[m]
            assert signature['algorithm']['clip_epsilon']==.2 and signature['algorithm']['entropy_coef']==.005
            for name,val in dict(gamma=.99,lr=.0003,on_policy_collected_frames_per_batch=4096,on_policy_n_envs_per_worker=64,on_policy_n_minibatch_iters=15,on_policy_minibatch_size=1024).items():
                assert signature['training_settings'][name]==val,(m,s,name)
            rs=rows(folder/'test/episodes.csv')
            assert Counter((float(r['probability']),int(r['episode_seed']),int(r['freeze_seed'])) for r in rs)==Counter((p,n,n+500000) for p in P for n in seedrange)
            for r in rs:
                assert r['method']==m and int(r['training_seed'])==s
                out=r['outcome']; assert out in ('success','failure','timeout')
                n, fr=int(r['steps']),int(r['frozen_steps'])
                assert 1<=n<=450 and (out!='timeout' or n==450) and 0<=fr<=n
                assert math.isclose(fr/n,float(r['frozen_fraction']),abs_tol=5e-8)
                assert fr==0 if float(r['probability'])==0 else True
                assert math.isfinite(float(r['team_return']))
            ps+=rs
            rec=rows(folder/'test/recoveries.csv')
            ri={(float(r['probability']),int(r['episode_seed'])):r for r in rs}
            for rr in rec:
                assert rr['method']==m and int(rr['training_seed'])==s
                p, seed=float(rr['probability']), int(rr['episode_seed'])
                assert p>0 and (p,seed) in ri and int(rr['freeze_seed'])==seed+500000
                assert rr['status'] in ('recovered','failure','new_freeze','episode_end')
                assert (int(rr['recovery_steps'])>=3 if rr['status']=='recovered' else not rr['recovery_steps'])
            recs+=rec
        assert ps==rows(e/'pooled_episodes.csv')
        episodes+=ps
        for p in P:
            sel=[r for r in ps if float(r['probability'])==p]
            count=Counter(r['outcome'] for r in sel)
            assert len(sel)==100
            done=[int(r['steps']) for r in sel if r['outcome']=='success']
            per_seed.append(dict(method=m,seed=s,p=p,n=len(sel),success=count['success'],drop=count['failure'],timeout=count['timeout'],
                                 success_pct=count['success'],team_return=mean(float(r['team_return']) for r in sel),
                                 successful_steps=mean(done) if done else None,
                                 frozen_fraction=mean(float(r['frozen_fraction']) for r in sel),
                                 beam_tilt=mean(float(r['mean_abs_beam_tilt']) for r in sel),
                                 spacing=mean(float(r['mean_spacing_imbalance']) for r in sel)))
assert len(episodes)==4800 and len(provenance)==12
aggregate=[]
for m in 'ABCD':
    for p in P:
        rr=[r for r in per_seed if r['method']==m and r['p']==p]
        sr=[r['success_pct'] for r in rr]
        published=next(r for r in js(W/'results_100'/'paper_summary.json') if r['method']==m and r['freeze_probability']==p)
        assert all(sum(r[k] for r in rr)==published[k] for k in ('success','drop','timeout'))
        assert abs(mean(sr)-published['mean_pct'])<.000051 and abs(stdev(sr)-published['sample_sd_pct'])<.000051
        rec=[r for r in recs if r['method']==m and float(r['probability'])==p]
        rc=Counter(r['status'] for r in rec)
        recovered=[int(r['recovery_steps']) for r in rec if r['status']=='recovered']
        aggregate.append(dict(method=m,p=p,n=300,success=sum(sr),drop=published['drop'],timeout=published['timeout'],
                              seed0=sr[0],seed1=sr[1],seed2=sr[2],success_mean_pct=mean(sr),success_sd_pp=stdev(sr),
                              return_mean=mean(r['team_return'] for r in rr),return_sd=stdev(r['team_return'] for r in rr),
                              frozen_fraction=mean(r['frozen_fraction'] for r in rr),
                              tilt=mean(r['beam_tilt'] for r in rr),spacing=mean(r['spacing'] for r in rr),
                              recovery_events=len(rec),recovered=rc['recovered'],new_freeze=rc['new_freeze'],
                              recovery_failure=rc['failure'],recovery_episode_end=rc['episode_end'],
                              other_recovery_status=len(rec)-sum(rc[t] for t in ('recovered','new_freeze','failure','episode_end')),
                              recovered_only_mean_steps=mean(recovered) if recovered else None))
O.mkdir(parents=True,exist_ok=True)
for filename,data in [('verified_summary.csv',aggregate),('verified_per_seed.csv',per_seed),('checkpoint_manifest.csv',provenance),
                      ('all_episodes.csv',episodes),('all_recovery_events.csv',recs)]:
    if data and '--check-only' not in sys.argv[3:]: output(filename,data)
print('Audit passed: 12 checkpoint hashes, 48 cells, 100 paired episodes per cell, 4800 total.')
for r in aggregate:
    print("{method} p={p:>4.2f} success {success_mean_pct:>5.1f} +- {success_sd_pp:>4.1f} | drops {drop:>3}, timeouts {timeout:>3} | return {return_mean:>6.1f} +- {return_sd:>5.1f}".format(**r))

