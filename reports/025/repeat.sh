#!/usr/bin/env bash
# PORT=/absolute/path/to/adapton-ml/src bash repeat.sh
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
module M=Map.Make(Int)
let compact=Sys.argv.(5)="1"
type leaf = {base:int LT.chunk; updates:(int * int) list; latest:int M.t}
(* One immutable patch per replacement. Only leaf evaluation materializes it. *)
let materialize (head,b,nil,le) =
 let a=if compact && not(M.is_empty b.latest)then (
   let a=Array.copy b.base in
   M.iter(fun j x->a.(j)<-fst a.(j),x)b.latest;
   Counters.add "copied" (Array.length a);
   Counters.add "patches" (M.cardinal b.latest);a)
 else match b.updates with
 | []->b.base
 | edits->
    let a=Array.copy b.base in
    Stdlib.List.iter(fun (j,x)->a.(j)<-fst a.(j),x)(Stdlib.List.rev edits);
    Counters.add "copied" (Array.length a);
    Counters.add "patches" (Stdlib.List.length edits);a in
 let a=if (policy="anchor" || policy="pin") && a!=b.base && LT.boundary k head && snd a.(0)<>snd b.base.(0) then (
   (* The cut stays with the initial key. Only its live item moves. *)
   Counters.inc "markers";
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
   let t=cell (LT.leaf_name(sym p)) (T.Element(sym p,{base;updates=[];latest=M.empty})) in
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
     Counters.add "copied" (Array.length base);{base;updates=[];latest=M.empty})
     else if compact then {b with latest=(if x=snd b.base.(j)then M.remove j b.latest else M.add j x b.latest)}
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
 let p=70951 and len=178 in
 let cut j=LT.boundary k(fst raw.(p+j)) in
 assert(cut 0 && cut len);for j=1 to len-1 do assert(not(cut j))done;
 let rng=R.make[|seed;25|] in
 let perm=Array.init len Fun.id in
 for i=len-1 downto 2 do let j=1+R.int rng i in let a=perm.(i)in perm.(i)<-perm.(j);perm.(j)<-a done;
 let block=Array.init (2*len)(fun i->
   let j=if schedule="head" then 0 else perm.(if i<len then i else 2*len-i-1)in
   let v=snd raw.(p+j)in
   let x=if i=2*len-1 || schedule="mixed" && i>=len then v else R.int rng (137*n) in p+j,x)in
 let check=Array.copy raw in Array.iter(fun(i,x)->assert(snd check.(i)<>x);check.(i)<-fst check.(i),x)block;assert(check=raw);
 Array.init(356*int_of_string Sys.argv.(8))(fun i->block.(i mod 356))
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
   Stdlib.List.iter (Printf.printf ",%d")[!signals;!readers;!checks;s.reevaluations;s.misses;s.puts;s.forces;Counters.get "copied";Counters.get "patches";Counters.get "chunkElements";Counters.get "chunkMerged";Counters.get "markers"];print_newline());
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
# Do not evaluate an O(n) argument to a disabled counter.
sed -i 's/Counters.add "patches" (M.cardinal b.latest);a)/a)/;s/Counters.add "patches" (Stdlib.List.length edits);a in/a in/' handles.ml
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

if [ "${1:-}" = smoke ];then
  ./instrumented count anchor 12346 mixed 0 9 100000 1 | sed -n '1,3p;357p'
  ./bench time balance 12346 head 0 8 100000 1 >/dev/null
  ./verify check anchor 12346 mixed 1 9 100000 1
  exit
fi
python3 - <<'RUN'
import subprocess as sp,random,itertools,concurrent.futures as cf,pathlib
cases=list(itertools.product([8,9],['mixed','head'],['plain','log','map']))
def run(task):
 mode,rep,(k,s,v)=task
 path=pathlib.Path(f'{mode}-{rep}-{k}-{s}-{v}')
 args=[dict(time='./bench',count='./instrumented',check='./verify')[mode],mode,'balance' if v=='plain' else 'anchor','12346',s,str(int(v=='map')),str(k),'100000','32']
 with path.open('w') as f:sp.run(args,stdout=f,check=True)
 print(path,flush=True)
