"""Run with python3 summarize.py <unpacked run directory>. One subdirectory per job."""
from pathlib import Path
import sys,json,statistics
from statistics import median as med
import math
from collections import Counter

def burst(a): return a['kind'] in ('burst','correction')
def forward(a):return burst(a) or a['kind'] in ('edit','branch','new branch')
def full(a):return True
def items(p,cs):return [index[c,t,p]['rows'] for c in cs for t in range(trials)]
def vec(p,cs,fn=full,k='elapsed'):
 return [sum(a[k] for a in rows if fn(a)) for rows in items(p,cs)]
def details(p,cs):
 a=[r for rs in items(p,cs) for r in rs]
 b=list(filter(burst,a))
 def q(l):return sorted(l)[math.ceil(.95*len(l))-1]
 gaps=[]
 for r in b:
  ts=[e['t'] for e in r['events'] if e['name']=='key']
  gaps.extend(y-x for x,y in zip(ts,ts[1:]))
 return dict(n=len(b),gap=med(gaps),frame=med([v for r in b for v in r['frames']]),delay=med([d[1] for r in b for d in r['delays']] or [0]),edit=med([r['settled'] for r in a if r['kind']=='edit']),whole=med([r['elapsed'] for r in b]),last=med([r['settled'] for r in b]),p95=q([r['settled'] for r in b]),early=sum(r['early'] for r in b),extra=sum(r['repeat'] for r in b),checks=sum(len(r['checks']) for r in b),checker=sum(sum(r['checks']) for r in b)/1000,bcpu=sum(vec(p,cs,burst,'cpu'))/1000,bt=sum(vec(p,cs,burst))/1000,ft=sum(vec(p,cs,forward))/1000,fcpu=sum(vec(p,cs,forward,'cpu'))/1000,wall=sum(vec(p,cs))/1000,cpu=sum(vec(p,cs,full,'cpu'))/1000,lost=sum(r['lost'] for r in a),blost=sum(r['lost'] for r in b),wins=sum(x<y for x,y in zip(vec(p,cs),vec(('dev' if 'dev' in policies else 'monolithic'),cs))),bwins=sum(x<y for x,y in zip(vec(p,cs,burst),vec(('dev' if 'dev' in policies else 'monolithic'),cs,burst))))
def report(cs,fields=None):
 for p in policies:
  d=details(p,cs)
  print(p,' '.join(f'{k}={round(v,2)}' for k,v in d.items() if fields is None or k in fields.split()))

records=[]
for path in sorted(Path(sys.argv[1]).rglob('rows.jsonl')):
 records.extend(json.loads(line) for line in path.read_text().splitlines())
policies=sorted(set(r['policy'] for r in records))
trials=4 if 'DefStatics' in policies or 'dev-adaptive' in policies else 3
index={((r['name'],r['gap']),r['trial'],r['policy']):r for r in records}
assert len(index)==len(records)>0
cases=sorted(set(k[0] for k in index))
for c in cases:
 for i in range(trials):
  group=[index[c,i,p] for p in policies]
  assert len({r['original'] for r in group})==1
  assert all(len(r['rows'])==18 for r in group)
  for actions in zip(*(r['rows'] for r in group)):
   assert all(all(a[k]==actions[0][k] for k in ('kind','keys','sha','diag')) for a in actions),(c,i,actions[0]['kind'])
   for p,a in zip(policies,actions):
    assert a['early']+a['repeat']+1==a['refreshes']
    if 'DefStatics' in policies: assert int(p=='DefStatics') in a['paths']
    else: assert all(85<=d[1]<=225 if p.endswith('adaptive') else d[1]==225 for d in a['delays'])
def collect(cs):
 out={}
 for p in policies:
  rows=[index[c,i,p] for c in cs for i in range(trials)]
  d=details(p,cs)
  d['heap']=med([r['after']['MiB'] for r in rows])
  d['requests']=sum(a['requests'] for r in rows for a in r['rows'] if forward(a))
  d['evals']=sum(a['evaluated'] for r in rows for a in r['rows'] if forward(a))
  d['history']=med([a['settled'] for r in rows for a in r['rows'] if 'undo' in a['kind'] or 'redo' in a['kind']])
  out[p]={k:round(v,4) for k,v in d.items()}
 return out
print(json.dumps({'all':collect(cases),'speeds':{g:collect([c for c in cases if c[1]==g]) for g in sorted(set(c[1] for c in cases))},'cases':{f'{n}-{g}':collect([(n,g)]) for n,g in cases},'sizes':{r['name']:r['chars'] for r in records}},indent=1))

