(* Linked after the unchanged definitions in quick.ml through setup/answers. *)
type task = Hull of int * int * (int in_chunk tree) | Emit of int * Symbol.t
let event i = Emit(i,names.(i))
let push a b t rest=match t with None->rest | Some tree->Hull(a,b,tree)::rest
let begin_hull t=
 let a=point 0 and b=point(n-1) in
 let u,d=split_filter ~space:(Symbol.text "hemi") classify (true,(a,b),(b,a)) t in
 let close=Emit(0,Symbol.tag names.(0) "close") in
 event 0::push 0 (n-1) u (event(n-1)::push (n-1) 0 d [close])

(* A task captures identities, not coordinates or an enclosing stack. *)
let expand (left,right,t)=
 let a=point left and b=point right in
 let s=segment a b in
 let i,_=within_space (Symbol.tag s "max") (fun()->reduce ((true,(a,b)),t)) in
 assert(i>=0);
 let p=point i in
 let l,r=split_filter ~space:(Symbol.tag s "split") classify (true,(a,p),(p,b)) t in
 i,l,r

let done_thunk ()=None
let rec produce (level,stack) =
 let pack acc next =
   let chunk=Array.of_list(L.rev acc) in
   Some {name=snd chunk.(0);chunk;next} in
 let rec advance acc todo=match todo with
 |[]->if acc=[] then None else pack acc (thunk (Symbol.text "done") done_thunk ())
 |Hull(a,b,t)::rest->
   let key=Symbol.call (Symbol.tag names.(a) "expand") names.(b) in
   let i,l,r=memo key expand (a,b,t) in
   advance acc (push a i l (event i::push i b r rest))
 |Emit(i,s)::rest->
   if acc<>[] && chunk_boundary s level then
     pack acc (thunk (Symbol.tag s "more") produce (level,todo))
   else advance ((point i,s)::acc) rest
 in advance [] stack

let stream (level,t) =
 let tasks=memo (Symbol.text "start") begin_hull t in
 produce (level,tasks)
let rec drain = function None->() | Some c->drain(force c.next)
let flat h=drain(force h)
let indexed h=chunk_stream_tree (force h)
let rec output acc = function
 |None->L.rev acc
 |Some c->output (Array.fold_left(fun l (p,_)->p::l) acc c.chunk) (force c.next)

let setup_stream level y =
 cells:=Array.mapi(fun i v->cell (Symbol.tag names.(i) "y") v)y;
 let items=Array.init(n-2)(fun i->names.(i+1),i+1) in
 let t=Option.get(from_list(List.of_array(chunk_input items k))) in
 thunk (Symbol.text "producer") stream (level,t)

(* The timed query completes all writes or demands all chunks. Full coordinate
   export is checked on the separate counted replay after each snapshot. *)
let make alg level y =
 let root=Symbol.text "demand" in
 if alg="cons" then (
   let t=setup true y in
   (fun()->force t),(fun()->collect [] head))
 else
 let h=setup_stream level y in
 let materialize ()=output [] (force h) in
 match alg with
 |"walk"->(fun()->flat h),materialize
 |"flat"->let t=thunk root flat h in (fun()->force t),materialize
 |"tree"->let t=thunk root indexed h in
   (fun()->ignore(force t)),(fun()->Array.to_list(chunk_tree_vals(force t)))
 |_->assert false
let run rep (alg,level) =
 let counts=rep=0 in
 set_mode(if counts then Performance else Timing);cells:=[||];Gc.full_major();
 let y=Array.copy initial in
 let t0=Sys.time() in
 let ask,export=make alg level y in
 ask();let t1=Sys.time() in
 let nodes,edges=graph_size() in
 if counts then assert(export()=answers.(0));
 reset_stats();
 let repeats=if counts then 1 else 5000 in
 let t2=Sys.time() in for _=1 to repeats do ask() done;let t3=Sys.time() in
 let clean=(stats()).forces in
 reset_stats();
 let forces=ref 0 and signals=ref 0 and reruns=ref 0 and checks=ref 0 in
 let t4=Sys.time() in
 for e=1 to edits do
   let i,v=changes.(e-1) in put !cells.(i) v;ask();
   if counts then (
     let s=stats() in
     forces:= !forces+s.forces;signals:= !signals+s.edge_signals;
     reruns:= !reruns+s.reevaluations;checks:= !checks+s.repair_checks;
     if export()<>answers.(e) then failwith(Printf.sprintf "%s %d %d" alg level e);
     reset_stats())
 done;
 let t5=Sys.time() in
 let first=answers.(0) in
 let lengths=ref [] and len=ref 0 in
 L.iteri(fun j (i,_)->
   let s=if j=L.length first-1 then Symbol.tag names.(i) "close" else names.(i) in
   if j>0 && (alg="cons" || chunk_boundary s level) then (lengths:= !len:: !lengths;len:=0);
   incr len) first;
 let sizes= !len:: !lengths in
 Printf.printf "%d,%d,%s,%d,%d,%s,%d,%d,%d,%d,%.0f,%.2f,%.0f,%d,%d,%d,%d,%d,%d,%d\n%!"
 seed n scenario k level alg rep (L.length first) (L.length sizes) (L.fold_left max 0 sizes)
 ((t1-.t0)*.1e6) ((t3-.t2)*.1e9/.float repeats) ((t5-.t4)*.1e6)
 clean !forces !signals !reruns !checks nodes edges
let cases=Array.of_list(("cons",0)::L.concat_map(fun l->L.map(fun a->a,l)["walk";"flat";"tree"])[0;2;4;6])
let ()=for r=0 to 5 do for j=0 to Array.length cases-1 do
 run r cases.((j+r*5)mod Array.length cases)
done done
