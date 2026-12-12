"""Render the limited Markdown used by the report to self-contained HTML."""
import re, sys
from html import escape
from pathlib import Path
from xml.etree import ElementTree
source=Path(sys.argv[1]).resolve()
target=Path(sys.argv[2]).resolve()
base=source.parent
assert source != target and not target.exists(), target
def inline(s):
    return re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)',lambda m:f'<a href="{escape(m[2],quote=True)}">{m[1]}</a>',escape(s))
src=source.read_text(encoding='utf8').splitlines()
out=[]
idx=0
while idx<len(src):
    line=src[idx]
    idx+=1
    if not line.strip(): continue
    if line.startswith('#'):
        h, t=line.split(' ',1); n=len(h)
        out.append(f'<h{n}>{inline(t)}</h{n}>')
    elif line.startswith('|'):
        table=[line]
        while idx<len(src) and src[idx].startswith('|'):
            table.append(src[idx]); idx+=1
        html=[]
        for i,row in enumerate(table):
            if i==1: continue
            tag='th' if i==0 else 'td'
            html.append('<tr>'+''.join(f'<{tag}>'+inline(cell.strip())+f'</{tag}>' for cell in row.strip('|').split('|'))+'</tr>')
        out.append('<table>'+html[0]+'<tbody>'+''.join(html[1:])+'</tbody></table>')
    elif line.startswith('!['):
        name=re.fullmatch(r'!\[[^\]]+\]\((figure_[1-9][0-9]*_[a-z]+\.svg)\)',line)[1]
        svg=(base/name).read_text(encoding='utf8')
        etree=ElementTree.fromstring(svg)
        assert etree.tag=='{http://www.w3.org/2000/svg}svg'
        out.append('<figure>'+svg+'</figure>')
    elif line.startswith(('**Figure ', '*Figure ')):
        out.append('<p class="caption">'+inline(line.strip('*'))+'</p>')
    else:
        out.append('<p>'+inline(line)+'</p>')
assert len([x for x in out if x.startswith('<figure>')])>=2
assert len([x for x in out if x.startswith('<table>')])>=4
css="""body{margin:0;background:#fff;color:#161e29;font:16px/1.55 Georgia,serif}
main{max-width:52rem;margin:auto;padding:2.8rem 1.5rem}h1,h2,h3{font-family:Arial,sans-serif;line-height:1.2}
h1{font-size:2.25rem;margin:0 0 .6rem}h2{margin:2rem 0 .65rem;color:#193d60;border-bottom:1px solid #dce4e9;padding-bottom:.35rem}
h3{margin:1.5rem 0 .5rem}p{margin:.55rem 0 .95rem}table{width:100%;border-collapse:collapse;font:14px/1.4 Arial,sans-serif;margin:1rem 0}
th,td{padding:.43rem .55rem;border-bottom:1px solid #dce4e9;text-align:right}th{background:#edf3f8}
th:first-child,td:first-child{text-align:left}tr:nth-child(even) td{background:#f8fafc}figure{margin:1.2rem auto}svg{max-width:100%;height:auto;display:block;margin:auto}a{color:#174d78}.caption{font-size:14px;color:#33465a}
@media print{main{max-width:none;padding:0}h2,h3{break-after:avoid}figure,tr{break-inside:avoid}body{font-size:11pt}}"""
html='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>COMP4900I Project Report</title><style>'+css+'</style></head><body><main>\n'+'\n'.join(out)+'</main></body></html>\n'
target.write_text(html,encoding='utf8')
