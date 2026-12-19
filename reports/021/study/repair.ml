(* Local copy of Level_tree.chunk_tree_rec with only the continuation
   argument narrowed from cl to cl.next. Same tree, names and tie rule. *)
let rec narrow_rec ((c : 'x chunk_list),left,parent) =
 match c with
 | None -> left,None
 | Some cl ->
   let level=Symbol.level cl.name in
   if level_lte level parent then (
     let leaf=out_leaf cl.name cl.chunk in
     let right,next=memo (Symbol.tag cl.name "orec1") narrow_rest (cl.next,leaf,Some level) in
     let left2=cell (Symbol.tag cl.name "obinary") (Binary{symbol=cl.name;level;left;right}) in
     memo (Symbol.tag cl.name "orec2") narrow_rec (next,left2,parent))
   else left,c
and narrow_rest (next,left,parent)=narrow_rec (force next,left,parent)
let narrow h=match force h with
 |None->None
 |Some c->let rest=force c.next in let leaf=out_leaf c.name c.chunk in
           Some(fst(narrow_rec(rest,leaf,None)))
let client a k =
 if a<>"narrow" then make a k initial else
 let h=setup_stream k initial in
 let t=thunk (Symbol.text "demand") narrow h in
 (fun()->ignore(force t)),(fun()->Array.to_list(chunk_tree_vals(force t)))

let setup_client mode alg level=
 set_mode mode;cells:=[||];Gc.full_major();
 let ask,export=client alg level in ask();ask();
 ask,export

let counts alg level=
 let ask,export=setup_client Performance alg level in
 assert(export()=answers.(0));
 Array.iteri(fun j (i,v)->
   reset_stats();put !cells.(i) v;
   let edit=stats() in
   ask();let s=stats() in
   assert(export()=answers.(j+1));
   Printf.printf "%d,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n"
    seed scenario level alg (j+1) i (if answers.(j+1)=answers.(j) then 0 else 1)
    edit.edge_signals (s.edge_signals-edit.edge_signals) s.edge_alignments
    s.forces s.repair_checks s.aligned_repairs s.reevaluations s.misses s.reuses
    s.gets (s.puts-1) edit.readers_scanned (s.readers_scanned-edit.readers_scanned)
 ) changes

let timed rep alg level=
 let ask,_=setup_client Timing alg level in
 let t=Sys.time() in
 Array.iter(fun (i,v)->put !cells.(i) v;ask()) changes;
 let dt=Sys.time()-.t in
 Printf.printf "%d,%s,%d,%s,%d,%.0f\n%!" seed scenario level alg rep (dt*.1e6)

let name (x:History.node_id)=match x.space with None->"Here"|Some s->Symbol.to_string s
let dump alg level upto =
 let ask,export=setup_client History alg level in
 let before= !e.meta in
 let windows=Array.init upto (fun j->
   let i,v=changes.(j) in reset_stats();put !cells.(i) v;
   let split= !e.meta in ask();let stop= !e.meta in
   let s=stats() in
   Printf.eprintf "%s %d x=%d signals=%d checks=%d rerun=%d misses=%d\n%!" alg (j+1) i s.edge_signals s.repair_checks s.reevaluations s.misses;
   (split,stop)) in
 assert(export()=answers.(upto));
 let h=history() and table=Hashtbl.create 2048 in
 L.iter(fun (_,id,(edge:History.edge))->Hashtbl.replace table id edge)h.edges;
 let j=ref 0 in
 L.iter(fun (m,ev)->
  if m>before && !j<upto then (
    if m>snd windows.(!j) then incr j;
    if !j<upto then (
    let emit action id a b=
      Printf.printf "%d,%s,%d,%s,%d,%d,%s,%s,%d,%s,%s\n" seed scenario level alg (!j+1) m
       (if m<=fst windows.(!j) then "edit" else "ask") action id a b in
    let edge what id=
      let e=Hashtbl.find table id in emit what id (name e.source) (name e.target) in
    match ev with
    |History.Edge_signaled id->edge "signal" id
    |Edge_aligned id->edge "align" id
    |Repair_begin n->emit "begin" 0 (name n) ""
    |Repair_end(n,Aligned)->emit "reuse" 0 (name n) ""
    |Repair_end(n,Reevaluated)->emit "rerun" 0 (name n) ""
    |Force_begin(id,None)->edge "miss" id
    |Force_begin(id,Some _)->edge "force" id
    |Add_node n->emit "version" 0 (name n) ""
    |_->())))h.events

let ()=
 let algs=[|"flat";"tree";"narrow"|] in
 let level=int_of_string Sys.argv.(6) in
 match Sys.argv.(5) with
 |"history"->Array.iter(fun alg->dump alg level (int_of_string Sys.argv.(7)))algs
 |"counts"->Array.iter(fun alg->counts alg level)algs
 |"time"->for r=0 to 8 do for j=0 to 2 do timed r algs.((r+j)mod 3) level done done
 |_->assert false
