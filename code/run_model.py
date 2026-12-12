
"""Run matching evaluators using the portable report model index."""
import argparse, csv, hashlib, os, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
agents=root/'agents'
with (agents/'model_index.csv').open(encoding='utf-8',newline='') as f:
    index={(r['experiment'],r['model']):r for r in csv.DictReader(f)}
def files(row):
    cp=(agents/Path(row['checkpoint']).relative_to('models')).resolve()
    cfg=(agents/Path(row['config']).relative_to('models')).resolve()
    for p,key in ((cp,'sha256'),(cfg,'config_sha256')):
        if not p.is_relative_to(agents):
            raise ValueError(f'Unexpected path: {p}')
        with p.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=row[key]:
                raise ValueError(f'SHA-256 mismatch: {p}')
    return cp
def source(group):
    return root/('code/tuned/C/source' if group=='tuned' else f'code/{group}/source')
def reset_env():
    return os.environ | {'OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
def verify(group):
    sys.path.insert(0,str(source(group)))
    from robust_balance.evaluate import load_saved_actor
    import torch
    torch.set_num_threads(1)
    for (g,k),r in index.items():
        if g!=group: continue
        policy, cfg, meta=load_saved_actor(files(r),'cpu')
        assert (meta['method'],meta['training_seed'],meta['training_signature']['frames'])==(r['method'],int(r['training_seed']),int(r['frames'])),r
        assert cfg.max_steps==450 and cfg.freeze_duration==5 and cfg.extended==(r['method'] in 'CD'),r
        assert all(t.isfinite().all() for t in policy.parameters()),r
        print(f'{g}/{k}: {r["model_name"]} verified')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    subs=ap.add_subparsers(dest='command',required=True)
    v=subs.add_parser('verify');v.add_argument('group',nargs='?',choices=('tuned','unified','pilot'))
    e=subs.add_parser('evaluate');e.add_argument('group',choices=('unified','tuned'));e.add_argument('model')
    e.add_argument('--output',type=Path,required=True);e.add_argument('--episodes',type=int);e.add_argument('--probabilities',nargs='+',type=float,default=[0.,.05,.1,.2]);e.add_argument('--render-first',action='store_true');e.add_argument('--include-untrained',action='store_true')
    p=subs.add_parser('replay');p.add_argument('model');p.add_argument('episode_seed',type=int)
    p.add_argument('freeze_seed',type=int);p.add_argument('--render',action='store_true')
    a=ap.parse_args()
    if a.command=='verify':
        if a.group:verify(a.group)
        else:
            for g in ('unified','tuned','pilot'):
                subprocess.run([sys.executable,'-B',__file__,'verify',g],check=True,env=reset_env())
    elif a.command=='evaluate':
        row=index.get((a.group,a.model)) or next((r for (g,k),r in index.items() if g==a.group and r['model_name']==a.model),None)
        if row is None: ap.error('Pick A0-D4 for unified, A0-D2 for tuned, or a corresponding model name in model_index.csv.')
        if a.output.exists(): ap.error('Choose a new output folder.')
        ep=100 if a.episodes is None else a.episodes
        if not 1<=ep<=100:ap.error('--episodes must be from 1 to 100')
        seed={'unified':81743,'tuned':41357}[a.group]
        cmd=[sys.executable,'-B','-m','robust_balance.evaluate','--checkpoints',str(files(row)),'--output-dir',str(a.output.resolve()),'--episodes',str(ep),'--probabilities',*map(str,a.probabilities),'--split','test','--episode-seed',str(seed),'--freeze-seed',str(seed),'--device','cpu']
        if a.render_first:cmd.append('--render-first')
        if a.include_untrained:cmd.append('--include-untrained')
        subprocess.run(cmd,cwd=source(a.group),check=True,env=reset_env())
    else:
        sys.path[:0]=[str(source('pilot')),str(root/'code/pilot')]
        from robust_balance.evaluate import load_saved_actor
        from rollout import sim
        import torch
        torch.set_num_threads(1)
        row=index.get(('pilot',a.model)) or next((r for (g,k),r in index.items() if g=='pilot' and r['model_name']==a.model),None)
        if row is None:ap.error('Choose A81, wide, or either corresponding full model name.')
        policy,cfg,_=load_saved_actor(files(row),'cpu')
        result,steps,_,_,track,_=sim(policy,cfg,vars(a),500,render=a.render)
        print(f'{row["model_name"]}: {result}, steps={steps}')
        if steps>=450: print(f'distance450={track[449][1]:.9f}; distance{steps}={track[-1][1]:.9f}')
if __name__=='__main__':main()

