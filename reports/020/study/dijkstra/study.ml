(* Positive weights. Each directed insertion has a unique source and target.
   Every insert has a matching deleteMin, including stale proposals. *)
open Engine
module Q=Set.Make(struct type t=int*int*int let compare=compare end)
let inf=max_int
let count=ref false
let revisions=ref 0 and visits=ref 0
let graph n seed unit_cost =
 let rng=Random.State.make [|seed|] in
 let width=int_of_float(sqrt(float n)) in
 let g=Array.make n [] and edges=ref [] in
 let connect u v=
   let w=1+Random.State.int rng 16 in let w=if unit_cost then 1 else w in
   edges:=(u,v):: !edges;
   g.(u)<-(v,w)::g.(u);g.(v)<-(u,w)::g.(v) in
 for v=1 to n-1 do
   if v mod width<>0 then connect (v-1) v;
   if v>=width then connect (v-width) v
 done;
 g,Array.of_list !edges

(* Figure 5. The source acts like the initial call with distance zero. *)
let fresh g =
 let dist=Array.make (Array.length g) inf and q=ref(Q.singleton(0,0,-1)) in
 while not(Q.is_empty !q) do
   let ((d,u,_) as event)=Q.min_elt !q in
   q:=Q.remove event !q;
   if dist.(u)=inf then (
     dist.(u)<-d;
     List.iter(fun(v,w)->q:=Q.add(d+w,v,u) !q)g.(u))
 done;dist

(* For positive weights deleteMin events are totally ordered by (cost,v,u).
   Index their trace twice, globally and by destination. The first event
   per destination is the only lookup that finds no settled distance. *)
let build g =
 let n=Array.length g in
 let names=Array.init n Symbol.nat in
 let graph=Array.mapi(fun i a->cell(Symbol.tag names.(i) "out") a)g in
 let distance=Array.make n inf and emitted=Array.make n [] in
 let trace=ref Q.empty and by_key=Array.make n Q.empty and todo=ref Q.empty in
 let proposals (u,d)=List.map(fun(v,w)->d+w,v,u)(get graph.(u)) in
 let best v=if Q.is_empty by_key.(v) then inf else let d,_,_=Q.min_elt by_key.(v) in d in
 let deadline v=min distance.(v) (best v),v,0 in
 let revise add ((_,v,_) as ev)=
   if !count then incr revisions;
   let old=deadline v in
   let op=if add then Q.add else Q.remove in
   trace:=op ev !trace;
   by_key.(v)<-op ev by_key.(v);
   (
     todo:=Q.remove old !todo;
     if distance.(v)<>best v then todo:=Q.add(deadline v) !todo)
 in
 let publish u next =
   let before=emitted.(u) in
   List.iter(fun e->if not(List.mem e next) then revise false e)before;
   List.iter(fun e->if not(List.mem e before) then revise true e)next;
   emitted.(u)<-next in
 let visit u =
   if !count then incr visits;
   publish u (memo names.(u) proposals (u,distance.(u))) in
 let repair ()=
   while not(Q.is_empty !todo) do
     let ((t,u,_) as e)=Q.min_elt !todo in
     todo:=Q.remove e !todo;
     (* Revoke the old visit before a later replacement can settle.
        This avoids using a stale path through the vertex itself. *)
     if best u>t then (
       distance.(u)<-inf;publish u [];
       if best u<>inf then todo:=Q.add(deadline u) !todo)
     else (distance.(u)<-t;visit u)
   done in
 revise true (0,0,-1);repair();
 let update u v=
   List.iter(fun x->put graph.(x) g.(x);if distance.(x)<>inf then visit x)[u;v];
   repair() in
 let check ()=
   let q=ref(Q.singleton (0,0,-1)) in
   Array.iteri(fun u adj->if distance.(u)<>inf then
     List.iter(fun(v,w)->q:=Q.add(distance.(u)+w,v,u) !q)adj)g;
   assert(Q.equal !trace !q);
   Array.iteri(fun v d->assert(d=best v))distance in
 distance,update,check

let clock f=let t=Sys.time() in let x=f() in x,(Sys.time()-.t)*.1e6
let run n seed unit_cost mode rep =
 let g,edges=graph n seed unit_cost in
 count:=mode="check";set_mode(if !count then Performance else Timing);
 let static=mode="fresh" in
 Gc.full_major();
 let (dist,update,check),init=clock(fun()->
   if static then fresh g,(fun _ _->ignore(Sys.opaque_identity(fresh g))),(fun()->())
   else build g) in
 if !count then (assert(dist=fresh g);check());
 let changed=ref 0 and affected=ref 0 and ties=ref 0 and losing=ref 0 in
 let initial=if !count then Array.copy dist else [||] in
 revisions:=0;visits:=0;reset_stats();
 let (),elapsed=clock(fun()->
   Array.iter(fun(u,v)->
     let a=g.(u) and b=g.(v) in
     g.(u)<-List.remove_assoc v a;g.(v)<-List.remove_assoc u b;
     update u v;
     if !count then (
       let refd=fresh g in assert(dist=refd);check();
       let c=ref 0 in Array.iteri(fun i d->if d<>initial.(i) then incr c)dist;
       if !c>0 then incr affected
       else if abs(initial.(u)-initial.(v))=List.assoc v a then incr ties
       else incr losing;
       changed:= !changed + !c);
     g.(u)<-a;g.(v)<-b;update u v;
     if !count then (assert(dist=initial);check())
   )edges) in
 let s=stats() in
 Printf.printf "%d,%d,%b,%s,%d,%d,%.1f,%.4f,%d,%d,%d,%d,%d,%d,%d,%d,%d\n%!"
 n seed unit_cost mode rep (Array.length edges) init (elapsed/.float(2*Array.length edges))
 !affected !ties !losing !changed !visits !revisions s.gets s.edge_signals s.reevaluations
let ()=
 for i=1 to Array.length Sys.argv-1 do
 let n=int_of_string Sys.argv.(i) in
 List.iter(fun unit_cost->List.iter(fun seed->
 run n seed unit_cost "check" 0;
 for r=1 to 4 do List.iter(fun mode->run n seed unit_cost mode r)
 (if r mod 2=0 then ["fresh";"trace"] else ["trace";"fresh"]) done)
 [12345;12346;12347]) [false;true]
 done
