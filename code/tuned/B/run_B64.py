import collections, csv, ctypes, hashlib, json, os, subprocess, sys, time
from pathlib import Path
from datetime import datetime, timezone
root=Path(__file__).resolve().parent
a=root.parent/'A_critic128_seed0_optimization_20261201'
old=root.parent/'B_p005_optimized_seed0'
src=root/'source'
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,x):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(x,indent=2),encoding='utf8')
    tmp.replace(p)
def log(phase,**kw):
    with (root/'status.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(dict(phase=phase,utc=datetime.now(timezone.utc).isoformat(),**kw)),file=f)
def run(args,label,cwd,threads,d):
    env=os.environ|dict(OMP_NUM_THREADS=str(threads),MKL_NUM_THREADS=str(threads),PYTHONDONTWRITEBYTECODE='1')
    with (d/(label+'.stdout.log')).open('xb') as o,(d/(label+'.stderr.log')).open('xb') as e:
        subprocess.run([sys.executable,'-B','-u',*args],cwd=cwd,env=env,stdout=o,stderr=e,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def rows(path,prob,split,offset,n):
    with path.open(encoding='utf-8-sig',newline='') as f:
        data=[r for r in csv.DictReader(f) if float(r['probability'])==prob]
    start={'validation':2000000,'test':3000000}[split]+offset
    pairs=[(int(r['episode_seed']),int(r['freeze_seed'])) for r in data]
    assert pairs==[(start+i,start+500000+i) for i in range(n)], (path,pairs[:1],len(pairs))
    assert all(r['method']=='B' and int(r['training_seed'])==0 and 1<=int(r['steps'])<=450 for r in data),path
    answer=dict(zip(pairs,(r['outcome'] for r in data)))
    counts={k:sum(v==k for v in answer.values()) for k in ('success','failure','timeout')}
    assert sum(counts.values())==n
    return answer,dict(episodes=n,**counts,success_pct=100*counts['success']/n,first_seed=start,last_seed=start+n-1)
def compare(x,y):
    assert x.keys()==y.keys()
    return dict(collections.Counter(y[k]+' -> '+x[k] for k in x))
def evaluate(d,ck,label,split,offset,n,prob):
    log('evaluation',trial=d.name,set=label,probability=prob)
    run(['-m','robust_balance.evaluate','--checkpoints',str(ck),'--output-dir',str(d/label),
         '--episodes',str(n),'--probabilities',str(prob),'--split',split,'--episode-seed',str(offset),
         '--freeze-seed',str(offset),'--device','cpu','--progress'],label,src,1,d)
    return rows(d/label/split/'episodes.csv',prob,split,offset,n)
def rank(x):
    return sum(x[p]['success'] for p in ('dev','seen_holdout')),-sum(x[p]['failure'] for p in ('dev','seen_holdout'))
def main(variant):
    definition = read(root/'plan.json')['variants'][variant]
    assert variant.replace('_','').isalnum()
    assert not (root/'STOP_B').exists()
    d = root/variant
    with (root/(variant+'.runner.lock')).open('x',encoding='utf8') as f:
        print(os.getpid(),file=f)
    d.mkdir()
    log('training',trial=variant,definition=definition)
    run(['train_B64.py','--variant',variant],'train',root,4,d)
    job=read(d/'training-job.json')
    assert job['status']=='complete' and job['completed_frames']==4096000
    if 'success_bonus' in definition:
        assert job['actual_audit']['success_bonus_events']>0
    entries=[]
    for frames in (3584000,4096000):
        ck=Path(job['run'])/'checkpoints'/('checkpoint_%d.pt'%frames)
        with ck.open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
        sub=d/str(frames)
        sub.mkdir()
        r=dict(trial=variant,frames=frames,checkpoint=str(ck),sha256=digest,relative_dir=str(sub.relative_to(root)))
        for label,offset,legacy in [('dev',20000,'legacy_candidates/advnorm_on'),('seen_holdout',60000,'heldout_selected')]:
            x,r[label]=evaluate(sub,ck,label,'validation',offset,100,.05)
            y,r['legacy_'+label]=rows(old/'evaluation'/legacy/'episodes.csv',.05,'validation',offset,100)
            r['vs_legacy_'+label]=compare(x,y)
        dump(sub/'result.json',r)
        entries.append(r)
        log('checkpoint_compared',trial=variant,result=r)
    selected=max(entries,key=rank)
    bestpath=root/'best_so_far.json'
    prior=read(bestpath)['result'] if bestpath.exists() else None
    legacy_rank=(selected['legacy_dev']['success']+selected['legacy_seen_holdout']['success'],
                 -selected['legacy_dev']['failure']-selected['legacy_seen_holdout']['failure'])
    if prior:
        for p,o in [('dev',20000),('seen_holdout',60000)]:
            selected.setdefault('against_incumbent',{})[p]=compare(
                rows(root/selected['relative_dir']/p/'validation'/'episodes.csv',.05,'validation',o,100)[0],
                rows(root/prior['relative_dir']/p/'validation'/'episodes.csv',.05,'validation',o,100)[0])
    promoted=rank(selected)>(rank(prior) if prior else legacy_rank)
    if promoted:
        dump(bestpath,dict(method='B',training_seed=0,result=selected,full_training_settings=job))
    outcome=dict(trial=variant,selected=selected,checkpoints=entries,promoted=promoted)
    dump(d/'completed.json',outcome)
    dump(root/'latest.json',outcome)
    log('round_complete',trial=variant,result=selected,promoted=promoted)

if __name__=='__main__':
    try:
        main(sys.argv[1])
    except BaseException as e:
        log('blocked',trial=sys.argv[1],error=repr(e))
        raise