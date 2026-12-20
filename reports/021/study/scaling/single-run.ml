let ()=
 let mode=Sys.argv.(5)in let count=mode="counts" in
 set_mode(if count then Performance else Timing);
 Gc.full_major();let t=Sys.time()in
 let update,ask,len,longest,depth=build()in
 let h=ask()in let init=Sys.time()-.t in
 let emit j i dt=
  Printf.printf "%d,%s,%d,%s,%d,%d,%d,0,%d,%d,%.0f" n scenario seed mode len longest depth j i (dt*.1e6);
  if count then(let s=stats()in
   Printf.printf ",%d,%d,%d,%d,%d,%d,%d,%d,%d,%d" s.gets s.forces s.edge_signals s.repair_checks s.reevaluations s.misses s.readers_scanned s.puts !merged !scanned);
  print_newline()in
 ignore(Sys.opaque_identity h);emit 0 (-1)init;
 Array.iteri(fun j i->for b=0 to 1 do
 if count then(reset_stats();merged:=0;scanned:=0);
 let t=Sys.time()in update i (b=1);ignore(Sys.opaque_identity(ask()));let dt=Sys.time()-.t in
 emit (2*j+b+1)i dt
 done)changes
