"""Offline illustration for Report 023. No runtime access. Input is the archived history."""
import json,csv
from pathlib import Path
from collections import defaultdict
h=json.loads(Path('history.json').read_text())
root='demand'
slots={};lanes=defaultdict(list)
def role(name):
 if name=='Here':return 0
 if name=='demand':return 1
 for i,suffix in enumerate(['-orec2','-orec1','-more','-omit','-oelement','-obinary'],2):
  if name.endswith(suffix):return i
 if name in ('head','end'):return 4
 raise ValueError(name)
def slot(name,kind):
 if name not in slots:
  r=role(name)
  slots[name]=dict(label=name,type=kind,role=r,versions=[])
  lanes[r].append(name)
slot('Here','caller')
for row in h['nodes']:
 key=row['nodeId'];name=key[0]
 slot(name,'orb' if row['node']['type']=='thunk' else 'box')
 if key not in slots[name]['versions']:slots[name]['versions'].append(key)
assert root in slots
points=[[int(i),int(x),int(y)]for i,x,y in csv.reader(open('points.csv'))]
# Coordinates are in original input units. Only the camera normalizes them.
z=[20,16,12,8,4,-4,-8,-12]
unit=10**12
for name,item in slots.items():
 r=item['role']
 if name in ('Here','demand','end'):
  x,y={'Here':(0,0),'demand':(0,0),'end':(-14*unit,0)}[name]
 else:
  i=0 if name=='head' else int(name.split('-')[0])
  _,x,y=points[i]
  item['anchor']=i
  if '-close' in name:x-=2*unit # offset the second occurrence of point zero
 item['position']=[x,y,z[r]*unit]
edges={}
for record in h['edges']:
 e=record['edge'];a=e['action']['type']
 triple=[e['source'][0],e['target'][0],'force' if a=='forceBegin' else a]
 assert edges.setdefault(record['edgeId'],triple)==triple
 assert all(x in slots for x in triple[:2])
assert len(h['events'])==400
assert [edges[e['edgeId']][:2] for e in h['events'][189:195]]==[['17-more','3-omit'],['16-orec1','17-more'],['3-orec1','16-orec1'],['12-orec2','3-orec1'],['demand','12-orec2'],['Here','demand']]
edits={str(j):next(x["node"]["value"]for x in h["nodes"]if x["nodeId"]==e["nodeId"]) for j,e in enumerate(h["events"])if e["type"]=="addNode"and e["nodeId"][0].endswith("-omit")}
# The fixture has one name space. Follow all recorded actions except Here.
live={};snapshots={}
for j,e in enumerate(h['events']):
 if e['type']=='addEdge':live[e['edgeId']]=edges[e['edgeId']]
 if e['type']=='removeEdge':live.pop(e['edgeId'],None)
 if j in (185,292,399):
  reachable=set();stack=[root]
  while stack:
   v=stack.pop()
   if v in reachable:continue
   reachable.add(v)
   stack.extend(b for a,b,k in live.values() if a==v)
  ids=[k for k,(a,b,t) in live.items() if a in reachable]
  snapshots[j]=dict(sites=sorted(reachable),edges=ids)
assert len(snapshots[185]['sites'])==40 and len(snapshots[185]['edges'])==74
scene=dict(snapshots=snapshots,points=points,edits=edits,root=root,objects=list(slots.values()),actions=edges,events=h['events'])
Path('objects.json').write_text(json.dumps(scene,ensure_ascii=False,separators=(',',':'))+'\n')

# The history truncates large value displays and does not expose private Cons
# records. Use the instrumented run only when its history agrees byte-for-byte.
answers=Path('output.txt').read_text().split('answer\n')[1:]
assert len(answers)==3
outputs={}
for frame,answer in zip((185,292,399),answers):
 chunks=[];steps=[];pending=[];tree=[];packed=[]
 for line in answer.splitlines():
  kind,name,*values=line.split()
  values=list(map(int,values))
  if kind=='reserve':
   if name=='-1':
    producer=str(values[0])
    if producer=='0':producer='0-close' if packed else '0'
    packed.append(producer)
    steps.extend([*p,producer] for p in pending);pending=[]
   else:pending.append([int(name),*values])
  elif kind=='chunk':chunks.append([name,values])
  else:tree.append([kind,name,values])
 def parse():
  kind,name,v=tree.pop(0)
  assert name+('-obinary' if kind=='fork' else '-oelement') in snapshots[frame]['sites']
  if kind=='leaf':return name,[[name,v]]
  assert kind=='fork'
  left,a=parse();right,b=parse()
  assert b[0][0]==name
  return [name,v[0],left,right],a+b
 t,leaves=parse()
 assert leaves==chunks and not tree and not pending
 ids=[p for _,xs in chunks for p in xs]
 assert ids[0]==ids[-1]==0 and sorted(ids[:-1])==[i for i in range(24)if frame!=292 or i!=6]
 assert len({p for _,p,_,_ in steps})==len(steps)
 if frame==185:
  assert packed==[k for k,_ in chunks] and sorted(p for _,p,_,_ in steps)==list(range(1,23))
 else:assert packed==['17']
 for a,p,b,k in steps:
  assert ids.index(a)<ids.index(p)<(ids.index(b)if b else len(ids)-1)
  assert ('head'if k=='0'else k+'-more')in snapshots[frame]['sites']
 outputs[frame]=dict(chunks=chunks,tree=t,reservations=steps,packed=packed)
assert outputs[185]['chunks']==outputs[399]['chunks']
Path('output.json').write_text(json.dumps(outputs,separators=(',',':'))+'\n')
