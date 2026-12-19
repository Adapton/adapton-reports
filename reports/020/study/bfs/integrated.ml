open Engine
open Board
module H=Hash_trie
module F=Frontier
let mode=Sys.argv.(1)
let ()=assert(List.mem mode ["fresh";"whole";"bits";"single";"batch";"packed";"rows"])
let cap=int_of_string Sys.argv.(2)
let level=int_of_string Sys.argv.(3)
let depth=int_of_string Sys.argv.(4)
let reps=int_of_string Sys.argv.(5)
let edits=int_of_string Sys.argv.(6)
let len=if Array.length Sys.argv>7 then int_of_string Sys.argv.(7) else Array.length boards
let keys=Array.init 224 Symbol.nat
let names=Array.init len(fun i->Symbol.tag(Symbol.nat i)"search")
let rule_name=Symbol.text "protect"
let strict ()=get(cell_at rule_name : bool cell)
let original=Array.init len(fun i->oracle boards.(i) false)
let protected=Array.init len(fun i->oracle boards.(i) true)
let checks=ref false
let spans=ref 0 and pops=ref 0 and adds=ref 0 and commits=ref 0 and paths=ref 0
let bump r=if !checks then incr r
(* Flip the remaining frontier once per layer. Each reversed handle uses
   bitwise complement so that a sealed cell itself remains immutable. *)
let flip = function
 | F.Open(k,f,F.Fingers middle,r) ->
   let rec loop m a=match F.uncons m with
    | None,_->a
    | Some(u,v),tail->loop tail ((u,lnot v)::a) in
   let m=List.fold_left(fun t x->F.snoc x t) F.Empty (loop middle []) in
   F.Open(k,r,F.Fingers m,f)
 | _->assert false
let take = function
 | F.Open(k,[],F.Fingers m,r) as q ->
   (match F.uncons m with
    | Some(_,v),tail when v<0 ->
      incr F.refills;
      (match List.rev(get(Hashtbl.find F.handles (lnot v))) with
       | x::xs->Some x,F.Open(k,xs,F.Fingers tail,r)
       | []->assert false)
    | _->F.remove_item q)
 | q->F.remove_item q
(* Keys in one batch are distinct. A packed key can replace an old mask. Descend
   shared prefixes once, retaining both counts and all untouched handles. *)
let batch (old:int H.t) name items =
 let rec go d path node xs=match xs with []->node,0 | _->
  bump paths;
  let fresh,delta=match get node with
  | H.Leaf(n,kvs)->
    let kvs'=List.fold_left(fun l (u,v)->H.update keys.(u) (H.Set v) l)kvs xs in
    let n'=List.length kvs' in H.Leaf(n',kvs'),n'-n
  | H.Branch(n,l,r)->
    let a,b=List.partition(fun (u,_)->H.bit keys.(u) d=0)xs in
    let l',dl=go (d+1)(path^"0")l a in
    let r',dr=go (d+1)(path^"1")r b in
    H.Branch(n+dl+dr,l',r'),dl+dr in
  cell (H.node_name name path) fresh,delta in
 {old with name;root=fst(go 0 "/" old.root items)}
