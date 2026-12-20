#!/usr/bin/env bash
# PORT=/absolute/path/to/adapton-ml/src bash sweep.sh
# Revision 2c62f8f766c1a0fae20022a06c857676d2e9dc0f, OCaml 5.3.0, Python 3.11+.
# Use smoke as the first argument to test just one configuration.
set -eu
d=$(mktemp -d)
echo "Run directory $d"
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
cd "$d"
compile(){ ocamlopt -o bench $(ocamldep -sort *.ml); }
cat >handles.ml <<'DRIVER'
open Adapton
module T=Level_tree
module LT=List_tree
module R=Stdlib.Random.State
let k=int_of_string Sys.argv.(6) and n=int_of_string Sys.argv.(7)
let policy=Sys.argv.(2)
let balanced=Stdlib.List.mem policy ["anchor";"balance";"both";"sticky3";"sticky8"]
let output s=match policy with
 |"split"|"both" ->Symbol.tag s "stream"
 |"sticky3"|"sticky8"->let lim=if policy="sticky3" then 12 else 17 in
   let rec lower i t=if Symbol.whole_level t<lim then t else lower (i+1)(Symbol.call s (Symbol.nat i))in lower 1 s
 |_->s
type leaf = {base:int LT.chunk; updates:(int * int) list}
(* One immutable patch per replacement. Only leaf evaluation materializes it. *)
let materialize (head,b,nil,le) =
 let a=match b.updates with
 | []->b.base
 | edits->
    let a=Array.copy b.base in
    Stdlib.List.iter(fun (j,x)->a.(j)<-fst a.(j),x)(Stdlib.List.rev edits);
    Counters.add "copied" (Array.length a);
    Counters.add "patches" (Stdlib.List.length edits);a in
 let a=if (policy="anchor" || policy="pin") && a!=b.base && LT.boundary k head && snd a.(0)<>snd b.base.(0) then (
   (* The cut stays with the initial key. Only its live item moves. *)
   let rec below i=let u=Symbol.call head (Symbol.nat i)in
    if LT.boundary k u then below(i+1)else u in
   a.(0)<-below 1,snd a.(0);
   Array.append [|head,lnot(snd b.base.(0))|] a)
  else a in
 T.leaf_sort (head,a,nil,le)
let sort_leaf (_,le) head b =
 memo (Symbol.call (Symbol.text "chunkSort") head) materialize (head,b,thunk_at LT.nil_name,le)
let key x=if x<0 then lnot x else x
let le=if policy="anchor" || policy="pin" then (fun x y->key x<=key y) else (fun (x:int)y->x<=y)
let sort (k,t) = within_space (Symbol.text "outputTree")(fun()->
 T.chunk_stream_tree (LT.reduce_env (get t) (k,le) None sort_leaf LT.sort_binary))
let build variant raw k =
 let n=Array.length raw in
 let sym i=fst raw.(i) in
 let heads=Dynarray.create() in
 Array.iteri(fun i (s,_)->if i=0 || LT.boundary k s then Dynarray.add_last heads i)raw;
 let m=Dynarray.length heads in
 let at i=if i=m then n else Dynarray.get heads i in
 let direct=variant<>"walk" in
 let slots=Array.make (if direct then n else 0) None in
 let rec input lo hi=
  if hi=lo+1 then(
   let p=at lo in
   let base=Array.sub raw p (at hi-p)in
   if policy<>"original" && policy<>"balance" && policy<>"anchor" && policy<>"pin" then Array.iteri(fun j (s,v)->base.(j)<-(output s,v))base;
   let t=cell (LT.leaf_name(sym p)) (T.Element(sym p,{base;updates=[]})) in
   if direct then Array.iteri(fun j _->slots.(p+j)<-Some(t,j))base;t)
  else(
   let margin=if balanced then max 1 ((hi-lo)/3) else 1 in
   let mid=ref(lo+margin)in
   for i=lo+margin+1 to hi-margin do let d=Symbol.level(sym(at i))-Symbol.level(sym(at !mid))in if d>0 || (balanced && d=0) then mid:=i done;
   let symbol=sym(at !mid)in
   let left=input lo !mid in let right=input !mid hi in
   cell (LT.binary_name symbol) (T.Binary{symbol;level=Symbol.level symbol;left;right})) in
 let tree=input 0 m in
 ignore(LT.make_nil());
 let out=thunk (Symbol.text "OutTree") sort (k,tree)in
 let locate p=
  if direct then Option.get slots.(p)else
  let rec go lo t=match Option.get(peek t)with
  | T.Binary b->let i=(match b.symbol.kind with Symbol.Nat x->x-1|_->assert false) in
    if p<i then go lo b.left else go i b.right
  | T.Element _->t,p-lo
  | _->assert false in go 0 tree in
 let submit p x=
  let t,j=locate p in match Option.get(peek t)with
  | T.Element(s,b)->
    let next=if variant="copy" then(
     let base=Array.copy b.base in base.(j)<-fst base.(j),x;
     Counters.add "copied" (Array.length base);{base;updates=[]})
     else {b with updates=(j,x)::b.updates} in
    put t (T.Element(s,next))
  | _->assert false in
 let inspect expected =
  let pos=ref 0 and largest=ref 0 and buckets=ref 0 in
  let rec walk t=match Option.get(peek t)with
  | T.Binary b->walk b.left;walk b.right
  | T.Element(_,a)->
    incr buckets;largest:=max !largest (Array.length a);
    Array.iteri(fun j (v,s)->
     let es,ev=expected.(!pos) in assert(ev=v && Symbol.equal (output es) s);
     if policy<>"anchor" && policy<>"pin" && m>1 && !pos>0 then assert((j=0)=LT.boundary k s);
     incr pos)a
  | _->assert false in
  walk (Option.get(Option.get(peek_thunk out)));assert(!pos=n);
  m,Array.fold_left max 0 (Array.init m(fun i->at(i+1)-at i)),!buckets,!largest in
 submit,(fun()->ignore(force out)),inspect
