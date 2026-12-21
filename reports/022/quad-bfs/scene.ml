(* Adapted from Report 20, study/scale/blevel.ml. *)
open Engine
module F=Frontier
module H=Hash_trie
let arg i=int_of_string Sys.argv.(i)
let seed=arg 1 and region=Sys.argv.(2) and client=Sys.argv.(3) and mode=Sys.argv.(4)
let edits=32
let w=64 and h=64
let n=w*h
let start=32*w+1 and goal=32*w+62
let man a b=abs(a/w-b/w)+abs(a mod w-b mod w)
let neighbors u f=
 if u>=w then f(u-w);
 if u mod w<w-1 then f(u+1);
 if u<n-w then f(u+w);
 if u mod w>0 then f(u-1)
let span_level=arg 5
let page_level=5
let boundary u=F.levels.(u)>=span_level*Symbol.level_unit
let page_symbol u=Symbol.tag (Symbol.nat u) "page"
let page_of=Array.make n 0
let first=
 let heads=ref [0] and page=ref 0 in
 for u=1 to n-1 do
   if Symbol.whole_level(page_symbol u)>=page_level then
    (heads:=u:: !heads;incr page);
   page_of.(u)<- !page
 done;Array.of_list(List.rev !heads)
let m=Array.length first
let length i=(if i+1=m then n else first.(i+1))-first.(i)
let keys=Array.map page_symbol first
let depth=H.depth_for m
let span_name j=if j<0 then Symbol.text "begin" else Symbol.tag (Symbol.nat j) "after"
let checks=ref (mode="count")
let paths=ref 0 and pops=ref 0 and spans=ref 0
let bump r=if !checks then incr r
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
let batch (old:'a H.t) name items =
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
let name=Symbol.text "search"
let root=Symbol.text "root"
let init=Symbol.text "initial"
let fresh_bfs open_tile =
 let seen=Array.make n false in seen.(goal)<-true;
 let rec go d layer next=match layer,next with
 |[],[]->(-1,-1)
 |[],_->go (d+1) next []
 |u::rest,_->bump pops;if man u start=1 then d,u else (
 let acc=ref next in
 neighbors u(fun v->if not seen.(v)&&open_tile v then(seen.(v)<-true;acc:=v:: !acc));
 go d rest !acc) in go 1 [goal] []

(* Sparse, marked quadtree. Fixed branches. Only unmarked obstacles are removed. *)
type bucket = (int * bool) list
type 'a quad = Empty | Bucket of 'a | Fork of 'a quad array
let marked u=Symbol.whole_level(Symbol.tag (Symbol.nat u) "spatial")>=4
let quadrant bit u=(if u mod w land bit=0 then 0 else 1)+(if u/w land bit=0 then 0 else 2)
let rec build make bit xs=match xs with
 | []->Empty
 | first::_->
 if bit=0 || List.fold_left(fun m u->if marked u then m+1 else m)0 xs<2
 then Bucket(make first (List.map(fun u->u,true)xs))
 else Fork(Array.init 4(fun j->build make (bit/2)(List.filter(fun u->quadrant bit u=j)xs)))
let lookup tree u =
 let rec loop bit=function
 | Empty->None |Bucket v->Some v
 | Fork children->loop (bit/2) children.(quadrant bit u)
 in loop (w/2) tree
let rng=Random.State.make [|seed|]
let obstacles=List.init n Fun.id|>List.filter(fun u->u<>start && u<>goal && Random.State.int rng 5=0)
let targets=obstacles|>List.filter(fun u->not(marked u)&&
 (if region="start" then u mod w<10 else u mod w>=54) && abs(u/w-32)<=16)
 |>Array.of_list
let ()=assert(Array.length targets>=edits);
 for i=0 to edits-1 do
  let j=i+Random.State.int rng (Array.length targets-i)in
  let u=targets.(i)in targets.(i)<-targets.(j);targets.(j)<-u
 done
let raw=build(fun _ xs->ref xs)(w/2)obstacles
let scene:(int * bucket cell) quad ref=ref Empty
let projections=Array.init n(fun u->[Proj.key u])
let enter reads u=match lookup !scene u with
 | None->true
 | Some(id,c)->if client="project" then (get_at c projections.(u):bool option)=None
           else if client="cached" then (
             let contents=match Hashtbl.find_opt reads id with
             | Some v->v
             | None->let v=get c in Hashtbl.add reads id v;v in
             not(List.mem_assoc u contents))
           else not(List.mem_assoc u (get c))
let free u=match lookup raw u with None->true |Some c->not(List.mem_assoc u !c)
type 'a result=Done of (int*int) | Next of 'a
let bfs_span (j,tag,q0,t,rem,count,distance)=
 bump spans;
 let reads=Hashtbl.create 16 in
 let q=ref q0 and left=ref rem and pending=ref count and d=ref distance in
 let cache=Array.make m None and dirty=Array.make m false and changed=ref [] in
 let page i=match cache.(i) with Some a->a|None->
 let a=match H.find t keys.(i) with None->Array.make (length i) false|Some a->a in
 cache.(i)<-Some a;a in
 let seen u=let i=page_of.(u) in (page i).(u-first.(i)) in
 let add u=let i=page_of.(u) in
 if not dirty.(i) then(dirty.(i)<-true;changed:=i:: !changed;cache.(i)<-Some(Array.copy(page i)));
 (page i).(u-first.(i))<-true in
 if j<0 then add goal;
 let rec loop ()=
 if !left=0 then Done(-1,-1) else match take !q with
 |None,_->assert false
 |Some(u,_),rest->bump pops;
 if man u start=1 then Done(!d,u) else (
 q:=rest;decr left;
 neighbors u(fun v->if not(seen v) && enter reads v then
   (add v;q:=F.add_item(v,0) !q;incr pending));
 if !left=0 && !pending>0 then(q:=flip !q;left:= !pending;pending:=0;incr d);
 if !left>0 && boundary u then
  let next=batch t tag (List.map(fun i->i,page i) !changed) in
  Next(u,(!q,next,!left,!pending,!d))
 else loop()) in loop ()
let rec solve (j,(q,t,r,c,d))=
 let tag=span_name j in
 match bfs_span(j,tag,q,t,r,c,d) with
 | Done a->a
 | Next(u,s)->memo (span_name u) solve (u,s)
let search_b t=solve(-1,(F.add_item(goal,0)(F.initial "ends" 3),t,1,0,1))
let ()=
 set_mode(if mode="count" then Performance else Timing);
 F.clear();
 let inc=client<>"fresh" in
 if inc then scene:=build(fun u xs->u,cell(Symbol.tag(Symbol.nat u)"bucket")xs)(w/2)obstacles;
 let handles tree=Array.init edits(fun i->Option.get(lookup tree targets.(i))) in
 let ordinary=handles raw in
 let direct=if inc then handles !scene else [||] in
 let task=ref None and elapsed=ref 0. in
 Gc.full_major();
 for i=0 to edits do
  reset_stats();signals:=0;pops:=0;spans:=0;
  let t=Sys.time()in
  if i=0 then (if inc then task:=Some(thunk root search_b (H.empty ~name:init ~depth)))
  else (
    let u=targets.(i-1)in
    if inc then (let _,c=direct.(i-1)in put c (List.remove_assoc u (Option.get(peek c))))
    else (let c=ordinary.(i-1)in c:=List.remove_assoc u !c));
  let d,next=if inc then force(Option.get !task)else fresh_bfs free in
  elapsed:= !elapsed+.(Sys.time()-.t)*.1e6;
  if mode="check" && inc then (
    if i>0 then(let c=ordinary.(i-1)in c:=List.remove_assoc targets.(i-1) !c);
    assert((d,next)=fresh_bfs free));
  let z=stats()in
  Printf.printf "%.0f %d %d %d %d %d %d %d %d\n" !elapsed d next !signals z.reevaluations z.misses z.gets !pops !spans
 done
