"""Summarize HAZ17 logs in the schedules artifact. Pass the unzipped directory."""
from pathlib import Path
from statistics import median as med
import sys,json,re
index={}
for f in Path(sys.argv[1]).glob('*.log17'):
 for line in f.read_text().splitlines():
  m=re.search(r'HAZ17 (\w+) (\d+) ([\w-]+) (\d+) (\d+) ([\d.]+) (\d+)',line)
  if not m:continue
  shape,n,arm,rep,step,ms,count=m.groups()
  key=(shape,arm,int(rep),int(step))
  assert key not in index and n=='400'
  index[key]=(float(ms),int(count))
out={}
for shape in ['small','large','chain']:
 arms=['DefStatics','ordinary-K0B1','standing-K0B1','ordinary-direct','standing-direct']
 out[shape]={}
 for arm in arms:
  traces=[[index[shape,arm,i,j] for j in range(13)] for i in range(1,9)]
  def stat(lo,hi,stride=1):return round(med([sum(v for v,n in trace[lo:hi:stride]) for trace in traces]),4)
  out[shape][arm]={'setup':stat(0,1),'repair':stat(1,13),'forward':stat(1,13,2),'restore':stat(2,13,2),'total':stat(0,13),'analyses':med([sum(n for _,n in t[1:]) for t in traces]),'raw_ms':[[x for x,_ in t] for t in traces]}
  if arm.startswith('standing'):
   peer=arm.replace('standing','ordinary')
   assert all(index[shape,arm,i,j][1]==index[shape,peer,i,j][1] for i in range(1,9) for j in range(13))
   for name,start in [('repairWins',1),('totalWins',0)]:
    out[shape][arm][name]=sum(sum(v for v,n in t[start:])<sum(index[shape,peer,i,j][0] for j in range(start,13)) for i,t in enumerate(traces,1))
print(json.dumps(out,indent=1))
