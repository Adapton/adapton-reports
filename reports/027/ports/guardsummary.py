"""Run after guardtrial.py time count check."""
from guardtrial import out,n,seeds,ranks,clients,Path,json
from prefixsummary import metrics,median
def read(mode):
 return [json.loads((out/f'{mode}-{k}-{lang}-{s}-{p}.json').read_text())for s in seeds]
rows=[]
for k in (8,9,10):
 for p in ranks:
  for lang in ['rs','ml']:
   raw=read('time')
   counts=read('count')
   if lang=='rs':rs=counts
   else:assert rs==counts,(k,p)
   for c in clients[1:]:
    r=metrics(raw,c,'fresh')
    groups=[v[c]for v in counts]
    assert all(len(g)==129 for g in groups)
    edits=sum([g[1:]for g in groups],[])
    peak=list(map(max,zip(*edits)))
    r.update(lang=lang,n=n,d=p,k=k,client=c,short=0,peaks=peak[:6],maxima=peak,
     p50=list(map(median,zip(*edits))),p99=[sorted(v)[-9]for v in zip(*edits)],
     start=list(map(median,zip(*(g[0]for g in groups)))),
     worst=max((v[5],s,i)for s,g in zip(seeds,groups)for i,v in enumerate(g[1:],1)),
     fallback=sum(v[8] for v in edits) if c=='filter' else 0)
    rows.append(r)
    a,b=r['a'],r['b']
    print(k,p,lang,c,round(a[0]/b[0],2),r['cross'],round(r['perEdit'],2),round(b[-1]/a[-1],2),peak,r['fallback'])
for r in rows:
 k,p,lang=r['k'],r['d'],r['lang']
 checks=read('check')
 lang='rs'
 assert checks==read('check')
 sizes=[x[-1]for g in checks for x in g]
 assert len(sizes)==903 and min(sizes)>=n*p//100
 r.update(initial=[g[0][-1]for g in checks],lengths=[min(sizes),max(sizes)])
Path('guard.json').write_text(json.dumps(rows,separators=(',',':')))