let fresh raw =
 let values=Array.map snd raw in
 (fun p x->values.(p)<-x),
 (fun()->let a=Array.copy values in Array.stable_sort Int.compare a;ignore(Sys.opaque_identity a)),
 (fun _->assert false)
let mode=Sys.argv.(1) and seed=int_of_string Sys.argv.(3) and schedule=Sys.argv.(4)

let raw=Array.map(fun(i,x)->Symbol.nat i,x)(Random.generate_random_input seed n)
let edits=
 if schedule="random" then (
  let rng=R.make[|seed|]and ids=Array.init n Fun.id in
  Array.init 128(fun i->let j=i+R.int rng(n-i)in let p=ids.(j)in ids.(j)<-ids.(i);p,R.int rng(137*n)))
 else Array.of_list(Stdlib.List.filter_map(fun(p,(s,x))->
  let t=if schedule="stream"then Symbol.tag s "stream" else s in
  if LT.boundary k t then Some(p,if x<n*137/2 then n*137-1 else 0)else None)
  (Array.to_list(Array.mapi(fun i item->i,item)raw)))
let run rep=
 let trace=mode="history" and count=mode="count" and check=mode="check"in
 let len=if trace then 142 else Array.length edits in
 let a=Array.copy raw and ts=Array.make(len+1)0. in
 set_mode(if trace then History else if count then Performance else Timing);Gc.full_major();
 let start=Sys.time()in
 let edit,ask,inspect=if policy="fresh"then fresh raw else build "direct" raw k in
 for i=0 to len do
  if count || trace then (reset_stats();signals:=0;readers:=0;checks:=0;if count then Counters.clear());
  let p,x=if i=0 then -1,-1 else edits.(i-1)in
  if trace && i=142 then(
   Printf.printf "begin,%d,%d\n" !e.meta (Counters.get "chunkMerged");
   Printf.eprintf "before %d key %d level %d\n" !e.meta (snd raw.(p))(Symbol.whole_level(fst raw.(p)));
   e.contents.h_events<-[];e.contents.h_nodes<-[];e.contents.h_edges<-[]);
  if i>0 then edit p x;
  ask();ts.(i)<-1e6*.(Sys.time()-.start);
  if count || (trace && i=142) then(
   let s=stats()in
   Printf.printf "%s,%s,%d,%d,%d,%d" policy schedule seed i p x;
   Stdlib.List.iter (Printf.printf ",%d")[!signals;!readers;!checks;s.reevaluations;s.misses;s.puts;s.forces;Counters.get "copied";Counters.get "patches";Counters.get "chunkElements";Counters.get "chunkMerged"];print_newline());
  if check then(
   if i>0 then a.(p)<-fst a.(p),x;
   let expected=Array.copy a in Array.stable_sort(fun (_,u)(_,v)->Int.compare u v)expected;
   let m,w,b,h=inspect expected in
   if i=0 then Printf.printf "%d,%d,%d,%d\n" m w b h);
  if trace && (i=141||i=142) then (let rec walk t=match Option.get(peek t)with T.Binary b->walk b.left;walk b.right|T.Element(s,a)->Printf.printf "bucket,%d,%s,%d\n" i (Symbol.to_string s)(Array.length a)|_->assert false in walk(Option.get(Option.get(peek_thunk(thunk_at(Symbol.text "OutTree"))))));
  if trace then(
   assert(!e.stack=[]);
   if i=142 then (
    Printf.printf "end,%d,%d\n" !e.meta (Counters.get "chunkMerged");
    let f=open_out (policy^".json") in output_string f (History.to_json(history()));close_out f)
   else (e.contents.h_events<-[];e.contents.h_nodes<-[];e.contents.h_edges<-[]))
 done;
 if mode="time"then(Printf.printf "%s,%s,%d,%d" policy schedule seed rep;Array.iter(Printf.printf ",%.0f")ts;print_newline())