def timers(labels,workers):
 group=[c for c in cases if c[2] in labels]
 rng=random.Random(25)
 with cf.ThreadPoolExecutor(workers) as pool:
  for rep in range(3):
   rng.shuffle(group)
   list(pool.map(run,[('time',rep,c)for c in group]))
with cf.ThreadPoolExecutor(2) as pool:
 f=pool.submit(timers,['log','map'],4)
 timers(['plain'],2)
 f.result()
for mode in ['count','check']:
 with cf.ThreadPoolExecutor(6) as pool:
  list(pool.map(run,[(mode,0,c) for c in cases]))
RUN
python3 - <<'ANALYZE'
from pathlib import Path
import csv,statistics,itertools,json,math
med=statistics.median
L=356;N=L*32
D={}
traces={}
def run(k,s,v):
 stem=f'{k}-{s}-{v}'
 times=[]
 for i in range(3):
  p=Path(f'time-{i}-'+stem)
  if not p.exists() or p.stat().st_size==0:return
  ts=list(map(int,p.read_text().strip().split(',')[4:]))
  assert len(ts)==N+1 and ts==sorted(ts)
  times.append(ts)
 def window(a,b):return round(med([(x[b]-x[a])/(b-a) for x in times])/1000,4)
 def windows(a,b):return [round((x[b]-x[a])/(b-a)/1000,4)for x in times]
 d={'ms':[window(i,i+L)for i in range(0,N,L)],'first':window(0,4*L),'last':window(N-4*L,N),'total':round(med([x[-1]-x[0] for x in times])/1e6,3),'build':round(med([x[0] for x in times])/1000,3),'trials':[windows(0,4*L),windows(N-4*L,N)]}
 print(stem,d['first'],d['last'],d['total'],end=' ')
 p=Path('count-0-'+stem)
 if not p.exists() or len(lines:=p.read_text().splitlines())!=N+1:print();return
 rows=[list(map(int,x[3:]))for x in csv.reader(lines)][1:]
 assert [r[0] for r in rows]==list(range(1,N+1))
 edits=[r[1:3]for r in rows]
 assert edits==edits[:L]*32 and traces.setdefault(s,edits)==edits
 assert all(r[-1]==int(v!='plain' and r[0]%L!=0)for r in rows)
 assert all(r[-4]==(r[0] if v!='map' else int(r[0]%L!=0) if s=='head' else min(r[0]%L,L-r[0]%L)) for r in rows)
 d['peak']=[max(x) for x in zip(*(r[3:]for r in rows))]
 d['summary']=[]
 for j in range(3,len(rows[0])):
  xs=[r[j]for r in rows]; ordered=sorted(xs);worst=max(xs)
  d['summary'].append([med(xs),ordered[math.ceil(N*.95)-1],worst,xs.index(worst)+1])
  if j in [3,4,6,7,11,13]:
   d[{3:'signals',4:'visits',6:'reeval',7:'misses',11:'patches',13:'items'}[j]]=[round(sum(xs[i:i+L])/L,3) for i in range(0,N,L)]
 d['repeated']=all((r[3:10],r[-2:])==(rows[i%L][3:10],rows[i%L][-2:])for i,r in enumerate(rows))
 d['applied']=sum(r[-4]for r in rows)
 print(d['peak'],d['applied'],d['repeated'])
 D[stem]=d
for args in itertools.product([8,9],['head','mixed'],['plain','log','map']):run(*args)
if len(D)==12:
 for k in [8,9]:
  for s in ['head','mixed']:
   a,b=([x.split(',')[3:]for x in Path(f'count-0-{k}-{s}-{v}').read_text().splitlines()[1:]]for v in ['log','map'])
   print(k,s,'DCG+emission differences',sum((r[3:10],r[-2:])!=(t[3:10],t[-2:]) for r,t in zip(a,b)))
 Path('derived.json').write_text(json.dumps(D,separators=(',',':')))
ANALYZE
test -s derived.json
echo "Block means and summaries in $d/derived.json"
