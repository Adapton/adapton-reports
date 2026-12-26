"""Check all five routes and regenerate the Report 036 observer tables."""
from pathlib import Path
from statistics import median
import json
import csv

here=Path(__file__).resolve().parent
cases={'scope100':'100k · eight','reach':'100k · Reach','scope':'50k · eight','single':'50k · one'}
routes=['peer','prior','local','priorpanel','direct']
seeds=[17,42,73]
raw, counters, sums = {},{},{}
for line in (here/'observer-cost.log').read_text().splitlines():
    tag,data = line.split(' ',1)
    c,r,s,*fields=json.loads(data)
    if tag=='OBS':
        p,total,counts=fields
        assert sums.setdefault((c,s,p),total)==total and total>0
        assert (c,r,s,p) not in counters
        counters[c,r,s,p]=counts
    else:
        assert tag=='PATH'
        i,k,p,a,b,d,e=fields
        assert min(a,b,d,e)>0
        key=c,r,s,p,k,i
        assert key not in raw
        raw[key]=[a,b,d,e,a+b,a+b+d,a+b+d+e]
assert len(raw)==1200 and len(counters)==48
def csvout(name,header,data):
    with (here/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(data)

data=[]
work=[]
records={}
tables={}
for rt,title in [('chrome','Chrome'),('native','Native')]:
    for case,label in cases.items():
        for p in ('33','9'):
            for s in seeds:
                counts=counters[case,rt,s,p]
                assert counts==counters[case,'chrome',s,p]
                for old,new in [('oldcount','newcount'),('oldpanel','newpanel')]:
                    x,y=counts[old],counts[new]
                    assert x[:2]==y[:2]==counts['peer'][:2]
                    assert x[:3]==y[:3] and x[4:9]==y[4:9]
                    assert x[11]==y[11]==x[5]==counts['peer'][2]==3072
                    assert x[9]==x[0] and x[10]==3072 and y[9]==y[10]==0
                    assert x[3]-y[3]==3072
                    if rt=='chrome':
                        for k in (old,new):
                            work.append([case,s,p,k,*counts[k],*counts['peer']])
            for k in routes:
                medians=[]
                for s in seeds:
                    runs=[raw[case,rt,s,p,k,i] for i in range(5)]
                    medians.append([median(v) for v in zip(*runs)])
                t=[median(v) for v in zip(*medians)]
                records[rt,case,p,k]=t
                data.append([case,rt,p,k,*[u/1000 for u in t],
                             *[v[i]/1000 for i in (2,3) for v in medians]])
            for block in (2,3):
                times=[records[rt,case,p,k][block] for k in routes]
                def cell(v):
                    d=100*(v/times[0]-1)
                    flag=' <b>over</b>' if 100*v>105*times[0] else ''
                    return f'<td>{v/1000:.3f}<br>{d:+.1f}%{flag}</td>'
                cells=''.join(cell(x) for x in times[1:])
                tables.setdefault((rt,block),[]).append(f'<tr><th>{label} · {p}</th><td>{times[0]/1000:.3f}</td>{cells}</tr>')

csvout('observer-cost.csv','case runtime period route open_ms first128_ms next1024_ms last2048_ms session128_ms session1152_ms session3200_ms next1024_s17 next1024_s42 next1024_s73 last2048_s17 last2048_s42 last2048_s73',data)
csvout('observer-work.csv','case seed period route jobs changed queued region_checks editor_checks batches observer_reads panel_reads signals equality_callbacks reversals drains jsi_jobs jsi_changed jsi_batches',work)
def table(rows):
    return ('<div class="scroll"><table class="numbers"><thead><tr><th>Program · period</th><th>JSI</th><th>Observer before</th><th>Observer now</th><th>Panel before</th><th>Panel now</th></tr></thead><tbody>\n'
            +'\n'.join(rows)+'\n</tbody></table></div>')
out=[]
for rt,title,block in [('chrome','Chrome',2),('chrome','Chrome',3),('native','Native',2),('native','Native',3)]:
    rows=tables[rt,block]
    for k in routes[1:]:
        gaps=[100*(records[rt,c,p,k][block]/records[rt,c,p,'peer'][block]-1) for c in cases for p in ('33','9')]
        print(rt,block,k,sum(v<=5.00000001 for v in gaps),*(round(v,1) for v in gaps))
    if rt=='chrome' and block==2:
        out.append(table(rows))
    else:
        interval='edits 129–1,152' if block==2 else 'edits 1,153–3,200'
        out.append(f'<details><summary>{title} · {interval}</summary>'+table(rows)+'</details>')
path=here/'index.html'
s=path.read_text()
a=s.index('<!-- observer-start -->')+len('<!-- observer-start -->')
b=s.index('<!-- observer-end -->',a)
path.write_text(s[:a]+'\n'+'\n'.join(out)+'\n'+s[b:])
