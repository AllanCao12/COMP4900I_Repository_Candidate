"""Build a non-destructive report and supplement after all eight runs complete."""
from pathlib import Path
from collections import Counter
from statistics import mean, stdev
from shutil import copy2
import json, subprocess, sys, zipfile
import run_factorial as f
W=f.W
OUT=W.parents[1]
BASE=OUT/'COMP4900_Report_Code_and_Models_Review'
NAMES=dict(A='Native-Clean',B='Native-Mixed',C='Team-Clean',D='Team-Mixed')
RATES=f.RATES
CONTRASTS=['B-A','D-C','C-A','D-B']
def main():
    p=f.js(W/'protocol.json')
    assert p['training_seeds']==[3,4] and p['base_training_seeds']==[0,1,2]
    assert all(f.sha(f.COMMON/k)==h for k,h in p['hashes'].items())
    assert f.sha(W/'run_extension.py')==p['driver_sha256']
    stored=f.rows(W/'results'/'per_seed.csv')
    old=f.rows(BASE/'evidence'/'unified_episodes.csv')
    nested={}
    panel={(rate,es,fs) for rate in RATES for es,fs in zip(p['seeds'],p['freeze_seeds'])}
    mapping=[]; episodes=[]
    for s in range(5):
        for m in 'ABCD':
            if s in (3,4):
                d=W/'results'/f'{m}{s}'
                audit=f.js(d/'checkpoint_audit.json')
                cp=Path(audit['checkpoint'])
                cfg=cp.parent.parent/'config.pkl'
                assert audit['sha256']==f.sha(cp)
                assert audit==json.loads(json.dumps(f.audit_checkpoint(cp,m,s,p['frames'])))
                ev=d/'evaluation'/'test'
                mf=f.js(ev/'manifest.json')
                assert mf['status']=='complete' and not mf['learning'] and mf['deterministic_action']=='TanhNormal.deterministic_sample'
                rows=f.rows(ev/'episodes.csv')
                assert all(r['method']==m and int(r['training_seed'])==s for r in rows)
                mapping.append((m,s,cp,cfg))
            else:
                rows=[r for r in old if r['method']==m and int(r['training_seed'])==s]
            assert Counter((float(r['probability']),int(r['episode_seed']),int(r['freeze_seed'])) for r in rows)==Counter(panel)
            assert all(r['outcome'] in ('success','failure','timeout') and 1<=int(r['steps'])<=450 and
                      (r['outcome']!='timeout' or int(r['steps'])==450) for r in rows)
            episodes.extend({k:r.get(k,'') for k in old[0]} for r in rows)
            for rate in RATES:
                ct=Counter(r['outcome'] for r in rows if float(r['probability'])==rate)
                nested[m,s,rate]=ct['success']
                if s>2:
                    (r,)= [r for r in stored if r['method']==m and int(r['seed'])==s and float(r['p'])==rate]
                    assert (int(r['n']),int(r['success']),int(r['floor_failure']),int(r['timeout']))==(100,ct['success'],ct['failure'],ct['timeout'])
    assert len(episodes)==8000 and len(mapping)==8 and len(stored)==32
    def vals(k,rate):
        return [nested[k[0],s,rate]-(nested[k[-1],s,rate] if len(k)>1 else 0) for s in range(5)]
    def fmt(v):return f'{v:.1f}'
    def signed(v):return f'{v:+.1f}'
    def cell(xs):return f'{fmt(mean(xs))} +/- {fmt(stdev(xs))}'
    def compare(k):
        v=vals(k,.2)
        a,b=k.split('-')
        return f'{k} ({a} versus {b}) averaged {signed(mean(v[3:]))} percentage points in the two new seeds and {signed(mean(v))} across all five seeds ({sum(x>0 for x in v)} positive, {sum(x==0 for x in v)} tied, {sum(x<0 for x in v)} negative).'
    summary=compare('B-A')+' '+compare('D-C')
    def effects(k):
        v=vals(k,.2)[3:]
        return ('positive in both new seeds' if min(v)>0 else
                'negative in both new seeds' if max(v)<0 else
                'not consistently positive in the new seeds')
    scope=(f'The 20% contrast was {effects("B-A")} without the teammate encoder (B-A) and {effects("D-C")} with it (D-C). '
           'This comparison is specific to the tested setup, not evidence of robustness to different tasks or fault schedules.')
    timeouts=sum(r['outcome']=='timeout' for r in episodes)
    nonsuccess=sum(r['outcome']!='success' for r in episodes)
    half='The follow-up reused the same 100 scenario seeds and freeze streams at each rate. It tests sensitivity to training randomness, not transfer to new scenes.'
    section=['### 4.7 Independent training-seed follow-up','',
        'We added seeds 3 and 4 after the original three-seed comparison. All four methods were trained from scratch with the same fixed 4,096,000-frame recipe, and only the full-budget checkpoint was evaluated. The locked primary contrasts were B-A and D-C at 20% freeze-start probability. No hyperparameter, reward, or checkpoint selection was based on the extension.',
        '',half+' The extension contributes 3,200 episodes (8 policies, 4 rates and 100 episodes per rate). The earlier tuned comparison is separate.',
        '', 'Five-seed shared-recipe success rates (%; mean +/- sample SD across training seeds).',
        '', '| Test freeze-start probability | A | B | C | D |','|:--|--:|--:|--:|--:|']
    for rate in RATES:
        section.append('| '+' | '.join([f'{rate:.0%}',*(cell(vals(m,rate)) for m in 'ABCD')])+' |')
    section+=['','Paired success differences at 20% (percentage points; positive favors the first method).',
              '', '| Contrast | Seed 0 | Seed 1 | Seed 2 | Seed 3 | Seed 4 | Original mean | New mean | All five mean |',
              '|:--|--:|--:|--:|--:|--:|--:|--:|--:|']
    rows=[]
    for rate in RATES:
        for k in list('ABCD')+CONTRASTS:
            v=vals(k,rate)
            rows.append(dict(p=rate,metric=k,**{f'seed{s}':x for s,x in enumerate(v)},original_mean=mean(v[:3]),new_mean=mean(v[3:]),five_seed_mean=mean(v),sample_sd=stdev(v)))
            if rate==.2 and k in CONTRASTS:
                section.append('| '+' | '.join([k,*(signed(i) for i in v),signed(mean(v[:3])),signed(mean(v[3:])),signed(mean(v))])+' |')
    section+=['',summary+' The unit of training replication is the seed, not the episode. We report descriptive differences rather than treating repeated episodes as independent model fits.','','']
    dest=OUT/'COMP4900_Independent_Seed_Supplement'
    dest.mkdir(exist_ok=False)
    models=dest/'models'
    index=[]
    for m,s,cp,cfg in mapping:
        name=f'Unified-{NAMES[m]}-s{s}'
        root=models/name
        (root/'checkpoints').mkdir(parents=True)
        dst=root/'checkpoints'/f'{name}.pt'
        cdst=root/'config.pkl'
        copy2(cp,dst); copy2(cfg,cdst)
        h,ch=f.sha(dst),f.sha(cdst)
        assert h==f.sha(cp) and ch==f.sha(cfg)
        d=dest/'audits'/f'{m}{s}'; d.mkdir(parents=True)
        copy2(W/'results'/f'{m}{s}'/'checkpoint_audit.json',d)
        index.append(dict(model=f'{m}{s}',name=name,method=m,seed=s,checkpoint=dst.relative_to(dest).as_posix(),
                          config=cdst.relative_to(dest).as_posix(),sha256=h,config_sha256=ch))
    orig=BASE/'report'/'COMP4900_Project_Report.md'
    t=orig.read_text(encoding='utf-8')
    assert t.count('## 5. Conclusion')==1
    t=t.replace('## 5. Conclusion','\n'.join(section)+'## 5. Conclusion')
    start=t.index('The shared-recipe experiment shows a cost')
    end=t.index('The outcome and timing logs',start)
    t=t[:start]+('With the shared training recipe, the five-seed results show the performance trade-off across test freeze rates in Section 4.7. At the most severe rate tested (20%), '+summary+' '
                  'The earlier tuned comparison used a different recipe and scene panel and is not pooled with this extension.\n\n')+t[end:]
    t=t.replace('The present descriptive conclusions do not require those experiments. The priority for a stronger claim about the 20% gain would be new training seeds at the same fixed recipe and checkpoints, not more episodes of the same three policies.', 'Section 4.7 adds two independent fits per method under the same recipe and uses the same paired scene panel.')
    t=t.replace('A study aimed at identifying the mechanism should first add independent training seeds and use matched-capacity actor controls, then separate fault duration from total exposure.', 'Mechanism studies should use matched-capacity actor controls and separate fault duration from total exposure.')
    a=t.index('## Abstract')
    b=t.index('## 1. Introduction',a)
    t=t[:a]+('## Abstract\n\n'
             'We study cooperative ball transport by three MAPPO agents in VMAS Balance under recurring five-step action freezes. A controlled 2 x 2 comparison varies mixed-freeze training and mean-pooled teammate observations plus their encoder while fixing the reward, optimization settings, critic width, and training budget. '
             'The original experiment and the independent-seed follow-up cover five training seeds per method, with 100 paired scenarios at each of four test freeze-start probabilities (8,000 episode evaluations). '
             f'At 0% freeze-start probability, mixed training changed mean success by {signed(mean(vals("B-A",0.)))} percentage points without the encoder and {signed(mean(vals("D-C",0.)))} with it. '
             f'At 20%, those differences were {signed(mean(vals("B-A",.2)))} and {signed(mean(vals("D-C",.2)))} points. '+scope+' '
             f'Timeouts accounted for {100*timeouts/nonsuccess:.1f}% of unsuccessful controlled episodes. An earlier separately tuned comparison provides context but does not isolate these factors.\n\n')+t[b:]
    t=t.replace('With three independent fits per method and one paired scene panel,','With five independent fits per method including Section 4.7, and one paired scene panel,')
    t=t.replace('The outcome and timing logs explain why high return or few floor failures do not imply dependable completion.', scope+'\\n\\nThe original outcome and timing logs show why high return or few floor failures do not imply dependable completion.'.replace('\\n','\n'))
    t=t.replace('## Appendix. Baseline learning curves','The independent-seed supplement contains these eight additional matched checkpoint/configuration pairs. The original package contains all earlier models.\n\n| Method | Seed 3 | Seed 4 |\n|:--|:--|:--|\n'+''.join(f'| {m} | Unified-{NAMES[m]}-s3 | Unified-{NAMES[m]}-s4 |\n' for m in 'ABCD')+'\n## Appendix. Baseline learning curves',1)
    md=dest/'COMP4900_Project_Report_Independent_Seeds.md'
    htm=md.with_suffix('.html')
    md.write_text(t,encoding='utf-8')
    for image in orig.parent.glob('figure_*.svg'):copy2(image,dest)
    subprocess.run([sys.executable,'-B',str(BASE/'code'/'analysis'/'render_unified_report.py'),str(md),str(htm)],check=True)
    assert 'Independent training-seed follow-up' in htm.read_text(encoding='utf-8')
    f.out(dest/'paired_seed_summary.csv',rows)
    f.out(dest/'controlled_episodes_8000.csv',episodes)
    f.out(dest/'model_index.csv',index)
    for name in ['run_extension.py','finish_extension.py','run_factorial.py','protocol.json','CHANGES.md','baseline_protocol.json']:
        copy2(W/name,dest)
    from shutil import copytree
    copytree(f.COMMON,dest/'common',ignore=__import__('shutil').ignore_patterns('__pycache__','*.pyc'))
    z=dest.with_suffix('.zip')
    with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED) as zz:
        for item in dest.rglob('*'):
            if item.is_file(): zz.write(item,item.relative_to(dest))
    with zipfile.ZipFile(z) as zz: assert zz.testzip() is None
    print(summary)
    print(htm)
    print(z)
if __name__=='__main__':main()

