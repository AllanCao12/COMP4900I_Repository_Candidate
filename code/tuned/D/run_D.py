import collections, csv, ctypes, hashlib, json, os, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
root=Path(__file__).resolve().parent
src=root/'source'
wroot=root.parent/'D_critic128_seed0_optimization_20261202'
old=root.parent/'D_mixed_seed0_local_20261201'
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):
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
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def rows(path,split,offset,n):
    with path.open(encoding='utf-8-sig',newline='') as f:
        data=[r for r in csv.DictReader(f) if float(r['probability'])==.05]
    start={'validation':2000000,'test':3000000}[split]+offset
    pairs=[(int(r['episode_seed']),int(r['freeze_seed'])) for r in data]
    assert pairs==[(start+i,start+500000+i) for i in range(n)], (path,pairs[:1],len(pairs))
    assert all(r['method']=='D' and int(r['training_seed'])==0 and float(r['probability'])==.05
               and 0<=int(r['frozen_steps'])<=int(r['steps']) and 1<=int(r['steps'])<=450 for r in data),path
    answer=dict(zip(pairs,(r['outcome'] for r in data)))
    counts={k:sum(v==k for v in answer.values()) for k in ('success','failure','timeout')}
    assert sum(counts.values())==n
    return answer,dict(episodes=n,**counts,success_pct=100*counts['success']/n,first_seed=start,last_seed=start+n-1)
def compare(x,y):
    assert x.keys()==y.keys()
    return dict(collections.Counter(y[k]+' -> '+x[k] for k in x))
def evaluate(d,ck,label,split,offset,n):
    log('evaluation',trial=d.parent.name,checkpoint=d.name,panel=label)
    run(['-m','robust_balance.evaluate','--checkpoints',str(ck),'--output-dir',str(d/label),
         '--episodes',str(n),'--probabilities','.05','--split',split,'--episode-seed',str(offset),
         '--freeze-seed',str(offset),'--device','cpu','--progress'],label,src,1,d)
    return rows(d/label/split/'episodes.csv',split,offset,n)
def rank(x):
    return sum(x[p]['success'] for p in ('dev','seen_holdout')),-sum(x[p]['failure'] for p in ('dev','seen_holdout'))
def main(variant):
    definition=read(root/'plan.json')['variants'][variant]
    if (root/'STOP_D').exists(): return
    wide=read(wroot/'best_so_far.json')['result']
    assert sha(Path(wide['checkpoint']))==wide['sha256'] and wide['frames'] in (3584000,4096000)
    assert (wroot/'diagnostics_timeout_after_lambda090'/'summary.json').is_file()
    if variant!='advnorm_lr_decay_retry01':
        previous=read(root/'latest.json')
        assert previous==read(root/previous['trial']/'completed.json') and not previous['target_met']
    with (root/(variant+'.runner.lock')).open('x',encoding='utf8') as f: print(os.getpid(),file=f)
    d=root/variant
    d.mkdir()
    legacy_runs=read(old/'completed.json')['checkpoints']
    for record in legacy_runs: assert sha(Path(record['path']))==record['sha256']
    log('training',trial=variant,definition=definition)
    run(['train_D.py','--variant',variant],'train',root,4,d)
    job=read(d/'training-job.json')
    assert job['status']=='complete' and job['completed_frames']==4096000
    bestpath=root/'best_so_far.json'
    prior=read(bestpath)['result'] if bestpath.exists() else None
    panels=[('dev',20000),('seen_holdout',60000)]
    entries=[]
    for frames in (3584000,4096000):
        ck=Path(job['run'])/'checkpoints'/('checkpoint_%d.pt'%frames)
        sub=d/str(frames)
        sub.mkdir()
        r=dict(trial=variant,frames=frames,checkpoint=str(ck),sha256=sha(ck),relative_dir=str(sub.relative_to(root)))
        refs=('dev_B_matched','heldout_B_matched') if frames==3584000 else ('dev_final','heldout_final')
        for (label,offset),legacy in zip(panels,refs):
            x,r[label]=evaluate(sub,ck,label,'validation',offset,100)
            y,r['reference_'+label]=rows(old/legacy/'validation'/'episodes.csv','validation',offset,100)
            r['vs_reference_'+label]=compare(x,y)
            z,r['wide_' + label]=rows(wroot/wide['relative_dir']/label/'validation'/'episodes.csv','validation',offset,100)
            r['vs_d128_'+label]=compare(x,z)
            if prior:
                y,_=rows(root/prior['relative_dir']/label/'validation'/'episodes.csv','validation',offset,100)
                r['vs_incumbent_'+label]=compare(x,y)
        save(sub/'result.json',r)
        entries.append(r)
        log('checkpoint_compared',trial=variant,result=r)
    selected=max(entries,key=rank)
    target=None
    promoted=not prior or rank(selected)>rank(prior)
    if promoted:
        save(bestpath,dict(method='D',training_seed=0,result=selected,full_training_settings=job,
            ranking='pooled successes, fewer drops, incumbent on ties'))
    for i,r in enumerate(sorted(entries,key=rank,reverse=True)):
        if not read(root/'plan.json').get('defer_confirmation',False) and r['dev']['success_pct']>=80:
            offset=190000+1000*definition['confirmation_id']+250*i
            _,r['fresh']=evaluate(root/r['relative_dir'],Path(r['checkpoint']),'fresh','test',offset,200)
            r['target_met']=r['fresh']['success_pct']>=80
            save(root/r['relative_dir']/'result.json',r)
            if r['target_met']:
                target=r
                break
    if promoted:
        save(bestpath,dict(method='D',training_seed=0,result=selected,full_training_settings=job,
            ranking='pooled successes, fewer drops, incumbent on ties'))
    output=dict(trial=variant,selected=selected,checkpoints=entries,promoted=promoted,target_met=target is not None,target_checkpoint=target)
    save(d/'completed.json',output)
    save(root/'latest.json',output)
    if target: save(root/'completed.json',output)
    log('target_met' if target else 'round_complete',trial=variant,result=target or selected,promoted=promoted)
if __name__=='__main__':
    try: main(sys.argv[1])
    except BaseException as e:
        log('blocked',trial=sys.argv[1],error=repr(e)); raise
