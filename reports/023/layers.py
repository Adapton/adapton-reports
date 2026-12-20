"""Extract completed checkpoints of the fine-grained CEAL-style teaching run."""
import json,re
from pathlib import Path
h=json.loads(Path('expanded.json').read_text())
reference=json.loads(Path('output.json').read_text())
scenes={}
for j,k in [(656,185),(815,292),(980,399)]:
 tm=h['events'][j]['metaTime']
 nodes={x['nodeId'][0]:x for x in h['nodes']if x['metaTime']<=tm}
 edges={x['edgeId']:x['edge']for x in h['edges']if x['metaTime']<=tm}
 actions=[];stack=['demand'];sites={}
 while stack:
  v=stack.pop()
  if v in sites:continue
  node=nodes[v]
  sites[v]=[node['node']['type'],node['nodeId'][2]]
  for i in node['node'].get('trace',[]):
   e=edges[i]
   if v==e['source'][0]:
    target=e['target'][0]
    actions.append([v,target,e['action']['type'],i]);stack.append(target)
 def value(v):return nodes[v]['node']['value']
 def refs(v):return re.findall('"([^"]+)"',value(v))
 children={v:refs(v)for v in sites if v.startswith('gap-')}
 members={v:list(map(int,re.findall('[0-9]+',value(v))))for v in sites if v.startswith('input-')}
 assert sorted(sum(members.values(),[]))==list(range(1,23))
 order=[];v='cons-0'
 while v:
  assert v in sites and v not in order;order.append(v)
  tail=refs(v)[-1];assert tail in sites,(v,tail)
  v=next(iter(refs(tail)),None)
 ref=reference[str(k)]
 assert order==['cons-'+str(i)for _,xs in ref['chunks']for i in xs][:-1]+['cons-close']
 calls={v:[]for v in sites if v.startswith('solve')}
 pivots={}
 for a,b,t,i in actions:
  if a in calls and t=='put':
   if b in calls:
    assert any(x==a and y==b and z=='force' for x,y,z,_ in actions),(k,a,b,[r for r in actions if r[:2]==[a,b]])
    calls[a].append(b)
   if b.startswith('cons-') and a!='solve':pivots[a]=int(b[5:])
 assert all(len(k)in(0,2)for k in calls.values())
 assert sorted(pivots.values())==sorted(int(o[5:])for o in order[1:-1]if o!='cons-23')
 reservations=[[seg,pivots[seg],i] for seg,target,t,i in sorted(actions,key=lambda row:int(row[3]))
               if seg in pivots and t=='put' and target.startswith('cons-')]
 if k==185:assert [r[1] for r in reservations]==[r[1] for r in ref['reservations']]
 # expanded.sh compares full outer snapshots before deriving the display.
 def confirm(t):
  if isinstance(t,str):v=t+'-oelement'
  else:
   v=t[0]+'-obinary'
   left,right=confirm(t[2]),confirm(t[3])
   assert str(t[1])in value(v)
   assert left in sites and right in sites
  return v
 confirm(ref['tree'])
 scenes[k]=dict(reservations=reservations,event=j+1,time=tm,sites=sites,actions=actions,children=children,members=members,order=order,calls=calls,pivots=pivots)
Path('layers.json').write_text(json.dumps(scenes,separators=(',',':'))+'\n')
