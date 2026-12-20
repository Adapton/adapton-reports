"""OCaml 5.3, PORT=adapton-ml/src (2c62f8f766c1a0fae20022a06c857676d2e9dc0f).
Run from reports/027. Only the temporary copies of the drivers are instrumented."""
import os,shutil,json,re,subprocess,tempfile
from pathlib import Path as P
port=P(os.environ['PORT']).resolve()
work=tempfile.TemporaryDirectory()
d=P(work.name)
def read(path):return P('../'+path).read_text()
def write(path,s):(d/path).write_text(s)
def build(body,extra='',sort=False,hull=False):
 for f in d.glob('*.ml'):f.unlink()
 for mod in 'adapton engine symbol history siphash proj list list_tree level_tree counters loop hash_trie random'.split():
  shutil.copy(port/(mod+'.ml'),d)
 write('observe.ml',read('023/observe.ml').replace('assert (!e.stack=[]);','assert (!e.stack=[]); Printf.eprintf "STOP %d\\n" (Stdlib.List.length (history()).events);'))
 if extra:write('index.ml',extra)
 if sort:
  patch=read('025/sweep.sh').split("<<'PATCH'\n")[1].split('\nPATCH')[0]
  subprocess.run(['python3','-c',patch],cwd=d,check=True)
 if hull:
  s=(d/'proj.ml').read_text().replace('and step =','and step =\n  | EqInt of int').replace('| Field i | Index','| EqInt i -> Some(Obj.repr(same (Obj.repr i) v))\n  | Field i | Index').replace('| Field i -> "."','| EqInt i -> "=" ^ string_of_int i\n         | Field i -> "."')
  write('proj.ml',s)
 write('main.ml',body)
 subprocess.run('ocamlopt -o capture $(ocamldep -sort *.ml)',shell=True,check=True,cwd=d)
def run(name,args,**meta):
 for f in ['values.txt','layout.txt']:write(f,'')
 r=subprocess.run(['./capture',*args.split()],cwd=d,text=True,capture_output=True)
 if r.returncode:raise ValueError(r.stderr[-500:])
 h=json.loads(r.stdout)
 stops=[int(x)for x in re.findall('STOP (\\d+)',r.stderr)]
 assert len(stops)==3 and stops[-1]==len(h['events']),(name,stops,len(h['events']))
 changes=[x.split()for x in (d/'values.txt').read_text().splitlines()]
 assert len(changes)==2
 layout=(d/'layout.txt').read_text()
 log=re.sub('STOP [0-9]+\n','',r.stderr)
 if name.startswith('quad'):
  meta['points']=[list(map(int,x.split()[1:3]))+[int(x.endswith('true'))]for x in layout.splitlines()[-meta['size']:]]
  log='\n'.join(layout.splitlines()[:-meta['size']])
 if name.startswith(('general','bespoke')):
  meta['program']=[list(map(int,l.split()))[1:] for l in log.splitlines() if not l.startswith('EDIT')]
  meta['root']=next(e['edge']['target'][0]for e in h['edges'] if e['edge']['source'][0]=='Here' and e['edge']['action']['type']=='force')
  meta['point']=int(re.search(r'EDIT (\d+)',log)[1])
 if name=='sort':
  meta['edit']=list(map(int,log.splitlines()[0].split()[1:]))
 if name=='hull':
  answers=log.split('answer\n')[1:]
  meta['orders']=[]
  for i,a in enumerate(answers):
   ids=[int(x) for l in a.splitlines() if l.startswith('leaf ')for x in l.split()[2:]]
   assert ids[0]==ids[-1]==0 and sorted(ids[:-1])==[p for p in range(128)if i!=1 or p!=6]
   meta['orders'].append(ids)
  log=''
  links={}
  for n in h['nodes']:
   k=n['nodeId'][0]
   if k.startswith('gap-'):links[k]=re.findall('"(.*?)"',n['node']['value'])
   if k.startswith('input-'):links[k]=[','.join(re.findall(r'\d+',n['node']['value']))]
  meta['links']=[]
  for a in answers:
   it=iter(a.splitlines());tree=dict(links)
   def walk():
    parts=next(it).split()
    while parts[0] not in ('leaf','fork'):parts=next(it).split()
    if parts[0]=='leaf':return parts[1]+'-oelement'
    k=parts[1]+'-obinary';tree[k]=[walk(),walk()];return k
   walk();meta['links'].append(tree)
 if '@\n' in log:meta['links']=[dict((xs[0],xs[1:])for xs in map(str.split,b.splitlines())if xs)for b in log.split('@\n')[1:]]
 nodes={r['nodeId'][0]:r['node']['type']=='thunk' for r in h['nodes']}
 edges={r['edgeId']:[r['edge']['source'][0],r['edge']['target'][0],r['edge']['action']['type'],r['edge']['action'].get('projection','')]for r in h['edges']}
 active=set()
 def step(e):
  if e['type']=='addEdge':active.add(e['edgeId'])
  if e['type']=='removeEdge':active.discard(e['edgeId'])
 for e in h['events'][:stops[0]]:step(e)
 checkpoints=[]
 for stop in stops:
  t=h['events'][stop-1]['metaTime']
  latest={x['nodeId'][0]:x['node'] for x in h['nodes'] if x['metaTime']<=t}
  sites=set();stack=[meta['root']];ids=[]
  while stack:
   key=stack.pop()
   if key in sites:continue
   sites.add(key)
   for i in latest[key].get('trace',[]):
    src,dst,*_=edges[i]
    assert src==key
    ids.append(i);stack.append(dst)
  checkpoints.append(ids)
 data=dict(meta,checkpoints=checkpoints,nodes=nodes,edges=edges,initial=sorted(active),changes=changes,movies=[])
 for a,b in zip(stops,stops[1:]):
  events=h['events'][a:b]
  data['movies'].append([[e['type'],e.get('edgeId')or e.get('nodeId',[''])[0],e['metaTime'],e.get('outcome','')]for e in events])
 P(name+'.json').write_text(json.dumps(data,separators=(',',':')))
 print(name,len(nodes),len(edges),stops)
