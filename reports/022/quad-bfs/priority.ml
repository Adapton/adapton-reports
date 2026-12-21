(* Reverse search. A forward move into u costs terrain[u]. *)
let algorithm=Sys.argv.(6)
let weights=Random.State.make [|seed;42|]
let terrain=Array.init n (fun u->if man u start=1 then 1 else 1+Random.State.int weights 3)
let hval=Array.init n (fun u->if algorithm="astar" then man u start else 0)
let width=if algorithm="astar" then 4 else 3
let key p=Symbol.tag(Symbol.nat p)"priority"
let split=Array.init (4*n+128)(fun p->Symbol.whole_level(key p)>=span_level)
let inf=max_int
exception Found of (int * int)
(* Dial queue. A bucket contains proposals, with obsolete proposals skipped.
   One mutable queue and best table per span. Fresh runs one unbroken span. *)
let rec run (p0,recent,waiting)=
 bump spans;
 let reads=Hashtbl.create 16 in
 let probe=if client="fresh" then free else enter reads in
 let best=Array.make n inf and bins=Array.make (width+1) [] in
 let slot p=p mod (width+1) in
 List.iter (List.iter(fun u->best.(u)<- -1)) recent;
 Array.iteri(fun i xs->
   bins.(slot(p0+i))<-xs;
   List.iter(fun u->best.(u)<-p0+i)xs)waiting;
 let rec loop p past=
  let i=slot p in
  let settled=ref [] in
  while bins.(i)<>[] do
   let u=List.hd bins.(i) in
   bins.(i)<-List.tl bins.(i);
   if best.(u)=p then (
    bump pops;
    if man u start=1 then raise(Found(p-hval.(u)+1,u));
    best.(u)<- -1;
    if client<>"fresh" then settled:=u:: !settled;
    neighbors u(fun v->
     let q=p+terrain.(u)+hval.(v)-hval.(u) in
     if q<best.(v) && probe v then (
       best.(v)<-q;
       bins.(slot q)<-v::bins.(slot q)))
   )
  done;
  let past=if client="fresh" then [] else
   !settled::(if client="all" then past else List.take (width-1) past) in
  let rec next q=if q>p+width then (-1,-1)
   else if bins.(slot q)=[] then next (q+1)
   else if client<>"fresh" && split.(q) then (
    let pending=Array.init width(fun j->
      List.filter(fun u->best.(u)=q+j)bins.(slot(q+j))) in
    if Array.for_all ((=)[]) pending then (-1,-1)
    else memo (key q) run (q,past,pending))
   else loop q past
  in next (p+1)
 in try loop p0 recent with Found a->a
let weighted ()=run(hval.(goal),[],Array.init width(fun j->if j=0 then [goal] else []))
(* Independent forward Dijkstra checks both optimal cost and first step. *)
module PQ=Set.Make(struct type t=int*int let compare=compare end)
let oracle src=
 let dist=Array.make n inf in dist.(src)<-0;
 let rec pop pq=if PQ.is_empty pq then -1 else
 let (d,u as x)=PQ.min_elt pq in
 if u=goal then d else
 let tail=ref(PQ.remove x pq) in
 if d=dist.(u) then neighbors u(fun v->
   let z=d+terrain.(v) in
   if z<dist.(v) && free v then (dist.(v)<-z;tail:=PQ.add(z,v) !tail));
 pop !tail
 in pop(PQ.singleton(0,src))
let validate (d,v)=
 assert(d=oracle start);
 if d>=0 then (assert(man start v=1 && free v);assert(terrain.(v)+oracle v=d))
