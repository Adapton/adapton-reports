(* Comparison client. Persistent frontier and settled map, one named
   continuation per settled vertex. A cell holds each adjacency list.
   A repair can reuse the suffix when the state arguments agree. *)
module D=Map.Make(Int)
let build_modref g =
 let n=Array.length g in
 let names=Array.init n Symbol.nat in
 let graph=Array.mapi(fun i a->cell(Symbol.tag names.(i) "out") a)g in
 let rec loop (u,d,q,settled) =
   let settled=D.add u d settled in
   let q=List.fold_left(fun acc (v,w)->Q.add(d+w,v,u)acc)q(get graph.(u)) in
   let rec pop q=
     if Q.is_empty q then settled else
     let ((cost,v,_) as e)=Q.min_elt q in
     let tail=Q.remove e q in
     if D.mem v settled then pop tail else memo names.(v) loop (v,cost,tail,settled)
   in pop q in
 let demand()=memo names.(0) loop (0,0,Q.empty,D.empty) in
 let result=ref(demand()) in
 let update u v=
   put graph.(u) g.(u);put graph.(v) g.(v);
   result:=demand() in
 let check expected=Array.iteri(fun v d->
   assert(Option.value ~default:inf (D.find_opt v !result)=d))expected in
 update,check

let bench n seed unit_cost counted =
 let g,edges=graph n seed unit_cost in
 set_mode(if counted then Performance else Timing);
 Gc.full_major();
 let (update,check),init=clock(fun()->build_modref g) in
 let initial=if counted then fresh g else [||] in
 if counted then check initial;
 reset_stats();
 let (),elapsed=clock(fun()->
 Array.iter(fun(u,v)->
   let a=g.(u) and b=g.(v) in
   g.(u)<-List.remove_assoc v a;g.(v)<-List.remove_assoc u b;update u v;
   if counted then check(fresh g);
   g.(u)<-a;g.(v)<-b;update u v;
   if counted then check initial)edges) in
 let s=stats() in
 Printf.printf "%d,%d,%b,%b,%d,%.1f,%.4f,%d,%d,%d,%d\n%!"
 n seed unit_cost counted (Array.length edges) init (elapsed/.float(2*Array.length edges))
 s.gets s.edge_signals s.reevaluations s.misses
let ()=
 for i=1 to Array.length Sys.argv-1 do
 let n=int_of_string Sys.argv.(i) in
 List.iter(fun seed->bench n seed false true;bench n seed false false)
 [12345;12346;12347]
 done
