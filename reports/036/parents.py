"""Summarize the matched direct-parent run. Keep run-level phases paired."""
import csv
from pathlib import Path
import json
import re
from statistics import median

here=Path(__file__).resolve().parent
clients=['prior','standing','previous','deferred','peer']
cases={'scope100':'100k · eight','reach':'100k · reach','scope':'50k · eight','single':'50k · one'}
seeds=[17,42,73]
counts={}
runs={}
for line in (here/'parents.log').read_text().splitlines():
    if line.startswith('WORK '):
        _,c,e,s,*numbers=line.split()
        key=c,e,int(s)
        assert key not in counts
        w=list(map(int,numbers))
        slot,chunks,q,jobs,cutoffs,unary,alone,frontier,jsi,changes,one,minimum,stabilizes=w
        assert q+unary+alone+frontier==jobs==jsi and jobs-cutoffs==changes
        assert stabilizes==128
        counts[key]=w
    if line.startswith('PROBE '):
        c,e,s,data=json.loads(line[6:])
        assert (c,e,s) not in runs and set(data)==set(clients)
        assert all(len(data[k])==5 and all(len(t)==3 and min(t)>0 for t in data[k]) for k in clients)
        runs[c,e,s]=data
assert len(counts)==len(runs)==24
def output(name,headers,records):
    with (here/name).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(headers.split())
        writer.writerows(records)

output('parent-work.csv','case runtime seed slot chunks queued jobs cutoffs unary alone frontier jsi_jobs jsi_changes jsi_one_child jsi_min_height stabilizations',
       [[*key,*w] for key,w in counts.items()])
rows=[]
records=[]
panels={}
for e in ('chrome','native'):
    for c,label in cases.items():
        panel=panels[c+e]={}
        panel['counts']=[counts[c,e,s] for s in seeds]
        cells=[e,label]
        for k in clients:
            per_seed=[]
            for s in seeds:
                triple=runs[c,e,s][k]
                metrics=[(*t,t[0]+t[1],sum(t)) for t in triple]
                per_seed.append([median(xs)/1000 for xs in zip(*metrics)])
            overall=[median(xs) for xs in zip(*per_seed)]
            panel[k]=[overall,per_seed]
            records.append([c,e,k,*overall,*[v[1] for v in per_seed],*[v[2] for v in per_seed]])
            cells.append(f'{overall[1]:.3f} / {overall[2]/8:.3f}')
        rows.append('<tr>'+''.join(f'<td>{v}</td>' for v in cells)+'</tr>')
output('parents.csv','case runtime client open_ms first128_ms next1024_ms session128_ms session1152_ms first128_s17 first128_s42 first128_s73 next1024_s17 next1024_s42 next1024_s73',records)
html=(here/'index.html').read_text()
for tag,body in [('tbody id="parent-rows"','\n'.join(rows)),
                 ('script type="application/json" id="parent-data"',json.dumps(panels,separators=(',',':')))]:
    end=tag.split()[0]
    html,n=re.subn('<'+tag+'>.*?</'+end+'>',lambda _: '<'+tag+'>'+body+'</'+end+'>',html,flags=re.S)
    assert n==1
(here/'index.html').write_text(html)
