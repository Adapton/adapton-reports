import csv,json
from statistics import median
from collections import defaultdict
from pathlib import Path
base=Path(__file__).parent
for test in ['guard','fusion']:
 def rows(s):return list(csv.reader((base/(test+'-'+s+'.csv')).open()))
 t=defaultdict(list)
 for mode in ['cold','time']:
  for v,n,k,s,r,_,*vals in rows(mode):
   assert len(vals)==(1 if mode=='cold' else 129)
   t[k,v,s,mode].append(int(vals[-1])/1000)
 c=defaultdict(list)
 for v,n,k,s,i,id,*nums in rows('count'):c[k,v,s].append(list(map(int,nums)))
 for k in map(str,range(5,11)):
  for v in ['base','guard']:
   def avg(f):return median(f(str(s)) for s in range(12345,12348))
   def ms(mode):return round(avg(lambda s:median(t[k,v,s,mode])),3)
   assert all(len(c[k,v,str(s)])==129 for s in range(12345,12348))
   print(test,k,v,ms('cold'),[avg(lambda s:c[k,v,s][0][j])for j in [4,5,6]],ms('time')if int(k)>=7 else '-', [avg(lambda s:sum(a[j] for a in c[k,v,s][1:]))for j in [0,3,4,6]])
for stem in ['split-','guard-13-','guard-1-','fusion-13-']:
 d=json.loads((base/(stem+'history.json')).read_text())
 times=[v['metaTime'] for v in d['events'] if v['type']=='addNode' and v['nodeId'][0].endswith('-items')][-2:]+[1e9]
 for t in times:
  ns={v['nodeId'][0]:v['node'] for v in d['nodes'] if v['metaTime']<t}
  es={v['edgeId']:v['edge'] for v in d['edges'] if v['metaTime']<t}
  live=set()
  def visit(k):
   if k in live:return
   live.add(k)
   for id in ns[k].get('trace',[]):visit(es[id]['target'][0])
  visit('index')
  print(stem,len(live),sum('-join(' in k for k in live),'3-join(J20)' in live,sum('J22' in k for k in live))
times=defaultdict(list)
for mode,expected in [('cold',18),('time',6)]:
 for variant,n,k,s,rep,_,*curve in csv.reader((base/f'matched-{mode}.csv').open()):
  assert len(curve)==(1 if mode=='cold' else 129)
  times[mode,variant,int(k),s].append(int(curve[-1])/1000)
counts=defaultdict(list)
for stem in ['guard','fusion']:
 for variant,n,k,s,step,p,*vals in csv.reader((base/f'{stem}-count.csv').open()):
  if stem=='fusion' and variant=='base':
   assert list(map(int,vals))==counts['guard',int(k),s][int(step)]
  else:counts[variant if stem=='guard' else 'fused',int(k),s].append(list(map(int,vals)))
for k in range(5,11):
 for v in ('base','guard','fused'):
  def stat(f):return median(f(str(s)) for s in range(12345,12348))
  def cost(mode):
   def seed(s):
    a=times[mode,v,k,s]
    assert len(a)==(18 if mode=='cold' else 6)
    return median(a)
   return round(stat(seed),3)
  print('matched',k,v,cost('cold'),cost('time')if k>=7 else '-',stat(lambda s:counts[v,k,s][0][4]),stat(lambda s:counts[v,k,s][0][5]),stat(lambda s:sum(x[3]for x in counts[v,k,s][1:])))
