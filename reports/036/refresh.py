"""Regenerate the explorer and table from a Standing --scope run."""
import base64, csv, json, re, sys, zlib
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
archive = here / "samples.zlib.b64"
if len(sys.argv)>1:
    archive.write_bytes(base64.encodebytes(zlib.compress(Path(sys.argv[1]).read_bytes(),9)))
raw = zlib.decompress(base64.b64decode(archive.read_bytes()))
cases = {'single':'50k · one', 'scope':'50k · eight', 'scope100':'100k · eight', 'reach':'100k · reach'}
clients = 'general sd-general bespoke sd-bespoke peer standing fresh'.split()
seeds = [17,42,73]
data, out, rows, steps = {}, {}, [], {}
for line in raw.decode().splitlines():
    if line.startswith('TIMES '):
        c,n,e,s,i,k,a = json.loads(line[6:])
        key = (c,e,s,i,k)
        assert key not in data and len(a)==129 and a==sorted(a) and a[0]>0
        data[key] = a
    elif line.startswith('STEPS '):
        _,c,e,s,k,start,total,peak = line.split()
        steps[c,e,int(s),k] = [int(start),int(total),int(peak)]
assert len(data)==1176 and len(steps)==48
def leads(a,b):
    wins = [i for i,(x,y) in enumerate(zip(a,b)) if x<y]
    return [min(wins) if wins else None,(1+max((i for i in range(129) if i not in wins),default=-1) if 128 in wins else None)]
table = []
for c,label in cases.items():
    for e in ['chrome','native']:
        panel = out[c+e] = {}
        for k in clients:
            runs = [[data[c,e,s,i,k] for i in range(7)] for s in seeds]
            def metric(f):
                return [median(f(a) for a in group)/1000 for group in runs]
            curve = [median(metric(lambda a:a[j])) for j in range(129)]
            repairs = sorted(y-x for group in runs for a in group for x,y in zip(a,a[1:]))
            panel[k] = dict(v=curve,repair=median(metric(lambda a:a[-1]-a[0])),
                typical=median(repairs),p95=repairs[(95*len(repairs)-1)//100],seeds=metric(lambda a:a[-1]))
        cells = [label,e]
        for k,p in panel.items():
            v = p['v']
            cells.append(f'{v[-1]:.3f}' if e=='native' else f'{v[-1]:.1f}')
            gap = []
            for ref in ['fresh','peer']:
                gap.extend(leads(v,panel[ref]['v']))
            rows.append([c,e,k,v[0],p['repair'],v[-1],*p['seeds'],p['typical'],p['p95'],*gap])
        table.append('<tr>'+''.join('<td>'+v+'</td>' for v in cells)+'</tr>')
with (here/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('case runtime client open_ms repairs_ms session_ms seed17_ms seed42_ms seed73_ms median_edit_us p95_edit_us first_fresh sustained_fresh first_peer sustained_peer'.split())
    w.writerows(rows)
page=here/'index.html'
if page.exists():
    html=page.read_text()
    for tag,content in [('tbody id="sessions"','\n'.join(table)),('script type="application/json" id="samples"',json.dumps(out,separators=(',',':')))]:
        end=tag.split()[0]
        html,count=re.subn('<'+tag+'>.*?</'+end+'>','<'+tag+'>'+content+'</'+end+'>',html,flags=re.S)
        assert count==1
    page.write_text(html)
