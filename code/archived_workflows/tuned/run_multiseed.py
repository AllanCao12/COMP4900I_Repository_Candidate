from pathlib import Path
from datetime import datetime,timezone
from statistics import mean,stdev
from collections import Counter
import csv,hashlib,json,os,re,subprocess,sys
W=Path(__file__).resolve().parent
P=json.loads((W/'protocol.json').read_text())
R=W/'results'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def status(phase,**kw):
 with (W/'status.jsonl').open('a',encoding='utf8') as f:
  print(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),phase=phase,**kw)),file=f)
def save(path,data):
 with path.open('x',encoding='utf8') as f:json.dump(data,f,indent=2)
def run(cwd,logs,cmd,threads=4):
 env=os.environ|dict(OMP_NUM_THREADS=str(threads),MKL_NUM_THREADS=str(threads),PYTHONDONTWRITEBYTECODE='1')
 with logs.with_suffix('.stdout.log').open('xb') as out, logs.with_suffix('.stderr.log').open('xb') as err:
  subprocess.run([sys.executable,'-B','-u',*cmd],cwd=cwd,env=env,stdout=out,stderr=err,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def check_stop():
 if (W/'STOP').exists():
  status('stopped');raise SystemExit(0)
def evaluate(m,s,cp,target,logs,offset,episodes,probs):
 run(W/'C/source',logs,['-m','robust_balance.evaluate','--checkpoints',str(cp),'--output-dir',str(target),'--episodes',str(episodes),'--probabilities',*map(str,probs),'--split','test','--episode-seed',str(offset),'--freeze-seed',str(offset),'--device','cpu','--progress'],threads=1)
 with (target/'test/episodes.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
 expected={(p,3000000+offset+i,3500000+offset+i) for p in probs for i in range(episodes)}
 assert len(rows)==len(expected)
 assert {(float(r['probability']),int(r['episode_seed']),int(r['freeze_seed'])) for r in rows}==expected
 assert all(r['method']==m and int(r['training_seed'])==s and 1<=int(r['steps'])<=450 and r['outcome'] in ('success','failure','timeout') for r in rows)
 return rows
def training(m,s):
 d=W/m/f'seed{s}'
 cmd={'A':['reproduce_training.py','--method','A','--frames','4096000','--device','cpu','--save-folder',str(d)],'B':['train_B64.py','--variant','narrow_decay_start025'],'C':['train_C.py','lambda_090'],'D':['train_D.py','--variant','narrow_decay_start025']}[m]+['--seed',str(s)]
 status('training',method=m,seed=s,command=cmd)
 run(W/m,W/f'{m}{s}_train',cmd)
 pts=list(d.rglob('checkpoint_4096000.pt'))
 assert len(pts)==1,(m,s,pts)
 return pts[0]
def main():
 with (W/'runner.lock').open('xb') as lock:lock.write(str(os.getpid()).encode())
 R.mkdir(exist_ok=False)
 smoke=W/'smoke'
 smoke.mkdir()
 for key,data in P['reused'].items():
  check_stop()
  cp=Path(data['checkpoint'])
  assert sha(cp)==data['sha256']
  status('smoke',method=key[0],seed=int(key[1]))
  evaluate(key[0],int(key[1]),cp,smoke/key,smoke/key,41307,1,[0,.20])
 status('preflight_passed')
 counts=[]
 for m in 'ABCD':
  for s in range(3):
   check_stop()
   k=f'{m}{s}'
   existing=P['reused'].get(k)
   cp=Path(existing['checkpoint']) if existing else training(m,s)
   h=sha(cp)
   if existing:assert h==existing['sha256']
   check_stop()
   status('evaluation',method=m,seed=s,reused=bool(existing),checkpoint=str(cp),sha256=h)
   rows=evaluate(m,s,cp,R/k,W/f'{k}_eval',P['offset'],50,P['evaluation_probabilities'])
   summary=[]
   for p in P['evaluation_probabilities']:
    items=[r for r in rows if float(r['probability'])==p]
    c=Counter(r['outcome'] for r in items)
    summary.append(dict(method=m,training_seed=s,freeze_probability=p,episodes=len(items),success=c['success'],drop=c['failure'],timeout=c['timeout'],success_pct=100*c['success']/len(items)))
   save(R/k/'verified.json',dict(checkpoint=str(cp),sha256=h,reused=bool(existing),rows=summary))
   counts+=summary
   status('model_complete',method=m,seed=s,rows=summary)
 with (R/'per_seed.csv').open('x',encoding='utf8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(counts[0]));writer.writeheader();writer.writerows(counts)
 aggregate=[]
 for m in 'ABCD':
  for p in P['evaluation_probabilities']:
   rows=[r for r in counts if r['method']==m and r['freeze_probability']==p]
   assert [r['training_seed'] for r in rows]==[0,1,2]
   rates=[r['success_pct'] for r in rows]
   aggregate.append(dict(method=m,freeze_probability=p,seed0_pct=rates[0],seed1_pct=rates[1],seed2_pct=rates[2],mean_pct=round(mean(rates),4),sample_sd_pct=round(stdev(rates),4),success=sum(r['success'] for r in rows),drop=sum(r['drop'] for r in rows),timeout=sum(r['timeout'] for r in rows),episodes=sum(r['episodes'] for r in rows)))
 with (R/'paper_summary.csv').open('x',encoding='utf8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(aggregate[0]));writer.writeheader();writer.writerows(aggregate)
 save(R/'paper_summary.json',aggregate)
 status('complete',models=12,episodes=2400)
if __name__=='__main__':
 try:main()
 except Exception as e:
  status('failed',error=repr(e));raise

