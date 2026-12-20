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
