"""Make self-contained SVG figures from verified CSV files (stdlib only)."""
import csv, math, sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else __file__).resolve()
if root.is_file(): root=root.parent
def read(n):
    with (root/n).open(encoding='utf8',newline='') as f: return list(csv.DictReader(f))
agg=read('verified_summary.csv')
per=read('verified_per_seed.csv')
colors={'A':'#196298','B':'#B64C24','C':'#0C7C67','D':'#77449E'}
markers={'A':'circle','B':'square','C':'diamond','D':'triangle'}
P=[0.,.05,.1,.2]
def marker(x,y,i,color,d=5,fill='white',opacity=1):
    if i=='A': return f'<circle cx="{x}" cy="{y}" r="{d}" stroke="{color}" fill="{fill}" opacity="{opacity}" stroke-width="2"/>'
    if i=='B': return f'<rect x="{x-d}" y="{y-d}" width="{2*d}" height="{2*d}" fill="{fill}" stroke="{color}" opacity="{opacity}" stroke-width="2"/>'
    pts=([(x,y-d-1),(x+d+1,y),(x,y+d+1),(x-d-1,y)] if i=='C' else [(x,y-d-1),(x+d+1,y+d),(x-d-1,y+d)])
    return '<polygon points="'+' '.join(f'{a},{b}' for a,b in pts)+f'" fill="{fill}" stroke="{color}" opacity="{opacity}" stroke-width="2"/>'
def svg(fn,title,ylabel,avg,sd,raw,lo,hi,tick):
    box=(104,89,696,355)
    lx,ty,rx,by=box
    def y(v): return by-(v-lo)/(hi-lo)*(by-ty)
    def x(p): return lx+25+p/.2*(rx-lx-50)
    g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 465" width="760" height="465" role="img">',
       f'<title>{title}</title><desc>Results across 3 training seeds and 100 matched episodes per seed and condition. Error bars show one sample standard deviation across seeds.</desc>',
       '<rect width="760" height="465" fill="white"/>','<g font-family="Arial,sans-serif" fill="#142338">',
       f'<text x="104" y="38" font-weight="bold" font-size="23">{title}</text>',
       '<text x="104" y="62" font-size="13" fill="#465565">Mean ± sample SD across three training seeds · 100 episodes per seed and condition</text>']
    for v in range(lo,hi+1,tick):
        yy=y(v)
        g.append(f'<path d="M{lx} {yy} H{rx}" stroke="#dce3e9"/><text x="{lx-12}" y="{yy+4}" text-anchor="end" font-size="13">{v}</text>')
    for p in P:
        xx=x(p)
        g.append(f'<path d="M{xx} {by} v6" stroke="#33465a"/><text x="{xx}" y="{by+24}" text-anchor="middle" font-size="14">{p:.0%}</text>')
    g.extend([f'<path d="M{lx} {ty} V{by} H{rx}" fill="none" stroke="#33465a" stroke-width="1.3"/>',
              f'<text x="{(lx+rx)/2}" y="{by+47}" text-anchor="middle" font-size="15">Freeze-start probability per eligible step</text>',
              f'<text transform="translate(35 {(ty+by)/2}) rotate(-90)" text-anchor="middle" font-size="15">{ylabel}</text>'])
    for j,m in enumerate('ABCD'):
        co=colors[m]; delta=(j-1.5)*6; xy=[]
        for q in sorted((a for a in agg if a['method']==m),key=lambda a:float(a['p'])):
            p=float(q['p']); px=x(p)+delta; v=float(q[avg]); s=float(q[sd]); yy=y(v)
            yu,yd=y(min(hi,v+s)),y(max(lo,v-s))
            xy.append(f'{px},{yy}')
            g.append(f'<path d="M{px-3} {yu} h6 M{px} {yu} V{yd} M{px-3} {yd} h6" stroke="{co}" opacity=".53" fill="none"/>')
            for r in (r for r in per if r['method']==m and float(r['p'])==p):
                g.append(f'<circle cx="{px-3+int(r["seed"])*3}" cy="{y(float(r[raw]))}" r="2" fill="{co}" opacity=".42"/>')
        g.append(f'<polyline points="{" ".join(xy)}" fill="none" stroke="{co}" stroke-width="2.3" />')
        for pt in xy:
            xx,yy=map(float,pt.split(',')); g.append(marker(xx,yy,m,co))
        zl=150+125*j
        g.append(f'<path d="M{zl-15} 434 h30" stroke="{co}" stroke-width="2"/>')
        g.append(marker(zl,434,m,co))
        g.append(f'<text x="{zl+22}" y="439" font-size="14">Method {m}</text>')
    g.append('</g></svg>')
    (root/fn).write_text('\n'.join(g),encoding='utf8')

svg('figure_1_success.svg','Task success under action freezes','Success (%)','success_mean_pct','success_sd_pp','success_pct',0,100,20)
v=[float(a['return_mean'])+sign*float(a['return_sd']) for a in agg for sign in (-1,1)]+[float(r['team_return']) for r in per]
lo=20*math.floor(min(v)/20); hi=20*math.ceil(max(v)/20)
svg('figure_2_return.svg','Team return under action freezes','Undiscounted team return','return_mean','return_sd','team_return',lo,max(hi,lo+20),20)

