"""Run only the 50 additional test episodes per freeze rate, then pool the two panels."""
from run_multiseed import W,P,R,sha,evaluate,check_stop,save
from pathlib import Path
from datetime import datetime,timezone
from statistics import mean,stdev
from collections import Counter
import csv,json,os,sys,time

D=W/'results_100'
AMEND=W/'protocol_100.json'

def status(phase,**kw):
 with (W/'extension_status.jsonl').open('a',encoding='utf8') as f:
  print(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),phase=phase,**kw)),file=f)

def keys(rows):
 return {(float(r['probability']),int(r['episode_seed']),int(r['freeze_seed'])) for r in rows}

def read_rows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def write_csv(path,rows):
 with path.open('x',encoding='utf8',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)

def lock_protocol():
 offset=P['offset']+50
 probs=P['evaluation_probabilities']
 e=range(3000000+offset,3000050+offset)
 sets=[{str(s) for s in e},{str(s+500000) for s in e}]
 assert not (set(P['episode_seeds']) & set(e))
 n=0
 for p in W.parents[1].rglob('episodes.csv'):
  for r in read_rows(p):
   assert r.get('episode_seed') not in sets[0] and r.get('freeze_seed') not in sets[1],p
  n+=1
 save(AMEND,dict(prior_protocol_sha256=sha(W/'protocol.json'),first_offset=P['offset'],additional_offset=offset,episodes_per_probability=100,additional_episodes_per_probability=50,freeze_probabilities=probs,horizon=450,freeze_duration=5,all_episode_seeds=P['episode_seeds']+list(e),all_freeze_seeds=P['freeze_seeds']+[s+500000 for s in e],previous_csvs_checked=n,amended_utc=datetime.now(timezone.utc).isoformat(),changes='Change sample size only per Lydia; retain all 50 original cases and add 50 unused matched scene seeds per rate. No new training. Report combined 100-case results; no tuning.'))
 print('Extension seeds verified unused across',n,'prior CSVs')

def main():
 a=json.loads(AMEND.read_text(encoding='utf8'))
 assert sha(W/'protocol.json')==a['prior_protocol_sha256']
 with (W/'extension.lock').open('xb') as f:f.write(str(os.getpid()).encode())
 status('waiting_for_first_panel')
 deadline=time.monotonic()+14*3600
 while True:
  check_stop()
  logs=(W/'status.jsonl').read_text(encoding='utf8').splitlines()
  # Ignore an incomplete line if the primary producer is appending right now.
  phase=None
  for line in reversed(logs):
   try:phase=json.loads(line)['phase'];break
   except json.JSONDecodeError:continue
  if phase=='complete' and (R/'paper_summary.json').is_file():break
  if phase in ('failed','stopped'):
   status('base_blocked',base_phase=phase);return
  if time.monotonic()>deadline:raise TimeoutError('First panel still incomplete')
  time.sleep(15)
 check_stop()
 phases=[json.loads(line) for line in (W/'status.jsonl').read_text(encoding='utf8').splitlines()]
 assert {(j['method'],j['seed']) for j in phases if j['phase']=='model_complete'}=={(m,s) for m in 'ABCD' for s in range(3)}
 D.mkdir(exist_ok=False)
 counts=[]
 want={(p,e,f) for p in a['freeze_probabilities'] for e,f in zip(a['all_episode_seeds'],a['all_freeze_seeds'],strict=True)}
 for m in 'ABCD':
  for s in range(3):
   check_stop()
   k=f'{m}{s}'
   base=R/k
   source=json.loads((base/'verified.json').read_text())
   cp=Path(source['checkpoint'])
   assert sha(cp)==source['sha256']
   first=read_rows(base/'test/episodes.csv')
   assert len(first)==200
   status('evaluation',method=m,seed=s,checkpoint=str(cp),sha256=source['sha256'])
   more=evaluate(m,s,cp,D/k,W/f'{k}_extra_eval',a['additional_offset'],50,a['freeze_probabilities'])
   rows=first+more
   assert len(rows)==400 and keys(rows)==want
   assert all(r['method']==m and int(r['training_seed'])==s and 1<=int(r['steps'])<=450 and r['outcome'] in ('success','failure','timeout') for r in rows)
   write_csv(D/k/'pooled_episodes.csv',rows)
   summary=[]
   for p in a['freeze_probabilities']:
    c=Counter(r['outcome'] for r in rows if float(r['probability'])==p)
    assert sum(c.values())==100
    summary.append(dict(method=m,training_seed=s,freeze_probability=p,episodes=100,success=c['success'],drop=c['failure'],timeout=c['timeout'],success_pct=c['success']))
   save(D/k/'verified.json',dict(checkpoint=str(cp),sha256=source['sha256'],rows=summary))
   counts+=summary
   status('model_complete',method=m,seed=s,rows=summary)
 write_csv(D/'per_seed.csv',counts)
 aggregate=[]
 for m in 'ABCD':
  for p in a['freeze_probabilities']:
   rows=[r for r in counts if r['method']==m and r['freeze_probability']==p]
   assert [r['training_seed'] for r in rows]==[0,1,2]
   rates=[r['success_pct'] for r in rows]
   aggregate.append(dict(method=m,freeze_probability=p,seed0_pct=rates[0],seed1_pct=rates[1],seed2_pct=rates[2],mean_pct=round(mean(rates),4),sample_sd_pct=round(stdev(rates),4),success=sum(r['success'] for r in rows),drop=sum(r['drop'] for r in rows),timeout=sum(r['timeout'] for r in rows),episodes=sum(r['episodes'] for r in rows)))
 write_csv(D/'paper_summary.csv',aggregate)
 save(D/'paper_summary.json',aggregate)
 status('complete',models=12,episodes=4800)

if __name__=='__main__':
 try:
  if sys.argv[1:]==['--lock-protocol']:lock_protocol()
  elif not sys.argv[1:]:main()
  else:raise ValueError(sys.argv)
 except Exception as e:
  status('failed',error=repr(e));raise

