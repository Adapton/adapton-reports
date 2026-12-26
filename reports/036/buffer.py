"""Compare the region buffer with bucket queues and JSI."""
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
            assert len(w)==17
            slot,chunks,q,jobs,stops,unary,alone,frontier,fork,peak,spills,shifts,jsi,changed,one,low,n=w
            capacity=4 if len(clients)==5 else 16
            assert (peak>capacity)==(spills>0) and 0<peak<=q and 0<=spills<=128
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

main=['forked','prior','standing','shared','previous','deferred','peer']
sizes=['small','medium','deferred','large','peer']
work,runs,memory=parse('buffer.log',main)
swork,sruns,smemory=parse('sizes.log',sizes)
assert len(memory)==len(smemory)==12
for key,w in work.items():
    sw=swork[key]
    assert sw[:10]==w[:10] and sw[12:]==w[12:]
    assert w==work[key[0],'native',key[2]] and sw==swork[key[0],'native',key[2]]
current=study(runs,main,'buffer.csv')
sweep=study(sruns,sizes,'sizes.csv')
table('buffer-work.csv','case runtime seed slot chunks queued jobs cutoffs unary alone frontier fork peak spills16 shifts16 jsi_jobs jsi_changes jsi_one_child jsi_min_height stabilizations spills4 shifts4',
      [[*key,*w,*swork[key][10:12]] for key,w in work.items()])
for name,d,clients in [('buffer',memory,main),('sizes',smemory,sizes)]:
    table(name+'-allocation.csv','case seed '+' '.join(clients),
          [[*key,*[a[k] for k in clients]] for key,a in d.items()])
rows=[]
caps=[]
for e in ('chrome','native'):
    for c,label in cases.items():
        p=current[c+e]
        p['counts']=[work[c,e,s]+swork[c,e,s][10:12] for s in seeds]
        p['nativeBytes']=[memory[c,s] for s in seeds]
        p['sizes']=sweep[c+e]
        for dest,model,keys in [(rows,p,main),(caps,p['sizes'],sizes)]:
            cells=[e,label]
            for k in keys:
                v=model[k][0]
                cells.append(f'{v[2]:.3f}' if e=='native' else f'{v[2]:.1f}')
            dest.append('<tr>'+''.join(f'<td>{t}</td>' for t in cells)+'</tr>')
page=here/'index.html'
html=page.read_text()
for tag,body in [('tbody id="buf-rows"','\n'.join(rows)),
                 ('tbody id="size-rows"','\n'.join(caps)),
                 ('script type="application/json" id="buf-data"',json.dumps(current,separators=(',',':')))]:
    end=tag.split()[0]
    html,n=re.subn('<'+tag+'>.*?</'+end+'>',lambda _: '<'+tag+'>'+body+'</'+end+'>',html,flags=re.S)
    assert n==1
page.write_text(html)