type visited=Trie of int H.t | Bits of string
type state={q:F.state; seen:visited; remaining:int; next:int; dist:int}
type answer=Stop of (int*int)| More of state
let width=match mode with "rows"->14 | "packed"->56 | _->1
let ()=assert(Sys.int_size>=63)
let expand (i,tag,s) =
 bump spans;
 let b=boards.(i) and q=ref s.q and remaining=ref s.remaining and next=ref s.next and d=ref s.dist in
 (* Read a key at most once. Only modified keys enter the write batch. *)
 let changes=ref [] and cache=Array.make (224/width) (-1)
 and dirty=Bytes.make (224/width) 'n' in
 let read k=
   if cache.(k)<0 then cache.(k)<-(match s.seen with
    |Bits a->if a.[k]='y' then 1 else 0
    |Trie t->Option.value ~default:0 (H.find t keys.(k)));
   cache.(k) in
 let seen u= read (u/width) land (1 lsl (u mod width)) <> 0 in
 let discover u =
  bump adds;
  let k=u/width in
  if Bytes.get dirty k='n' then (Bytes.set dirty k 'y';changes:=k:: !changes);
  cache.(k)<-(if width=1 then 1 else read k lor (1 lsl (u mod width)));
  q:=F.add_item(u,0) !q;incr next in
 let commit ()=
  if !changes=[] then s.seen else (
  bump commits;
  match s.seen with
  | Bits a->let c=Bytes.of_string a in List.iter(fun u->Bytes.set c u 'y')!changes;
    Bits(Bytes.unsafe_to_string c)
  | Trie t->
    let updates=List.rev_map(fun k->k,cache.(k)) !changes in
    if mode="single" then Trie(List.fold_left(fun m (u,v)->
      if !checks then paths:= !paths+depth+1;
      H.add m ~name:(Symbol.call tag keys.(u)) keys.(u) v)t updates)
    else Trie(batch t (Symbol.tag tag "visited") updates)) in
 if !d=0 then (
  List.iter(fun u->if allowed b strict u then discover u)b.goals;
  remaining:= !next;next:=0;d:=1);
 let rec loop budget =
  if !remaining=0 then Stop(-1,-1) else
  if budget=0 then More{q= !q;seen=commit();remaining= !remaining;next= !next;dist= !d}
  else match take !q with
  |None,_->assert false
  |Some(u,_),rest->
    bump pops;
    if man u b.start=1 then Stop(!d,u) else (
      q:=rest;decr remaining;
      neighbors u(fun v->if not(seen v)&&allowed b strict v then discover v);
      if !remaining=0 && !next>0 then (
        q:=flip !q;remaining:= !next;next:=0;incr d);
      loop(budget-1)) in
 loop cap
let plan (i,seen)=
 let rec loop j s=
  let tag=Symbol.call names.(i) (Symbol.nat j) in
  match memo tag expand (i,tag,s) with Stop a->a|More s'->loop(j+1)s' in
 loop 0 {q=F.initial "ends" level;seen;remaining=0;next=0;dist=0}
let whole i=spread boards.(i) strict
let setup ()=
 if mode="fresh" then (fun protect->Array.init len(fun i->spread boards.(i)(fun()->protect))) else
 let c=cell rule_name false in
 let ts=if mode="whole" then Array.init len(fun i->thunk names.(i) whole i) else
  let seen=if mode="bits" then Bits(String.make 224 'n')
   else Trie(H.empty ~name:(Symbol.text "empty") ~depth) in
  Array.init len(fun i->thunk names.(i) plan (i,seen)) in
 let first=ref true in
 fun protect->if !first then first:=false else put c protect;Array.map force ts
let ()=
 assert(cap>0 && level>=0);
 for rep=0 to reps do
  checks:=(rep=0);set_mode(if !checks then Performance else Timing);F.clear();Gc.full_major();
  let run=ref (fun _->[||]) in
  for step=0 to edits do
   List.iter(fun r->r:=0)[spans;pops;adds;commits;paths];F.reset_counts();reset_stats();
   let protect=step mod 2=1 in
   let a=Gc.allocated_bytes() and t=Unix.gettimeofday() in
   if step=0 then run:=setup();
   let results= !run protect in
   let ms=1000.*.(Unix.gettimeofday()-.t) and bytes=Gc.allocated_bytes()-.a in
   let expected=if protect then protected else original in
   if results<>expected then Array.iteri(fun i (d,u)->if expected.(i)<>(d,u) then
    failwith(Printf.sprintf "row %d step %d expected %d/%d saw %d/%d" i step (fst expected.(i))(snd expected.(i))d u))results;
   let nodes,edges=graph_size() and st=stats() in
   Printf.printf "%s,%d,%d,%d,%d,%d,%d,%.5f,%.0f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n%!"
    mode cap level depth len rep step ms bytes !spans !pops !adds !commits !paths !F.seals !F.refills nodes edges st.gets st.puts st.reevaluations
  done
 done
