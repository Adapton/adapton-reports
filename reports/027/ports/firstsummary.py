"""After defertrial.py summarize paired timings and separate counter and verification passes."""
from defertrial import dest as out,n,seeds,clients,Path,json
from prefixsummary import metrics,median

def read(mode,k,lang):
 return [json.loads((out/f'{mode}-{k}-{lang}-{s}.json').read_text())for s in seeds]
def columns(data,stat):
 return list(map(stat,zip(*data)))
rows=[]
for k in [8,9,10]:
 for lang in ['rs','ml']:
  raw=read('time',k,lang)
  counts=read('count',k,lang)
  if lang=='rs':rs=counts
  else:assert rs==counts
  for client in clients[1:]:
   r=metrics(raw,client,'plain')
   blocks=[v[client] for v in counts]
   assert all(len(x)==129 for x in blocks)
   start=columns([x[0]for x in blocks],median)
   edits=sum([x[1:]for x in blocks],[])
   maxima=columns(edits,max)
   r.update(lang=lang,n=n,k=k,d=0,client=client,peaks=maxima[:6],maxima=maxima,
            peakWork=max((v[5],s,i) for s,b in zip(seeds,blocks) for i,v in enumerate(b[1:],1)),p50=columns(edits,median),p99=columns(edits,lambda xs: sorted(xs)[-9]),startupCounts=start)
   a,b=r['a'],r['b']
   print(k,lang,client,round(a[0]/1e6,2),round(a[0]/b[0],2),r['cross'],r['seeds'],round(r['perEdit'],2),round(b[-1]/a[-1],2),maxima,flush=True)
   rows.append(r)
for r in rows:
 lengths=read('check',r['k'],r['lang'])
 assert lengths==read('check',r['k'],'rs')
 r.update(initial=[v[0] for v in lengths],lengths=[min(map(min,lengths)),max(map(max,lengths))])
Path('first.json').write_text(json.dumps(rows,separators=(',',':')))
