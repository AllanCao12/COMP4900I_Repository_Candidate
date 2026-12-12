
"""Visualize the 10 fixed-width training windows for each Unified A seed."""
import csv, sys
from pathlib import Path
data, dest = map(Path,sys.argv[1:])
with data.open(encoding='utf8',newline='') as f: rows=list(csv.DictReader(f))
assert len(rows)==30
x=lambda i: 89+60.5*i
y=lambda p: 334-2.75*p
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 420" role="img" aria-labelledby="t">',
     '<title id="t">Unified A: success during training for seeds 0, 1, and 2</title>',
     '<rect width="760" height="420" fill="white"/>',
     '<g font-family="Arial,sans-serif" fill="#182438" font-size="13">',
     '<text x="89" y="26" font-size="19" font-weight="bold">Unified A: baseline learning curves</text>',
     '<text x="89" y="47">Completed training episodes, grouped by terminal frame</text>']
for v in range(0,101,20):
    svg.extend([f'<line x1="89" x2="694" y1="{y(v)}" y2="{y(v)}" stroke="#dce3eb"/>',
                f'<text x="80" y="{y(v)+4}" text-anchor="end">{v}</text>'])
svg.extend(['<path d="M89 59 V334 H694" fill="none" stroke="#58718d"/>',
            '<text x="24" y="200" transform="rotate(-90 24 200)" text-anchor="middle">Training success (%)</text>',
            '<text x="392" y="381" text-anchor="middle">Environment frames (millions), at end of window</text>'])
for i in (0,2,4,6,8,10):
    svg.append(f'<text x="{x(i)}" y="355" text-anchor="middle">{0.4096*i:.2f}</text>')
for seed,color,dash in [(0,'#196298',''),(1,'#9f3e18','5 3'),(2,'#694286','9 4')]:
    r=sorted((q for q in rows if int(q['training_seed'])==seed),key=lambda q:int(q['to_frame_inclusive']))
    assert len(r)==10 and all(int(q['to_frame_inclusive'])==i*409600 for i,q in enumerate(r,1))
    val=[float(q['success_pct']) for q in r]
    pts=' '.join(f'{x(i)},{y(p):.2f}' for i,p in enumerate(val,1))
    svg.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="2.6" stroke-dasharray="{dash}" fill="none"/>')
    svg.extend(f'<circle cx="{x(i)}" cy="{y(p):.2f}" r="3.5" fill="{color}"/>' for i,p in enumerate(val,1))
    u=438+85*seed
    svg.append(f'<line x1="{u}" x2="{u+18}" y1="26" y2="26" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/><text x="{u+23}" y="30">Seed {seed}</text>')
svg.append('</g></svg>')
with dest.open('x',encoding='utf8') as f:f.write('\n'.join(svg))

