"""Generate explorer measurements. Times in microseconds, counts summed over seeds."""
import csv,json
from pathlib import Path
from statistics import median
from collections import defaultdict
runs=defaultdict(dict)
curves=defaultdict(dict)
for dest,files in [(runs,['runs.csv']),(curves,['times.csv'] if Path('times.csv').exists() else ['times-'+a+'.csv' for a in ['small','jump','extreme']])]:
 for file in files:
  for s,n,w,k,r,a,*row in csv.reader(open(file)):
   d=dest[n+'-'+w+'-'+k]
   key=int(s),int(r),a
   assert key not in d
   d[key]=list(map(int,row))
assert len(runs)==len(curves)==18
seeds=range(12345,12348)
out={}
for key,d in sorted(runs.items()):
 c=curves[key]
 assert len(d)==54 and len(c)==45
 assert all(len(v)==129 and v==sorted(v) for v in c.values())
 assert all(r==0 or not any(v[2:8]) for (_,r,a),v in d.items())
 entry=out[key]={'chunks':d[12345,0,'exact'][-2:]}
 for a in ['fresh','exact','test']:
  entry[a]=[median(median(c[s,r,a][i] for r in range(1,6)) for s in seeds) for i in range(129)]
  entry[a+'Counts']=[sum(d[s,0,a][i] for s in seeds) for i in range(2,8)]
 print(key,entry['chunks'],*[str(entry[a][0])+'/'+str(entry[a][-1]) for a in ['fresh','exact','test']],entry['exactCounts'][:3],entry['testCounts'][:3])
Path('data.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
