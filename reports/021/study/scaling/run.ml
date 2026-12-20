let ()=
 let m=Sys.argv.(5) in let count=m="counts" and verify=m="verify" in
 set_mode(if count then Performance else Timing);
 Gc.full_major();
 let start=Sys.time()in
 let update,ask,len,longest,depth=if m="fresh"then
 ((fun i restore->active.(i)<-restore),(fun()->ignore(Sys.opaque_identity(fresh initial));[||],[||]),0,0,0)
 else build(m<>"static")in
 let h=ask()in
 let init=Sys.time()-.start in
 let check (u,l)=
  let pts=Array.of_list(L.map fst(closed(u,l)))in
  let size=Array.length pts-1 in
  assert(pts.(size)=pts.(0));
  if scenario="circle"then assert(size=Array.fold_left(fun t x->if x then t+1 else t)0 active);
  for j=0 to size-1 do assert(active.(pts.(j)));assert(turn pts.(j) pts.((j+1)mod size) pts.((j+2)mod size)<0.)done in
 if verify then check h;
 let size=Array.length(fst h)+Array.length(snd h)-2 in
 let emit j i t=
  Printf.printf "%d,%s,%d,%s,%d,%d,%d,%d,%d,%d,%.0f" n scenario seed m len longest depth size j i (t*.1e6);
  if count then(
   let s=stats()in
   Printf.printf ",%d,%d,%d,%d,%d,%d,%d,%d,%d,%d" s.gets s.forces s.edge_signals s.repair_checks s.reevaluations s.misses s.readers_scanned s.puts !merged !scanned);
  print_newline()in
 let limit=try float_of_string(Sys.getenv "LIMIT_US")with _->infinity in
 let total=ref init in
 emit 0 (-1)init;
 Array.iteri(fun j i->for b=0 to 1 do
   let restore=b=1 in
   if count then(reset_stats();merged:=0;scanned:=0);
   let t=Sys.time()in update i restore;let answer=ask()in let dt=Sys.time()-.t in
   if verify then(active.(i)<-restore;check answer);
   emit (2*j+b+1)i dt;total:= !total+.dt;if b=1 && !total*.1e6>limit then exit 0
 done)changes
