"""Run with one unzipped job artifact per subdirectory under the given path."""
from pathlib import Path
from statistics import median,mean
import json,sys,math

arms=['monolithic','DefStatics','Adapton','Prefix','Standing','Profile']
runs={}
for file in Path(sys.argv[1]).rglob('rows.jsonl'):
    for line in file.read_text().splitlines():
        r=json.loads(line)
        key=r['name'],r['trial'],r['policy']
        assert key not in runs
        runs[key]=r
cases=sorted(set(k[0] for k in runs))
assert cases==['chain','dot','eval','group'] and len(runs)==108
for c in cases:
    ref=runs[c,0,'monolithic']
    for p in arms:
        for t in range(2 if p=='Profile' else 5):
            r=runs[c,t,p]
            assert r['original']==ref['original'] and len(r['rows'])==18
            for i,(x,y) in enumerate(zip(r['rows'],ref['rows'])):
                assert all(x[k]==y[k] for k in ['sha','diag','kind','keys']),(c,t,p,i)
                assert int(p=='DefStatics') in x['paths']
                assert x['refreshes']==x['early']+x['repeat']+1
                assert 0<=x['evaluated']<=x['requests']
                if p in ('monolithic','DefStatics'): assert x['requests']==0

def summary(cs,p):
    rs=[runs[c,t,p] for c in cs for t in range(2 if p=='Profile' else 5)]
    a=[x for r in rs for x in r['rows']]
    b=[x for x in a if x['kind'] in ('burst','correction')]
    f=b+[x for x in a if x['kind'] in ('edit','branch','new branch')]
    paired=[runs[c,t,'DefStatics'] for c in cs for t in range(2 if p=='Profile' else 5)]
    def total(r):return sum(x['elapsed'] for x in r['rows'])
    def stats(x):return sum(x['checks'])
    v=dict(sessions=len(rs),forward_n=len(f),forward_stats_ms=mean(map(stats,f)),
           forward_elapsed_ms=mean(x['elapsed'] for x in f),forward_last_ms=mean(x['settled'] for x in f),
           mixed_s=mean(map(total,rs))/1000, cpu_s=sum(x['cpu'] for x in a)/1000/len(rs),
           lost=sum(x['lost'] for x in a),heap_mib=median(r['after']['MiB'] for r in rs),
           burst_ms=median(x['elapsed'] for x in b),last_ms=median(x['settled'] for x in b),
           burst_cpu_s=sum(x['cpu'] for x in b)/1000,early=sum(x['early'] for x in b),
           repeats=sum(x['repeat'] for x in b),requests=sum(x['requests'] for x in f),
           runs=sum(x['evaluated'] for x in f),beats_ds=sum(total(r)<total(o) for r,o in zip(rs,paired)),
           mixed_ms_by_trial=[round(total(r),2) for r in rs])
    v['stats_by_trial']=[round(mean(stats(x) for x in r['rows'] if x['kind'] in ('burst','correction','edit','branch','new branch')),4) for r in rs]
    if p=='Profile':
        entry,lookup,finish,analysis=[mean(x['parts'][i] for x in f) for i in range(4)]
        v.update(traversal=entry,memo=lookup-analysis,analysis=analysis,finish=finish,
                 other=mean(map(stats,f))-entry-lookup-finish)
    return {k:round(x,4) if type(x)==float else x for k,x in v.items()}
groups={c:[c] for c in cases}
groups['examples']=[c for c in cases if c!='chain']
print(json.dumps({label:{p:summary(cs,p) for p in arms} for label,cs in groups.items() if cs},indent=2))