q=read('024/points/index.ml').replace('   let p=path^string_of_int j in\n   memo','   match l.(j),r.(j) with Bucket(_, [||]),t|t,Bucket(_, [||])->t|_->\n   let p=path^string_of_int j in\n   memo')
q=q.replace('(* Outer construction',read('024/points/fuse.ml')+'\n(* Outer construction')
build('let signals=ref 0 and readers=ref 0 and checks=ref 0\n'+read('024/points/driver.ml').split('let ()=if trace')[0]+'let ()=trial (int_of_string Sys.argv.(3)) 2 12345 1 true',q)
for n in [24,128]:
 for point in [13,23,1]:run('quad%d-%d'%(n,point),f'trace {point} {n}',size=n,point=point,root='index')
rev=read('022/study/reverse.ml').split('let ()=')[0]
rev=rev[:rev.index(' let rng=')]+' let positions=[|6|] in\n'+rev[rev.index(' set_mode Timing'):]
log='let log t l r = let s c=Symbol.to_string(cell_name c)in Printf.eprintf "%s %s %s\\n"(s t)(s l)(s r)in Printf.eprintf "@\\n";\n'
build(rev.replace('set_mode Timing','set_mode History').replace('e=0 to 128','e=0 to 2').replace('ask();times','ask();Observe.capture();times').replace('let rec check t=',log+'let rec check t=').replace('T.Binary{left;right;_}->','T.Binary{left;right;_}->log t left right;')+'let ()=trial "check" 128 2 12345 1 true;print_endline(History.to_json(history()))')
run('reverse','',root='output')
s=read('025/sweep.sh').split("<<'DRIVER'\n")[1].split('let fresh raw')[0]
s=s.replace('T.Binary b->walk b.left;walk b.right','T.Binary b->log t b.left b.right;walk b.left;walk b.right')
build(s.replace('let pos=ref 0',log+'let pos=ref 0').replace('T.Binary{left;right;_}->walk left;walk right','T.Binary{left;right;_}->log t left right;walk left;walk right').replace('walk (Option.get(Option.get(peek_thunk out)))','let rec inputLinks t=match Option.get(peek t)with T.Binary{left;right;_}->log t left right;inputLinks left;inputLinks right|_->()in inputLinks tree;walk (Option.get(Option.get(peek_thunk out)))')+'''
let ()=
 set_mode History;
 let raw=Array.map(fun(i,x)->Symbol.nat i,x)(Random.generate_random_input 12345 n)in
 let edit,ask,inspect=build "direct" raw k in
 let p=Option.get(Array.find_index(fun(s,_)->LT.boundary k s && snd raw.(0)<>0)raw)in
 let old=snd raw.(p)in
 Printf.eprintf "EDIT %d %d\\n" p old;
 for i=0 to 2 do
  if i>0 then(let v=if i=1 then 20000 else old in edit p v;raw.(p)<-fst raw.(p),v);
  ask();Observe.capture();
  let expected=Array.copy raw in Array.stable_sort(fun (_,u)(_,v)->Int.compare u v)expected;
  ignore(inspect expected)
 done;print_endline(History.to_json(history()))
''',sort=True)
run('sort','history anchor 12345 head 1 2 128',root='OutTree')
single=read('021/study/scaling/single.ml').split('type task')[0]
expanded=read('023/expanded.ml').replace('snapshot (force root) []','snapshot (force root) [];Observe.capture()')
build('''
open Engine
open Level_tree
module L=Stdlib.List
let n=128
let names=Array.init n Symbol.nat
let height_level=2
let boundary i=chunk_boundary names.(i) 2
let changes=[|6|]
let nil ()=None
let get_eq c i=get_at c [Proj.EqInt i]
let points=
 let angles=Array.init n(fun i->2.*.Float.pi*.float i/.float n)in
 let rng=Stdlib.Random.State.make [|12345|]in
 for i=n-2 downto 2 do
  let j=1+Stdlib.Random.State.int rng i in
  let tmp=angles.(i)in angles.(i)<-angles.(j);angles.(j)<-tmp
 done;
 let a=Array.map(fun t->cos t,sin t)angles in
 let f=open_out "layout.txt"in
 Array.iter(fun(x,y)->Printf.fprintf f "%.9f %.9f\\n"x y)a;close_out f;a
let turn a b i=
 let x,y=points.(a) and u,v=points.(b) and p,q=points.(i)in
 (u-.x)*.(q-.y)-.(v-.y)*.(p-.x)
''' +single+read('023/output.ml')+expanded,hull=True)
run('hull','',root='demand')
p=P('hull.json')
data=json.loads(p.read_text())
data['points']=[list(map(float,l.split())) for l in (d/'layout.txt').read_text().splitlines()]
p.write_text(json.dumps(data,separators=(',',':')))
scope=read('026/multi.ml').replace('Array.make 129','Array.make 3').replace('else Timing','else History').replace('if mode="check" then verify omit (inspect());','Observe.capture();verify omit (inspect());')
scope=scope.split(' if mode="time" then')[0]+'''
 Array.iteri(fun i (key,op)->Printf.eprintf "%d %d %d\\n" i key op)program;
 print_endline(History.to_json(history()))'''
scope=scope[:scope.index('let incremental')]+P('tree.ml').read_text()+scope[scope.index('let fresh'):]
scope=scope.replace('print_endline(History.to_json(history()))','Printf.eprintf "EDIT %d\\n" edits.(0);print_endline(History.to_json(history()))')
build('let signals=ref 0\n'+scope)
for client in ['general','bespoke']:run(client,'history 128 2 17 '+client+' 8')
small=scope[:scope.index('let program=')]+"""let program=Array.map(fun op->0,op)[|1;0;1;0;0;2;0;1;0|]
"""+scope[scope.index('let sym i='):]
small=small[:small.index('let candidates=')]+'let edits=[|2|]\n'+small[small.index('let work='):]
small=small.replace('Symbol.text("x"^string_of_int i)','Symbol.text "x"')
build('let signals=ref 0\n'+small)
for client in ['general','bespoke']:run(client+'9','history 9 0 17 '+client+' 1')
