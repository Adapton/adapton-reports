open Adapton
module T=Level_tree
module LT=List_tree
module R=Stdlib.Random.State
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
 T.leaf_sort (head,a,nil,le)
let sort_leaf (_,le) head b =
 memo (Symbol.call (Symbol.text "chunkSort") head) materialize (head,b,thunk_at LT.nil_name,le)
let le (x:int) y=x<=y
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
   let t=cell (LT.leaf_name(sym p)) (T.Element(sym p,{base;updates=[]})) in
   if direct then Array.iteri(fun j _->slots.(p+j)<-Some(t,j))base;t)
  else(
   let mid=ref(lo+1)in
   for i=lo+2 to hi-1 do if Symbol.level(sym(at i))>Symbol.level(sym(at !mid))then mid:=i done;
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
     let es,ev=expected.(!pos) in assert(ev=v && Symbol.equal es s);
     if m>1 && !pos>0 then assert((j=0)=LT.boundary k s);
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
let trial mode variant n k seed rep =
 let raw=Array.map(fun(i,x)->Symbol.nat i,x)(Random.generate_random_input seed n)in
 let rng=R.make[|seed|] and ids=Array.init n Fun.id in
 let edits=Array.init 128(fun i->let j=i+R.int rng (n-i)in
  let p=ids.(j)in ids.(j)<-ids.(i);p,R.int rng (137*n))in
 let count=mode="count" and check=mode="check" in
 let a=Array.copy raw and ts=Array.make 129 0. in
 set_mode(if count then Performance else Timing);Gc.full_major();
 let start=Sys.time() in
 let edit,ask,inspect=if variant="fresh"then fresh raw else build variant raw k in
 for i=0 to 128 do
  if count then (reset_stats();Counters.clear();signals:=0;readers:=0;checks:=0);
  let p,x=if i=0 then -1,-1 else edits.(i-1)in
  if i>0 then edit p x;
  ask();ts.(i)<-1e6*.(Sys.time()-.start);
  if count then(
   let s=stats()in
   Printf.printf "%d,%d,%d,%s,%d,%d,%d" n k seed variant i p x;
   Stdlib.List.iter (Printf.printf ",%d")[!signals;!readers;!checks;s.reevaluations;s.misses;s.puts;s.forces;Counters.get "copied";Counters.get "patches";Counters.get "chunkElements";Counters.get "chunkMerged"];print_newline());
  if check then(
   if i>0 then a.(p)<-fst a.(p),x;
   let expected=Array.copy a in Array.stable_sort(fun (_,u)(_,v)->Int.compare u v)expected;
   let m,w,b,h=inspect expected in
   if i=0 then Printf.printf "%d,%d,%d,%s,%d,%d,%d,%d\n" n k seed variant m w b h)
 done;
 if mode="time"then(Printf.printf "%d,%d,%d,%s,%d" n k seed variant rep;
 Array.iter(Printf.printf ",%.0f")ts;print_newline())
let ()=
 let mode=Sys.argv.(1)and n=int_of_string Sys.argv.(2)and seed=int_of_string Sys.argv.(3)in
 let cases=Array.of_list((if mode="time" then ["fresh",0]else [])@
 (let lo=if n=10000 then 4 else 6 in Stdlib.List.init (13-lo)(fun i->"direct",i+lo))@
 (if n=10000 then ["walk",7;"copy",7]else []))in
 let rng=R.make[|n;seed;418|]in
 for rep=1 to (if mode="time"then 4 else 1)do
 for i=Array.length cases-1 downto 1 do let j=R.int rng(i+1)in
 let t=cases.(i)in cases.(i)<-cases.(j);cases.(j)<-t done;
 Array.iter(fun(v,k)->trial mode v n k seed rep)cases
 done
