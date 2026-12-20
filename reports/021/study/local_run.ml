let ()=
 let mode=Sys.argv.(5) in
 let count=mode="counts" and verify=mode="check" and plain=mode="static" in
 set_mode(if count then Performance else if mode="trace"then History else Timing);
 Gc.full_major();
 let start=Sys.time()in
 let update,ask,len,longest,depth=build (not plain)in
 let h=ask() in
 let init=Sys.time()-.start in
 if verify then check initial(closed h);
 let times=Array.make edits 0. in
 Array.iteri(fun j i->
   for b=0 to 1 do
     let restore=b=1 in
     if count then reset_stats();
     let t=Sys.time()in
     update i restore;
     let answer=ask()in
     times.(2*j+b)<-Sys.time()-.t;
     if verify then(active.(i)<-restore;check initial(closed answer));
     if count then(
       let s=stats()in
       Printf.printf "%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n" scenario seed height_level len longest depth (2*j+b+1)i s.gets s.forces s.edge_signals s.repair_checks s.reevaluations s.misses s.readers_scanned s.puts)
   done)changes;
 if mode="trace"then print_endline(History.to_json(history()))
 else if not count then(
   Printf.printf "%s,%d,%d,%s,%d,%d,%d,%.0f" scenario seed height_level mode len longest depth (init*.1e6);
   Array.iter(Printf.printf ",%.0f") (Array.map(fun x->x*.1e6)times);print_newline())
