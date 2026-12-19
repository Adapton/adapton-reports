let variants=[|-1;0;1;2;3;4;5;6|]
let run rep tau =
  let counted=rep=0 in
  set_mode(if counted then Performance else Timing);
  threshold:=tau;
  cells:=[||];Gc.full_major();reset_stats();
  let start=Sys.time() in
  let ask,export=make "tree" 2 initial in
  ask();
  let init=Sys.time()-.start in
  let nodes,edges=graph_size() in
  if counted then assert(export()=answers.(0));
  let snapshot=Array.copy probe in
  let total=Array.make 11 0 in
  reset_stats();
  let clocks=Array.make edits 0. in
  let begin_edits=Sys.time() in
  Array.iteri(fun j (i,v)->
    put !cells.(i) v;ask();
    if not counted then clocks.(j)<-Sys.time()-.begin_edits;
    if counted then (
      let s=stats() in
      let row=[|s.gets;s.forces;s.edge_signals;s.repair_checks;s.reevaluations;
        s.misses;s.aligned_repairs;s.puts;probe.(0)-snapshot.(0);probe.(1)-snapshot.(1);
        probe.(2)-snapshot.(2)|] in
      Array.iteri(fun i x->total.(i)<-total.(i)+x)row;
      if j<3 && seed=12345 && scenario="arc" then (
        Printf.eprintf "%d,%d,%d" tau (j+1) i;
        Array.iter(Printf.eprintf ",%d") row; Printf.eprintf "\n%!");
      Array.blit probe 0 snapshot 0 (Array.length probe);
      if export()<>answers.(j+1) then failwith(Printf.sprintf "%s %d %d %d" scenario seed tau j);
      reset_stats())
  ) changes;
  let elapsed=clocks.(edits-1) in
  if not counted then (
    Printf.eprintf "%s,%d,%d,%d" scenario seed tau rep;
    Array.iter(fun dt->Printf.eprintf ",%.0f" ((init+.dt)*.1e6)) clocks;
    Printf.eprintf "\n%!");
  Printf.printf "%s,%d,%d,%d,%.0f,%.0f,%d,%d" scenario seed tau rep
    (init*.1e6) (elapsed*.1e6) nodes edges;
  Array.iter(Printf.printf ",%d") total;
  Array.iter(Printf.printf ",%d") build;
  Printf.printf "\n%!"
let ()=
 if Sys.argv.(5)="count" then Array.iter (run 0) variants
 else for rep=1 to 8 do
   for j=0 to 7 do run rep variants.((j+rep-1)mod 8) done
 done
