let methods=[|"scan";"leaf";"t5";"leaf5";"segment"|]
let one rep alg =
 let counted=rep=0 in
 set_mode (if counted then Performance else Timing);
 Array.fill probes 0 5 0;cells:=[||];method_id:=alg;
 threshold:=(if alg="t5" || alg="leaf5" then 5 else -1);
 Gc.full_major();reset_stats();
 let clocks=Array.make edits 0. in
 let start=Sys.time() in
 let ask,export=make "tree" 2 initial in
 ask();
 let init=Sys.time()-.start in
 let nodes,edges=graph_size() in
 if counted then assert(export()=answers.(0));
 let built=Array.copy probes in
 Array.fill probes 0 5 0;
 let totals=Array.make 9 0 in
 reset_stats();
 let start=Sys.time() in
 Array.iteri(fun j (i,v)->
   put !cells.(i) v;ask();
   if counted then (
     let s=stats() in
     let row=[|s.gets;s.forces;s.edge_signals;s.repair_checks;s.reevaluations;
       s.misses;s.aligned_repairs;s.puts;s.readers_scanned|] in
     Array.iteri(fun i x->totals.(i)<-totals.(i)+x)row;
     if j=0 && seed=12345 && scenario="arc" then (
       Printf.eprintf "%s,%d" alg i;
       Array.iter(Printf.eprintf ",%d")row;
       Array.iter(Printf.eprintf ",%d")probes;
       Printf.eprintf "\n%!");
     if export()<>answers.(j+1) then failwith(Printf.sprintf "%s %d %d" alg seed j);
     reset_stats())
   else clocks.(j)<-Sys.time()-.start) changes;
 if not counted then (
   Printf.eprintf "%s,%d,%s,%d" scenario seed alg rep;
   Array.iter(fun x->Printf.eprintf ",%.0f" ((init+.x)*.1e6)) clocks;
   Printf.eprintf "\n%!");
 Printf.printf "%s,%d,%s,%d,%.0f,%.0f,%d,%d" scenario seed alg rep
   (init*.1e6) (clocks.(edits-1)*.1e6) nodes edges;
 Array.iter(Printf.printf ",%d")totals;
 Array.iter(Printf.printf ",%d")built;
 Array.iter(Printf.printf ",%d")probes;
 Printf.printf "\n%!"

(* Exhaust all 4^4 positive height assignments and every one-position
   replacement. Reverse the directed line and negate y to test both signs. *)
let ties () =
 let tests=ref 0 in
 L.iter(fun sign->
  let a,b=if sign=1 then (0,0),(5,0) else (5,0),(0,0) in
  let segment=((a,b),()) in
  for state=0 to 255 do
   set_mode Performance;
   let ys=Array.init 4(fun j->sign*(1+(state lsr (2*j) land 3))) in
   cells:=Array.init 5(fun j->cell (Symbol.tag names.(j) "height") (if j=0 then 0 else ys.(j-1)));
   let xs=Array.init 4(fun j->names.(j+1),j+1) in
   let tree=Option.get (from_list(List.of_array(chunk_input xs 0))) in
   let t=thunk (Symbol.text "decision") peek_segment (fst segment,tree) in
   let check()=
    let w=ref 0 in
    for j=1 to 3 do if sign*ys.(j)>sign*ys.(!w) then w:=j done;
    assert(force t=(!w+1,ys.(!w)));incr tests in
   check();
   for j=0 to 3 do
    let old=ys.(j) in
    for v=1 to 4 do
     ys.(j)<-sign*v;put !cells.(j+1) ys.(j);check();
     ys.(j)<-old;put !cells.(j+1) old;check()
    done
   done
  done) [1;-1];
 Printf.printf "%d tie and restoration checks passed\n" !tests
let ()=match Sys.argv.(5) with
 |"ties"->ties()
 |"count"->Array.iter(one 0)methods
 |_->for rep=1 to 10 do for j=0 to 4 do
      one rep methods.((rep-1+j)mod 5)
     done done