let ()=run (if Array.length Sys.argv>5 then int_of_string Sys.argv.(5)else 1)
DRIVER
python3 - <<'PATCH'
from pathlib import Path
p=Path('level_tree.ml')
s=p.read_text()
assert 'let out_leaf symbol chunk = cell' in s
p.write_text(s.replace('let out_leaf symbol chunk = cell',"""let out_leaf symbol chunk =
 let chunk=if Sys.argv.(2)="anchor" || Sys.argv.(2)="pin" then (
   let start=if fst chunk.(0)<0 then 1 else 0 in
   let live=Array.sub chunk start (Array.length chunk-start)in
   Array.iteri(fun i (v,s)-> match s.Symbol.kind with
   | Symbol.Call(original,_)->live.(i)<-v,original
   | _->())live;live)
 else chunk in
 cell"""))
PATCH
cp engine.ml base
sed -i -e '/^let set_signaled/i let signals=ref 0 and readers=ref 0 and checks=ref 0' \
 -e '/x.signaled <- b;/i\    if b then incr signals;' \
 -e '/^let signal (target/,/^let [^s]/s/if not edge.signaled then begin/incr readers; if not edge.signaled then begin/' \
 -e '/^and repair (s/,/let holds =/s/let holds =/let ()=incr checks in let holds =/' "$d/engine.ml"
compile
cp "$d/bench" "$d/instrumented"
cp "$d/base" "$d/engine.ml"
echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$d/engine.ml"
echo >> "$d/counters.ml"
echo 'let add _ _ = () let inc _ = ()' >>"$d/counters.ml"
compile
python3 - <<'VERIFY'
from pathlib import Path
p=Path('handles.ml')
s=p.read_text().replace(' let start=Sys.time()in',''' let expected=Array.copy a in
 Array.stable_sort(fun (_,u)(_,v)->Int.compare u v) expected;
 let start=Sys.time()in''').replace('''   if i>0 then a.(p)<-fst a.(p),x;
   let expected=Array.copy a in Array.stable_sort(fun (_,u)(_,v)->Int.compare u v)expected;''','''   if i>0 then(
    let sym=fst a.(p) in
    let index (s,_) = match s.Symbol.kind with Symbol.Nat q->q-1|_->assert false in
    let rec rank key lo hi=
     if hi<=lo then lo else let j=(lo+hi)/2 in let v=snd expected.(j)in
     if v<key || v=key && index expected.(j)<p then rank key(j+1)hi else rank key lo j in
    let old=rank (snd a.(p)) 0 n and dest=rank x 0 n in
    assert(index expected.(old)=p);
    let dest=if dest>old then dest-1 else dest in
    if dest>old then Array.blit expected (old+1) expected old (dest-old)
    else Array.blit expected dest expected (dest+1)(old-dest);
    expected.(dest)<-sym,x;a.(p)<-sym,x);
   if i=len || i=1 || i=2 then(
     let refsort=Array.copy a in Array.stable_sort(fun (_,u)(_,v)->Int.compare u v)refsort;
     assert(refsort=expected));''')
Path('verify.ml').write_text(s)
VERIFY
ocamlopt -o verify $(ocamldep -sort $(printf '%s\n' *.ml |grep -v '^handles.ml$'))
if [ "${1:-}" = smoke ]; then
 ./bench time anchor 12345 random 1 9 10000 >/dev/null
 ./instrumented count anchor 12346 input 1 9 100000 |sed -n '143p'
 ./verify check anchor 12345 random 1 9 10000
 exit
fi
python3 - time count check <<'RUN'
import random,subprocess as sp,concurrent.futures as cf,sys,pathlib,time
def run(a):
 n,k,v,s,seed,mode,rep=a
 f=pathlib.Path(f'{mode}/{n}-{k}-{v}-{s}-{seed}-{rep}')
 if f.exists():return
 r=sp.run(['./instrumented' if mode=='count' else './verify' if mode=='check' else './bench',mode,v,str(seed),s,str(rep),str(k),str(n)],capture_output=True)
 r.check_returncode()
 f.write_bytes(r.stdout)
