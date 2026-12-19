from collections import defaultdict
from statistics import median
import csv
with open('unique.csv','w') as fp:
 out=csv.writer(fp,lineterminator='\n')
 out.writerow('seed edit tile distance first fresh_pops executed prefix interior suffix changed_blocks after_change first_suffix fresh_us adapton_us'.split())
 for seed in range(12345,12348):
  spans=defaultdict(list)
  for line in open(f'paths/{seed}.trace'):
   e,u,j,t,n,x,y,p=map(int,line.split(','))
   spans[e].append((t==e,n,j,p,u))
  data=list(csv.reader(open(f'paths/{seed}.csv')))
  hist=[]
  for e,r in spans.items():
   block=[x for x in data if int(x[5])==e]
   def stat(a):
    rows=[x for x in block if x[3]==a]
    return int(rows[0][7]),median(float(x[6]) for x in rows[1:])
   f,ft=stat('BF')
   c,ct=stat('BC')
   assert f==sum(z[1] for z in r) and c==sum(z[1] for z in r if z[0])
   first=next((i for i,z in enumerate(r) if z[0]),len(r))
   last=max((i for i,z in enumerate(r) if z[0]),default=len(r)-1)
   changed=[i for i,z in enumerate(r) if not z[3]]
   prefix=sum(z[1] for z in r[:first])
   suffix=sum(z[1] for z in r[last+1:])
   interior=f-c-prefix-suffix
   after=sum(z[1] for z in r[min(changed)+1:] if not z[0] and z[3]) if changed else 0
   row=[seed,e,r[0][4],*block[0][-2:],f,c,prefix,interior,suffix,len(changed),after,r[last+1][2] if suffix else '',ft,ct]
   out.writerow(row)
   if e:hist.append(row)
  print(seed,[sum(x[i]>0 for x in hist) for i in [6,8,9,10,11]],sum(x[4]!=y[4] for x,y in zip(hist,hist[1:])),hist[-1][-2:],max(hist,key=lambda r:r[9]))
