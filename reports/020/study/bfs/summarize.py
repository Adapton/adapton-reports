from pathlib import Path
from collections import defaultdict
from statistics import median
import csv
d=Path(__file__).resolve().parent
groups=defaultdict(dict)
for r in csv.DictReader(open(d/'measurements.csv')):
    config=tuple(r[k] for k in ('mode','cap','level','depth'))
    assert r['n']=='877'
    groups[config][int(r['rep']),int(r['step'])]=r
a=list(csv.DictReader(open(d/'decisions.csv')))
assert len(a)==877
pops=sum(int(r['edited_pops']) for r in a)
whole=sum(int(r['edited_pops']) for r in a if r['read']=='True')
assert (pops,whole)==(52147,48507)
with open(d/'summary.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('mode cap level depth initial_ms edit_ms undo_ms edit_MB pops edit_paths edit_nodes edit_edges edit_reads'.split())
    for config,g in groups.items():
        assert len(g)==12
        def med(key,step,div=1):
            return round(median(float(g[i,step][key]) for i in (1,2,3))/div,3)
        row=g[0,1]
        if config[0] not in ('fresh','whole'):
            assert int(g[0,0]['pops'])==sum(int(r['pops']) for r in a)
        work={'fresh':pops,'whole':whole}.get(config[0],int(row['pops']))
        w.writerow([*config,*[med('ms',s) for s in range(3)],med('bytes',1,1e6),work,*[row[x] for x in ('paths','nodes','edges','gets')]])
if (d/'repeated.csv').exists():
    runs=defaultdict(lambda:defaultdict(list))
    for r in csv.DictReader(open(d/'repeated.csv')):
        if int(r['rep']):
            runs[r['mode']][int(r['rep'])].append(float(r['ms']))
    with open(d/'cumulative.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['edits',*runs])
        for series in runs.values():
            assert len(series)==3 and all(len(rr)==21 for rr in series.values())
        for i in range(21):
            w.writerow([i,*[round(median(sum(rr[:i+1]) for rr in series.values()),3) for series in runs.values()]])
