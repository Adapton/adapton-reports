import json,csv
from statistics import median
from pathlib import Path
runs=json.loads(Path('runs.json').read_text())
g={}
for n,w,s,j,i,kind,candidates,other,vanished,leaf in csv.reader(open('pivots.csv')):
 k=n+'-'+w
 r=runs[k][int(s)-12345]
 assert r['ids'][int(j)//2]==int(i)
 for idx in [int(j)-1,int(j)]:
  v=r['work'][idx]
  assert v[-1]==int(leaf)
  g.setdefault((k,kind),[]).append((v[-2],v[4],s,idx+1,i))
with open('pivot-summary.csv','w')as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow(['trial','event','pairs','median_entries','max_entries','max_reruns','seed_at_max_entries','edit_at_max_entries','id_at_max_entries'])
 for (k,c),rows in sorted(g.items()):
  top=max(rows,key=lambda r:r[0])
  out.writerow([k,c,len(rows)//2,median(z[0]for z in rows),top[0],max(z[1] for z in rows),*top[2:]])
