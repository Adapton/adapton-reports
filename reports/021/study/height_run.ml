let ()=
 let mode=Sys.argv.(5) in
 let count=mode="count" and verify_output=mode="verify" and hist=mode="history" in
 set_mode(if count then Performance else if hist then History else Timing);
 method_id:="leaf";threshold:=6;
 let y=Array.copy initial in
 let sizes=chunk_input (Array.init(n-2)(fun i->names.(i+1),i+1)) k in
 ignore(Sys.opaque_identity sizes);
 Gc.full_major();
 let t0=Sys.time() in
 let ask,export=make "tree" 2 initial in ask();
 let init=Sys.time()-.t0 in
 let nodes,edges=if count then graph_size() else 0,0 in
 let check()=if verify_output || hist then verify y (export()) in
 check();reset_stats();
 let t=Sys.time()in
 Array.iter(fun(i,v)->y.(i)<-v;edit i v;ask();check())changes;
 let dt=Sys.time()-.t in
 if hist then print_endline(History.to_json(history())) else (
 let s=stats() and cells,longest=shape() in
 Printf.printf "%d,%s,%d,%s,%d,%d,%d,%d,%.0f,%.0f,%d,%d,%d,%d,%d,%d,%d,%d\n%!"
 n scenario height_level mode cells longest nodes edges (init*.1e6)(dt*.1e6)(peak())
 s.gets s.forces s.edge_signals s.repair_checks s.reevaluations s.misses s.readers_scanned)
