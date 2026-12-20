(* Independent stack scan. Sort only in the correctness pass. *)
let check y hull =
 let ids=Array.of_list(L.filter(fun i->active.(i))(L.init n Fun.id)) in let n=Array.length ids in
 Array.sort(fun i j->compare(xs.(i),y.(i))(xs.(j),y.(j)))ids;
 let pt i=i,y.(i) in
 let half first step=
   let st=Array.make n 0 and m=ref 0 in
   for k=0 to n-1 do
     let i=ids.(first+step*k)in
     while !m>=2 && cross(pt st.(!m-2))(pt st.(!m-1))(pt i)>=0 do decr m done;
     st.(!m)<-i;incr m done;
   L.init (!m-1)(fun j->pt st.(j)) in
 let up=half 0 1 in
 assert(hull=up @ half(n-1)(-1) @ [pt 0]);
 if scenario="circle"then assert(L.length hull=n+1)
let ()=
 let mode=Sys.argv.(5) in
 let count=mode="count" and verify=mode="verify" and plain=mode="fresh" in
 set_mode(if mode="history" then History else if count then Performance else Timing);method_id:="leaf";threshold:=6;
 let y=Array.copy initial in Gc.full_major();
 let t=Sys.time() in
 let ask,export=if plain then (
   let out=ref(fresh y) in (fun()->out:=fresh y),(fun()-> !out))
 else let q,e=make "tree" 2 initial in q();q,e in
 let init=Sys.time()-.t in
 let nodes,edges=if count then graph_size() else 0,0 in
 let h=if count then L.length(export())-1 else 0 in
 if verify then check y (export());
 let initwork=[!inspected;!retained;!tests;!expansions;!first_drop] in
 let times=Array.make 2 0. and totals=Array.init 2(fun _->Array.make 11 0) in
 let phase i j=
   let restore=j=1 in
   if count then (reset_stats();inspected:=0;retained:=0;tests:=0;expansions:=0);
   let t=Sys.time() in
   active.(i)<-restore;if not plain then remove i restore;ask();
   times.(j)<-times.(j)+.(Sys.time()-.t);
   if verify then check y(export());
   if count then (
     let s=stats()in
     Array.iteri(fun b x->totals.(j).(b)<-totals.(j).(b)+x)
       [|!inspected;!retained;!tests;!expansions;s.gets;s.edge_signals;s.repair_checks;
         s.reevaluations;s.misses;s.readers_scanned;s.forces|]) in
 Array.iter(fun i->phase i 0;phase i 1)changes;
 if mode="history" then (print_endline(History.to_json(history()));exit 0);
 Printf.printf "%d,%d,%s,%s,%d,%.0f,%.0f,%.0f,%d,%d,%d" n seed scenario mode edits (init*.1e6)(times.(0)*.1e6)(times.(1)*.1e6)h nodes edges;
 L.iter(Printf.printf ",%d")initwork;
 Array.iter(Array.iter(Printf.printf ",%d"))totals;
 print_newline()
