"""Use full, paired sessions only. Record incomplete jobs separately."""
from pathlib import Path
import sys,json
from statistics import mean,median
early='--standing' in sys.argv
arms=['DefStatics','Combined','Prefix','Standing'] if early else ['DefStatics','Adapton','Combined']
out={}
for p in sorted(Path(sys.argv[1]).rglob("rows.jsonl")):
    rows=[json.loads(s) for s in p.read_text().splitlines()]
    name=p.parent.name.split('-')[1]
    if len(rows)!=len(arms)**2:
        out[name]=dict(completed=len(rows))
        continue
    ref=rows[0]
    assert {(r['policy'],r['trial']) for r in rows}=={(a,i) for a in arms for i in range(len(arms))}
    for r in rows:
        assert r['name']==name and r['original']==ref['original'] and len(r['rows'])==10
        for x,y in zip(r['rows'],ref['rows']):
            assert all(x[k]==y[k] for k in ['kind','sha','diag','keys'])
            assert int(r['policy']=='DefStatics') in x['paths']
    d=out[name]=dict(chars=ref['chars'])
    for a in arms:
        runs=[r for r in rows if r['policy']==a]
        v=d[a]=dict(heap=median(r['after']['MiB'] for r in runs))
        for site in ['first','last','last undo','last redo','first undo','first redo']:
            xs=[x for r in runs for x in r['rows'] if x['kind']==site]
            v[site]=dict(n=len(xs),stats=round(mean(sum(x['checks']) for x in xs),3),
                         latency=round(mean(x['settled'] for x in xs),3),
                         cpu=round(mean(x['cpu'] for x in xs),3))
print(json.dumps(out,indent=1))