def jobs(n,seed,mode):
 g=random.Random(n+seed)
 for rep in range(1,5 if mode=='time' else 2):
  t=[(k,v,s)for k in range(4 if n==10000 else 6,13)for v in ['original','anchor'] for s in (['random'] if mode=='time' else ['random','input'])]
  if mode=='time':t.append((9,'fresh','random'))
  g.shuffle(t)
  for k,v,s in t:yield (n,k,v,s,seed,mode,rep)
def timed(seed):
 for n in [10000,50000,100000]:
  for a in jobs(n,seed,'time'):run(a)
  print(n,seed,time.time(),flush=True)
for mode in sys.argv[1:]:
 pathlib.Path(mode).mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(3 if mode=='time' else 6) as p:
  if mode=='time':list(p.map(timed,range(12345,12348)))
  else:list(p.map(run,[a for n in [100000,50000,10000] for seed in range(12345,12348) for a in jobs(n,seed,mode)]))
RUN
python3 - <<'ANALYZE'
import csv,json,math,statistics as st
from pathlib import Path
def file(m,n,k,v,s,seed,i=1):return Path(f'{m}/{n}-{k}-{v}-{s}-{seed}-{i}')
def med(rows):return [st.median(a) for a in zip(*rows,strict=True)]
def curves(n,k,v,s):
 r=[]
 for i in range(1,5):
  line=file('time',n,k,v,'random',s,i).read_text().strip().split(',')
  assert line[:4]==[v,'random',str(s),str(i)]
  a=list(map(int,line[4:]));assert len(a)==129 and a==sorted(a)
  r.append(a)
 return med(r)
def leads(a,b):
 return [next((i for i in range(129)if a[i]<b[i]),None),next((i+1 if i<128 else None for i in reversed(range(129))if a[i]>=b[i]),0)]
def desc(rows):
 for j in range(4,15):
  ys=sorted(x[j] for x in rows)
  yield [st.median(ys),ys[math.ceil(.95*len(ys))-1],max(ys),*max(rows,key=lambda x:x[j])[:3]]
out=[]; samples={};seeds=range(12345,12348)
for n in (10000,50000,100000):
 if not all(file('time',n,9,'fresh','random',seed,4).exists() for seed in seeds):continue
 fresh=[curves(n,9,'fresh',seed)for seed in seeds]
 for k in range(4 if n==10000 else 6,13):
  for v in ('original','anchor'):
   if not all(file('time',n,k,v,'random',seed,4).exists()for seed in seeds):continue
   inc=[curves(n,k,v,seed)for seed in seeds]
   a,b=med(inc),med(fresh)
   d=dict(n=n,k=k,variant=v,inc=a,fresh=b,lead=leads(a,b),seed=[leads(x,y)[1] for x,y in zip(inc,fresh)],startup=a[0]/b[0],speed=[b[i]/a[i]for i in [8,32,128]])
   for sched,kind in [('random','stats'),('input','heads')]:
    rows=[];shape=[]
    for seed in seeds:
     f=file('count',n,k,v,sched,seed)
     if not f.exists():break
     z=[list(map(int,r[3:]))for r in csv.reader(f.open())]
     assert all(r[0]==i for i,r in enumerate(z)) and len({r[1]for r in z})==len(z)
     tag=n,seed,sched,k if sched=='input' else 0
     edits=[x[1:3]for x in z]
     assert samples.setdefault(tag,edits)==edits
     if sched=='random':assert len(z)==129
     rows.extend([[seed]+x for x in z[1:]])
     check=file('check',n,k,v,sched,seed)
     if check.exists():
      shape.append(list(map(int,check.read_text().strip().split(','))))
      if kind=='heads':assert len(z)==shape[-1][0]
    else:
     d[kind]=list(desc(rows))
     if kind=='heads':d['targeted']=len(rows)
     if len(shape)==3:assert d.setdefault('shape',shape)==shape
   out.append(d)
   print(n,k,v,round(d['startup'],2),*d['lead'],d['seed'],round(d['speed'][-1],2),*[('/'.join(str(d[t][i][2])for i in [0,1,3,4,10]))for t in ('stats','heads') if t in d])
if len(out)==46 and all('shape'in d and 'heads'in d for d in out)and len(list(Path('check').iterdir()))==276:
 Path('sweep.json').write_text(json.dumps(out,separators=(',',':')))
ANALYZE
test -s sweep.json
echo "Aggregate results in $d/sweep.json"
