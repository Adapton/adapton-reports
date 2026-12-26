"""Matched comparisons for the two stages of the shared-input study."""
import csv
import json
import re
from statistics import median
from pathlib import Path

here=Path(__file__).resolve().parent
cases={'scope100':'100k · eight','reach':'100k · reach','scope':'50k · eight','single':'50k · one'}
seeds=[17,42,73]
def table(file,fields,rows):
    with (here/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

def parse(file,clients):
    work,alloc,runs={},{},{}
    for line in (here/file).read_text().splitlines():
        if line.startswith('WORK '):
            _,c,e,s,*values=line.split()
            key=(c,e,int(s))
            assert key not in work
            w=list(map(int,values))
            if len(clients)==5:
                assert len(w)==15
                del w[2]  # separate sole-consumer insertion count
            assert len(w)==14
            slot,chunks,q,jobs,stops,unary,alone,frontier,fork,jsi,changed,one,low,n=w
            assert q+unary+alone+frontier+fork==jobs==jsi
            assert jobs-stops==changed and n==128
            work[key]=w
        if line.startswith('PROBE '):
            c,e,s,d=json.loads(line[6:])
            key=c,e,s
            assert key not in runs and set(d)==set(clients)
            for k,v in d.items():
                assert len(v)==len(clients) and all(len(t)==3 and min(t)>0 for t in v)
            runs[key]=d
        if line.startswith('ALLOC '):
            c,s,d=json.loads(line[6:])
            assert (c,s) not in alloc and all(d[k]>0 for k in clients)
            alloc[c,s]={k:d[k] for k in clients}
    assert len(work)==len(runs)==24
    return work,runs,alloc

def study(runs,clients,filename):
    panels={}
    rows=[]
    for e in ['chrome','native']:
        for c in cases:
            p=panels[c+e]={}
            for k in clients:
                per_seed=[]
                for s in seeds:
                    values=[(*t,t[0]+t[1],sum(t)) for t in runs[c,e,s][k]]
                    per_seed.append([median(v)/1000 for v in zip(*values)])
                totals=[median(v) for v in zip(*per_seed)]
                p[k]=[totals,per_seed]
                rows.append([c,e,k,*totals,*[v[1] for v in per_seed],*[v[2] for v in per_seed]])
    table(filename,'case runtime client open_ms first128_ms next1024_ms session128_ms session1152_ms first128_s17 first128_s42 first128_s73 next1024_s17 next1024_s42 next1024_s73',rows)
    return panels

first=['prior','standing','previous','deferred','peer']
second=['prior','forked','standing','previous','shared','deferred','peer']
w1,r1,_=parse('fanout.log',first)
pilot=study(r1,first,'fanout.csv')
w2,r2,memory=parse('links.log',second)
assert w1==w2 and len(memory)==12
for (c,e,s),work in w2.items():
    if e=='native':
        a=memory[c,s]
        assert a['shared']-a['deferred']==a['forked']-a['standing']==24*work[2]
current=study(r2,second,'links.csv')
table('links-work.csv','case runtime seed slot chunks queued jobs cutoffs unary alone frontier fork jsi_jobs jsi_changes jsi_one_child jsi_min_height stabilizations',
      [[*key,*w] for key,w in w2.items()])
table('allocation.csv','case seed '+' '.join(second),
      [[*key,*[a[k] for k in second]] for key,a in memory.items()])
rows=[]
for e in ('chrome','native'):
    for c,label in cases.items():
        p=current[c+e]
        p['counts']=[w2[c,e,s] for s in seeds]
        p['nativeBytes']=[memory[c,s] for s in seeds]
        def cell(k):
            v=p[k][0]
            return f'{v[2]:.3f}' if e=='native' else f'{v[2]:.1f}'
        rows.append('<tr>'+''.join(f'<td>{t}</td>' for t in [e,label,*map(cell,second)])+'</tr>')
page=here/'index.html'
html=page.read_text()
for tag,body in [('tbody id="fork-rows"','\n'.join(rows)),
                 ('script type="application/json" id="fork-data"',json.dumps(current,separators=(',',':')))]:
    end=tag.split()[0]
    html,n=re.subn('<'+tag+'>.*?</'+end+'>',lambda _: '<'+tag+'>'+body+'</'+end+'>',html,flags=re.S)
    assert n==1
page.write_text(html)
