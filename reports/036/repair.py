"""Render the fixed-graph ablations from tools/standing/probe.py output."""
from pathlib import Path
import csv
import json
import re
from statistics import median

here = Path(__file__).resolve().parent
seeds = (17, 42, 73)
cases = {'scope100':'100k · eight','reach':'100k · reach','scope':'50k · eight','single':'50k · one'}
labels = {'scan':'Scan · Export','standing':'Index · Export','direct':'Scan · Local',
          'local':'Index · Local','peer':'JSI'}
metrics = ['open','first128','next1024','session128','session1152']
work, samples = {}, {}
for line in (here/'repair.log').read_text().splitlines():
    if line.startswith('WORK '):
        _,c,e,s,*values = line.split()
        key = c,e,int(s)
        assert key not in work and len(values)==17
        work[key]=list(map(int,values))
    if line.startswith('PROBE '):
        c,e,s,runs = json.loads(line[6:])
        key = c,e,s
        assert key not in samples and set(runs)==set(labels)
        assert all(len(rows)==5 and all(len(row)==3 and min(row)>0 for row in rows)
                   for rows in runs.values())
        samples[key]=runs
assert len(work)==len(samples)==24
def phases(t):
    return [*t,t[0]+t[1],sum(t)]

def row(cells):
    return '<tr>'+''.join(f'<td>{v}</td>' for v in cells)+'</tr>'

summary,counts = [],[]
panels={}
for c,name in cases.items():
    for e in ['chrome','native']:
        panel=panels[c+e]={}
        for s in seeds:
            w=work[c,e,s]
            assert w==work[c,'native',s]
            assert w[4]==w[12] and w[4]-w[5]==w[13]
            assert w[3]==w[4] and w[6]-w[7]==w[11] and w[8]==w[9]==w[-1]==128
            counts.append([c,e,s,*w])
        for k,label in labels.items():
            values=[]
            for s in seeds:
                runs=samples[c,e,s][k]
                values.append([median(xs)/1000 for xs in zip(*map(phases,runs))])
            totals=[median(xs) for xs in zip(*values)]
            panel[k]=[label,totals,values]
            summary.append([c,e,k,*totals,*[v[1] for v in values],*[v[2] for v in values]])
        panel['work']=[work[c,e,s] for s in seeds]
def output(file,header,rows):
    with (here/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
output('repair.csv','case runtime client '+' '.join(x+'_ms' for x in metrics)+
       ' first128_s17 first128_s42 first128_s73 next1024_s17 next1024_s42 next1024_s73',summary)
output('work.csv','case runtime seed first_omitted_slot chunks attempts queued jobs cutoffs scans empty writes reads mask_tests occupied peer_recomputed peer_changed peer_direct_one_child peer_direct_height stabilizations',counts)
rows=[]
for e in ['chrome','native']:
    for c,name in cases.items():
        d=panels[c+e]
        def fmt(k):
            v=d[k][1]
            return f'{v[1]:.3f} / {v[2]/8:.3f}'
        rows.append(row([e,name,*[fmt(k) for k in labels]]))
def named_export():
    runs={}
    for line in (here/'exports.log').read_text().splitlines():
        if line.startswith('WORK '):
            _,c,e,s,*values=line.split()
            assert list(map(int,values))==work[c,e,int(s)]
        if line.startswith('PROBE '):
            c,e,s,t=json.loads(line[6:])
            assert (c,e,s) not in runs
            assert set(t)=={'standing','local','deferred','periodic','peer'}
            assert all(len(v)==5 and all(len(a)==3 and min(a)>0 for a in v) for v in t.values())
            runs[c,e,s]=t
    assert len(runs)==24
    export_rows,records=[],[]
    for e in ['chrome','native']:
        for c,label in cases.items():
            cells=[e,label]
            for k in ['standing','local','deferred','periodic','peer']:
                med=[[median(xs)/1000 for xs in zip(*map(phases,runs[c,e,s][k]))] for s in seeds]
                values=[median(xs) for xs in zip(*med)]
                records.append([c,e,k,*values,*[v[1] for v in med],*[v[2] for v in med]])
                cells.append(f'{values[1]:.3f} / {values[2]/8:.3f}')
            export_rows.append(row(cells))
    output('exports.csv','case runtime client '+' '.join(x+'_ms' for x in metrics)+
           ' first128_s17 first128_s42 first128_s73 next1024_s17 next1024_s42 next1024_s73',records)
    return '\n'.join(export_rows)

html=(here/'index.html').read_text()
for tag,body in [('tbody id="export-rows"',named_export()),('tbody id="repair-rows"','\n'.join(rows)),
                 ('script type="application/json" id="repair-data"',json.dumps(panels,separators=(',',':')))]:
    html,n=re.subn('<'+tag+'>.*?</'+tag.split()[0]+'>',lambda _: '<'+tag+'>'+body+'</'+tag.split()[0]+'>',html,flags=re.S)
    assert n==1
(here/'index.html').write_text(html)
