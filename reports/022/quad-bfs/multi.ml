(* Batched distance and first-hop queries on a fixed set of open endpoints.
   Each process has a single immutable query plan. *)
let agents=arg 6 and goals=arg 7
let shared=Sys.argv.(8)="shared"
let inc=client="cached"
let choose x y=
 let rec find t=if free t then t else find(t+1)in find(y*w+x)
let sources=Array.init agents(fun i->if i=0 then start else choose (1+i mod 8) ((32+19*i) mod h))
let destinations=Array.init goals(fun i->if i=0 then goal else choose 55 ((32+13*i) mod h))
let groups=if shared then goals else agents
let dest j=destinations.(j mod goals)
let wanted=Array.init groups(fun j->
 let a=Array.make n false in
 Array.iteri(fun i u->if (if shared then i mod goals else i)=j then a.(u)<-true)sources;a)
let size j=if shared then agents/goals else 1
let ()=assert(agents mod goals=0 && List.length(List.sort_uniq compare (Array.to_list sources))=agents)
let width=3
let key p=Symbol.tag(Symbol.nat p)"priority"
let split=Array.init (4*n+128)(fun p->Symbol.whole_level(key p)>=span_level)
type state=int * int list list * (int*int) list array
type response=(int*int*int)list
type tree=Row of response|Node of tree*tree
exception Enough
let expand (j,left,((p0,recent,waiting):state))=
 bump spans;
 let reads=Hashtbl.create 16 in
 let probe=if inc then enter reads else free in
 let best=Array.make n max_int and bins=Array.make 4 [] in
 let hits=ref [] and remaining=ref left in
 let slot p=p mod 4 in
 List.iter (List.iter(fun u->best.(u)<- -1)) recent;
 Array.iteri(fun i xs->
   bins.(slot(p0+i))<-xs;
   List.iter(fun (u,_)->best.(u)<-p0+i)xs)waiting;
 let rec loop p past=
  let i=slot p and settled=ref [] in
  while bins.(i)<>[] do
   let u,hop=List.hd bins.(i) in
   bins.(i)<-List.tl bins.(i);
   if best.(u)=p then (
    bump pops;
    best.(u)<- -1;
    if wanted.(j).(u) then (
     hits:=(u,p,hop):: !hits;decr remaining;
     if !remaining=0 then raise Enough);
    if inc then settled:=u:: !settled;
    neighbors u(fun v->
     let q=p+terrain.(u) in
     if q<best.(v) && probe v then (
       best.(v)<-q;
       let parent=if wanted.(j).(v) then u else -1 in
       bins.(slot q)<-(v,parent)::bins.(slot q)))
   )
  done;
  let past=if inc then !settled::List.take 2 past else [] in
  let rec next q=if q>p+width then None
   else if bins.(slot q)=[] then next(q+1)
   else if inc && split.(q) then (
    let pending=Array.init width(fun k->
      List.filter(fun (u,_)->best.(u)=q+k)bins.(slot(q+k))) in
    if Array.for_all ((=)[]) pending then None else Some(q,past,pending))
   else loop q past
  in next(p+1)
 in let tail=try loop p0 recent with Enough->None in
 !hits,!remaining,tail
let site j p role=Symbol.tag(Symbol.tag (key p)(string_of_int j))role
let rec route (j,left,((p,_,_) as state))=
 let hits,rest,tail=if inc then memo (site j p "expand") expand (j,left,state)
                    else expand(j,left,state)in
 match tail with None->hits
 | Some((q,_,_) as next)->hits @ memo (site j q "resume") route (j,rest,next)
let rec demand (lo,hi)=
 let child l r=if inc then memo (Symbol.text(Printf.sprintf "demand-%d-%d" l r)) demand (l,r) else demand(l,r)in
 if hi=lo+1 then Row(route(lo,size lo,(0,[],[|[dest lo,-1];[];[]|])))
 else let mid=(lo+hi)/2 in Node(child lo mid,child mid hi)
(* Independent forward shortest distances for verification only. *)
module Q=Set.Make(struct type t=int*int let compare=compare end)
let oracle src dst=
 let d=Array.make n max_int in d.(src)<-0;
 let rec pop q=if Q.is_empty q then -1 else
 let (p,u as x)=Q.min_elt q in
 if u=dst then p else
 let rest=ref(Q.remove x q)in
 if p=d.(u)then neighbors u(fun v->
 let y=p+terrain.(v) in if y<d.(v)&&free v then(d.(v)<-y;rest:=Q.add(y,v) !rest));
 pop !rest in pop(Q.singleton(0,src))
let flatten t=
 let rec collect=function Row xs->xs |Node(l,r)->collect l @ collect r in
 List.sort compare(collect t)
let verify xs=
 Array.iteri(fun i u->
 let g=destinations.(i mod goals) in
 let cost=oracle u g in
 match List.filter(fun (v,_,_)->v=u)xs with
 | []->assert(cost= -1)
 | [_,d,v]->assert(cost=d && man u v=1 && free v && d=terrain.(v)+oracle v g)
 | _->assert false)sources
let ()=
 set_mode(if mode="count" then Performance else Timing);
 if inc then scene:=build(fun u xs->u,cell(Symbol.tag(Symbol.nat u)"bucket")xs)(w/2)obstacles;
 let handles tree=Array.init edits(fun i->Option.get(lookup tree targets.(i)))in
 let ordinary=handles raw and direct=if inc then handles !scene else [||]in
 let task=ref None and elapsed=ref 0. in
 Gc.full_major();
 for i=0 to edits do
  reset_stats();signals:=0;pops:=0;spans:=0;
  let t=Sys.time()in
  if i=0 then (if inc then task:=Some(thunk root demand (0,groups)))
  else (let u=targets.(i-1)in
    if inc then (let _,c=direct.(i-1)in put c (List.remove_assoc u (Option.get(peek c))))
    else (let c=ordinary.(i-1)in c:=List.remove_assoc u !c));
  let tree=if inc then force(Option.get !task)else demand(0,groups)in
  elapsed:= !elapsed+.(Sys.time()-.t)*.1e6;
  let xs=flatten tree in
  if mode="check" then (
    if inc && i>0 then(let c=ordinary.(i-1)in c:=List.remove_assoc targets.(i-1) !c);
    verify xs);
  let z=stats()in
  Printf.printf "%.0f %d %d %d %d %d %d %d " !elapsed !signals z.reevaluations z.misses z.gets !pops !spans z.puts;
  List.iter(fun(u,p,v)->Printf.printf "%d,%d,%d;" u p v)xs;print_newline()
 done
