"""Sequential preregistered COMP4900I A-recipe factorial on June."""
from collections import Counter
from dataclasses import asdict,replace
from datetime import datetime,timezone
from pathlib import Path
from statistics import mean,stdev
import csv,hashlib,json,os,pickle,subprocess,sys
W=Path(__file__).resolve().parent
OLD=W.parent/'ABCD_critic64_multiseed_final_20261203'
COMMON=W/'common'
sys.path[:0]=[str(COMMON),str(COMMON/'source')]
import torch
from epoch_gae import NATIVE_HASHES
from training_checks import verify_saved_invariants
from robust_balance.config import BalanceConfig
from robust_balance.evaluate import load_saved_actor
torch.set_num_threads(1)
SET=json.loads((COMMON/'selected_settings.json').read_text())
RATES=[0.,.05,.10,.20]
SEEDS=range(3)
FRAMES=4096000
OFF=81743
SMOKE=81973
def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def js(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,x):
    with Path(p).open('x',encoding='utf8') as f: json.dump(x,f,indent=2)
def status(phase,**fields):
    with (W/'status.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),phase=phase,**fields)),file=f)
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def out(p,data):
    with p.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def check_stop():
    if (W/'STOP').exists(): status('stopped');raise SystemExit(0)
def execute(cwd,stem,argv,threads):
    check_stop()
    env=os.environ|dict(OMP_NUM_THREADS=str(threads),MKL_NUM_THREADS=str(threads),PYTHONDONTWRITEBYTECODE='1')
    with (W/f'{stem}.stdout.log').open('xb') as o,(W/f'{stem}.stderr.log').open('xb') as e:
        subprocess.run([sys.executable,'-B','-u',*argv],cwd=cwd,env=env,stdout=o,stderr=e,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def audit_checkpoint(cp,m,s,frames):
    actor, task, meta=load_saved_actor(cp,device='cpu')
    assert meta['training_seed']==s and meta['method']==m
    want=replace(BalanceConfig(**SET['task']),method=m,seed=s,freeze_seed=s+10000,device='cpu',num_envs=64)
    assert task==want,(task,want)
    assert task.actor_dim==(25 if m in 'CD' else 17)
    assert task.probabilities==((0.,.01,.05,.10,.20) if m in 'BD' else (0.,))
    assert tuple(actor(torch.zeros(1,3,task.actor_dim)).shape)==(1,3,2)
    with (cp.parent.parent/'config.pkl').open('rb') as f:
        _,_,alg,model,seed,cfg,critic=[pickle.load(f) for _ in range(7)]
    assert asdict(alg)==SET['algorithm']
    assert model.hidden_dim==64 and model.embedding_dim==16 and critic.num_cells==[64,64] and critic.activation_class is torch.nn.Tanh
    for k,v in SET['experiment'].items():
        if k not in ('save_folder','max_n_frames'): assert getattr(cfg,k)==v,(k,getattr(cfg,k),v)
    assert cfg.max_n_frames==frames and meta['training_signature']['frames']==frames
    d=torch.load(cp,map_location='cpu',weights_only=False)
    verify_saved_invariants(d['training_invariants'],SET['invariants'],frames,d)
    assert d['epoch_gae']['native_source_sha256']==NATIVE_HASHES
    cp_hash=sha(cp)
    return dict(checkpoint=str(cp),sha256=cp_hash,method=m,seed=s,frames=frames,task=asdict(task),
                signature=meta['training_signature'],invariants=d['training_invariants'],update_audit=d['epoch_gae'])
def evaluate(cp,m,s,folder,stem,offset,n,pp):
    execute(COMMON/'source',stem,['-m','robust_balance.evaluate','--checkpoints',str(cp),'--output-dir',str(folder),
             '--episodes',str(n),'--probabilities',*map(str,pp),'--split','test','--episode-seed',str(offset),
             '--freeze-seed',str(offset),'--device','cpu'],1)
    log=folder/'test'
    e=rows(log/'episodes.csv')
    expected={(p,3000000+offset+i,3500000+offset+i) for p in pp for i in range(n)}
    assert Counter((float(r['probability']),int(r['episode_seed']),int(r['freeze_seed'])) for r in e)==Counter(expected)
    assert all(r['method']==m and int(r['training_seed'])==s and 1<=int(r['steps'])<=450
                and r['outcome'] in ('success','failure','timeout') and (r['outcome']!='timeout' or int(r['steps'])==450)
                and (float(r['probability'])>0 or int(r['frozen_steps'])==0) for r in e)
    mf=js(log/'manifest.json')
    assert mf['status']=='complete' and mf['deterministic_action']=='TanhNormal.deterministic_sample' and not mf['learning']
    assert mf['completed_episodes']==len(e) and mf['episodes_per_condition']==n and mf['probabilities']==pp
    return e
def train(m,s,frames,folder,stem):
    args=['reproduce_training.py','--method',m,'--seed',str(s),'--frames',str(frames),'--device','cpu','--save-folder',str(folder)]
    execute(COMMON,stem,args,4)
    (cp,)=folder.rglob(f'checkpoint_{frames}.pt')
    return cp
def plan():
    # Reuse with exact code, setting and counters, not merely a matching summary.
    old=js(OLD/'protocol.json')
    orig=Path(old['methods']['A']['recipe'])
    frozen={}
    for rel, hashes in (('',old['methods']['A']['runner_file_hashes']),('source/robust_balance',old['methods']['A']['training_source_hashes'])):
        for n,h in hashes.items():
            p=Path(rel)/n
            assert sha(COMMON/p)==sha(OLD/'A'/p)==sha(orig/p)==h,(p,h)
            frozen[p.as_posix()]=h
    reuse={}
    for n in (1,2):
        v=js(OLD/f'results/A{n}/verified.json')
        verified=audit_checkpoint(Path(v['checkpoint']),'A',n,FRAMES)
        assert verified['sha256']==v['sha256']
        reuse[f'A{n}']=verified
    seen=0
    es={str(3000000+OFF+i) for i in range(100)}
    fs={str(3500000+OFF+i) for i in range(100)}
    for path in W.parents[1].rglob('episodes.csv'):
        for row in rows(path):
            assert row.get('episode_seed') not in es and row.get('freeze_seed') not in fs,path
        seen+=1
    save(W/'protocol.json',dict(conditions=dict(A=[False,False],B=[True,False],C=[False,True],D=[True,True]),
        condition_keys=['mixed_freeze_training','teammate_observations_and_encoder'],mixture=[0.,.01,.05,.10,.20],
        training_seeds=list(SEEDS),frames=FRAMES,freeze_duration=5,horizon=450,seed_offset=OFF,
        seeds=list(range(3000000+OFF,3000100+OFF)),freeze_seeds=list(range(3500000+OFF,3500100+OFF)),
        reuses=reuse,refused_reuse=dict(A0='Legacy checkpoint lacks epoch-GAE and exact optimizer-update audit; retrain with common launcher.'),
        prior_csvs_checked=seen,probabilities=RATES,episodes_per_rate=100,smoke_offset=SMOKE,
        train_source_sha256=frozen,runner_sha256=sha(W/'run_factorial.py'),invariants=SET['invariants'],
        common_recipe='Exact archived A launcher and core source, every method; native shared reward in training and eval, no success bonus.',
        planned_contrasts={'freeze_without_team':'B-A','freeze_with_team':'D-C','team_without_freeze':'C-A','team_with_freeze':'D-B','interaction':'(D-C)-(B-A)'},
        chronology='Locked before supplemental training and fresh formal evaluation. Report descriptive seed-paired contrasts regardless of sign and keep original results separate.'))
    print('Plan locked. Checked',seen,'archived episode CSVs; A1 and A2 verified.')
def main():
    with (W/'runner.lock').open('x',encoding='utf8') as f: f.write(str(os.getpid()))
    p=js(W/'protocol.json')
    assert p['runner_sha256']==sha(W/'run_factorial.py')
    assert all(sha(COMMON/n)==h for n,h in p['train_source_sha256'].items())
    (W/'smoke').mkdir()
    for m in 'ABCD':
        status('smoke',method=m)
        cp=train(m,0,4096,W/'smoke'/m/'training',f'{m}_smoke_train')
        verified=audit_checkpoint(cp,m,0,4096)
        evaluate(cp,m,0,W/'smoke'/m/'evaluation',f'{m}_smoke_eval',SMOKE,1,[0.,.20])
        save(W/'smoke'/m/'verified.json',verified)
    status('preflight_passed')
    (W/'results').mkdir()
    all_rows=[]
    for m in 'ABCD':
        for s in SEEDS:
            check_stop()
            k=f'{m}{s}'
            run=W/'results'/k
            run.mkdir()
            reuse=p['reuses'].get(k)
            if reuse:
                cp=Path(reuse['checkpoint'])
                assert sha(cp)==reuse['sha256']
                v=audit_checkpoint(cp,m,s,FRAMES)
            else:
                status('training',method=m,seed=s,checkpoint_frames=FRAMES)
                cp=train(m,s,FRAMES,run/'training',f'{k}_train')
                v=audit_checkpoint(cp,m,s,FRAMES)
            save(run/'checkpoint_audit.json',v|dict(reused=bool(reuse)))
            status('evaluation',method=m,seed=s,checkpoint=str(cp),reused=bool(reuse))
            e=evaluate(cp,m,s,run/'evaluation',f'{k}_eval',OFF,100,RATES)
            rates=[]
            for prob in RATES:
                block=[r for r in e if float(r['probability'])==prob]
                count=Counter(r['outcome'] for r in block)
                rates.append(dict(method=m,seed=s,p=prob,n=len(block),success=count['success'],floor_failure=count['failure'],timeout=count['timeout'],
                                  success_pct=100*count['success']/len(block),team_return=mean(float(r['team_return']) for r in block),
                                  frozen_fraction=mean(float(r['frozen_fraction']) for r in block)))
            out(run/'per_seed.csv',rates)
            all_rows+=rates
            status('model_complete',method=m,seed=s,rows=rates)
    out(W/'results'/'per_seed.csv',all_rows)
    aggregate=[]; contrasts=[]
    for prob in RATES:
        d={}
        for m in 'ABCD':
            rr=[r for r in all_rows if r['method']==m and r['p']==prob]
            scores=[r['success_pct'] for r in rr]; returns=[r['team_return'] for r in rr]
            assert len(scores)==3
            d[m]=scores
            aggregate.append(dict(method=m,p=prob,n=sum(r['n'] for r in rr),seed0=scores[0],seed1=scores[1],seed2=scores[2],
                success_mean_pct=mean(scores),success_sd_pp=stdev(scores),success=sum(r['success'] for r in rr),
                floor_failure=sum(r['floor_failure'] for r in rr),timeout=sum(r['timeout'] for r in rr),
                return_mean=mean(returns),return_sd=stdev(returns),frozen_fraction=mean(r['frozen_fraction'] for r in rr)))
        for label,c in {'B-A':[-1,1,0,0],'D-C':[0,0,-1,1],'C-A':[-1,0,1,0],'D-B':[0,-1,0,1],'interaction':[1,-1,-1,1]}.items():
            x=[sum(d[m][s]*v for m,v in zip('ABCD',c)) for s in SEEDS]
            contrasts.append(dict(p=prob,contrast=label,seed0_pp=x[0],seed1_pp=x[1],seed2_pp=x[2],mean_pp=mean(x),sample_sd_pp=stdev(x)))
    assert sum(r['n'] for r in aggregate)==4800
    out(W/'results'/'summary.csv',aggregate)
    out(W/'results'/'paired_contrasts.csv',contrasts)
    save(W/'results'/'summary.json',aggregate)
    status('complete',models=12,episodes=4800)
if __name__=='__main__':
    try:
        if sys.argv[1:]==['--lock']: plan()
        elif not sys.argv[1:]: main()
        else: raise ValueError(sys.argv)
    except Exception as e:
        status('failed',error=repr(e));raise


