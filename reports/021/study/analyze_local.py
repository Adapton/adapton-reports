import csv,json,itertools
from statistics import median
from pathlib import Path
def read(name):
 with open(name+'.csv') as f:
  for w,s,k,m,*x in csv.reader(f):yield (w,int(s),int(k),m),list(map(int,x))
runs=[dict(read('local-'+str(i))) for i in (1,2,3)]
checked=dict(read('local-check'))
work=list(csv.reader(open('work.csv')))
assert len(checked)==36 and len(work)==4608
for r in runs:assert len(r)==72
out={}
for name in ['gaussian','disk','circle']:
 out[name]={}
 for k in [5,7,9,11]:
  d={}
  for mode in ['time','static']:
   seeds=[]
   for seed in range(12345,12348):
    assert (name,seed,k,'check') in checked
    trials=[]
    for r in runs:
     a=r[name,seed,k,mode][3:]
     assert len(a)==129
     trials.append(list(itertools.accumulate(a))+[sum(a[1::2]),sum(a[2::2])])
    seeds.append(list(map(median,zip(*trials))))
   d[mode]=list(map(median,zip(*seeds)))
  rows=[list(map(int,x[3:]))for x in work if x[0]==name and int(x[2])==k]
  assert len(rows)==384
  d['max']=list(map(max,zip(*rows)))
  d['med']=list(map(median,zip(*rows)))
  out[name][k]=d
  a,b=d['time'],d['static']
  print(name,k,a[0],a[128:],b[0],b[128],*[round(b[i]/a[i],2)for i in [8,32,128]],d['max'][7:10],d['max'][-2:])
Path('local.json').write_text(json.dumps(out,separators=(',',':')))
