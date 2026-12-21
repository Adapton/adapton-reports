"""Run from reports/026 with PORT set to the adapton-ml source directory."""
import os,shutil,tempfile,json,subprocess
from pathlib import Path as P
src=P(os.environ['PORT']).resolve()
out=P("replays")
out.mkdir(exist_ok=True)
# L3, L6 and L8 exercise same-type shadowing, eliminating an error and creating one.
# Later pairs sample those roles at increasing distances in the larger documents.
def capture(dim):
 body=P("scope.ml").read_text().replace("if movie then [|1;0;1;0;0;2;0;1;0|]", "if movie then Array.init n(fun i -> [|1;0;1;0;0;2;0;1;0|].(i mod 9))")
 body=body.replace("if movie then [|2|]",'if movie then Array.map (fun x->int_of_string x - 1) (Array.of_list(String.split_on_char \'\\x2c\' Sys.argv.(6)))')
 if dim==3:
  body=body[:body.index('let incremental')]+P('../027/tree.ml').read_text()+body[body.index('let fresh'):]
 body=body.replace('assert(!e.stack=[]);','assert(!e.stack=[]);Observe.capture();')
 with tempfile.TemporaryDirectory() as tmp:
  d=P(tmp)
  for module in 'adapton engine symbol siphash history proj level_tree list list_tree hash_trie loop random counters'.split():
   shutil.copy(src/(module+'.ml'),d)
  (d/'observe.ml').write_text(P('../023/observe.ml').read_text())
  (d/'main.ml').write_text('let signals=ref 0\n'+body)
  subprocess.run('ocamlopt -o replay $(ocamldep -sort *.ml)',cwd=d,shell=True,check=True)
  for n in (9,18,36,72):
   edits=[3,6,8]+[x for x in (15,26,33,48,71) if x<=n]
   for client in ['general','bespoke']:
    (d/'values.txt').write_text('')
    r=subprocess.run(['./replay','history',str(n),'0','17',client,','.join(map(str,edits))],cwd=d,capture_output=True,text=True)
    if r.returncode:raise ValueError(r.stderr[-500:])
    h=json.loads(r.stdout)
    frames=[list(map(int,x.split())) for x in r.stderr.splitlines()]
    stops=[x[0]for x in frames]
    changes=[r.split() for r in (d/'values.txt').read_text().splitlines()]
    assert len(stops)==2*len(edits)+1 and stops[-1]==len(h['events']) and len(changes)==2*len(edits)
    assert all(f[1:]==frames[0][1:] for f in frames[::2])
    edges={x['edgeId']:[x['edge']['source'][0],x['edge']['target'][0],x['edge']['action']['type'],x['edge']['action'].get('projection','')] for x in h['edges']}
    root=next(b for a,b,t,_ in edges.values() if a=='Here' and t=='force')
    nodes={x['nodeId'][0]:x['node']['type']=='thunk' for x in h['nodes']}
    checkpoints=[]
    for stop in stops:
     t=h['events'][stop-1]['metaTime']
     latest={x['nodeId'][0]:x['node'] for x in h['nodes'] if x['metaTime']<=t}
     seen=set();stack=[root];ids=[]
     while stack:
      key=stack.pop()
      if key in seen:continue
      seen.add(key)
      for i in latest[key].get('trace',[]):
       a,b,*_=edges[i]
       assert a==key
       ids.append(i);stack.append(b)
     checkpoints.append(ids)
    movies=[]
    for a,b in zip(stops,stops[1:]):
     events=h['events'][a:b]
     movies.append([[e['type'],e.get('edgeId') or e.get('nodeId',[''])[0],e['metaTime'],e.get('outcome','')]for e in events])
    data=dict(edits=edits,frames=frames,program=[[0,i]for i in [1,0,1,0,0,2,0,1,0]*(n//9)],root=root,edges=edges,nodes=nodes,changes=changes,checkpoints=checkpoints,movies=movies)
    f=out/f'{dim}d-{client}-{n}.json'
    f.write_text(json.dumps(data,separators=(',',':'))+'\n')
    print(f,len(nodes),f.stat().st_size)
for dim in (2,3):capture(dim)
