from pathlib import Path
import json
for mode in ['True','False']:
 p=json.loads(Path(f'chain1285-cpu-6400-a/cpu-{mode}.json').read_text())
 nodes={n['id']:n for n in p['nodes']}
 parents={i:n['id'] for n in nodes.values() for i in n.get('children',[])}
 print(mode,len(p['samples']))
 for n in sorted(nodes.values(),key=lambda n:-n.get('hitCount',0))[:5]:
  k=n['id'];stack=[]
  while k and len(stack)<10:
   cf=nodes[k]['callFrame'];stack.append(cf['functionName']+'@'+str(cf['lineNumber']+1));k=parents.get(k)
  print(n.get('hitCount'),*stack)
