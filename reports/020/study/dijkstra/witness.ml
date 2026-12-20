(* A fixed goal at 0. Count distance-preserving edits that change a
   deterministic next hop, using only the pre-edit distance labels. *)
let audit n seed unit_cost =
 let g,es=graph n seed unit_cost in
 let d=fresh g in
 let choices v=List.filter_map(fun(u,w)->if d.(u)+w=d.(v) then Some u else None)g.(v)
   |>List.sort compare in
 let strict=ref 0 and chosen=ref 0 and spare=ref 0 and losing=ref 0 in
 Array.iter(fun(a,b)->
   let u,v=if d.(a)<d.(b) then a,b else b,a in
   match choices v with
   |[x] when x=u->incr strict
   |x::_ when x=u->incr chosen
   |xs when List.mem u xs->incr spare
   |_->incr losing)es;
 Printf.printf "%d,%d,%b,%d,%d,%d,%d\n" n seed unit_cost !strict !chosen !spare !losing
let ()=List.iter(fun n->List.iter(fun seed->List.iter(audit n seed)[false;true])
 [12345;12346;12347])[100;400;1000]
