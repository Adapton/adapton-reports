(* Input is already x-sorted. Independent strict monotone chain. *)
let chain y =
 let stack=Array.make n 0 in
 let half first step =
   let len=ref 0 in
   for j=0 to n-1 do
     let i=first+step*j in
     let rec pop ()=if !len>=2 then(
       let a=stack.(!len-2) and b=stack.(!len-1)in
       if (b-a)*(y.(i)-y.(a)) >= (y.(b)-y.(a))*(i-a) then(decr len;pop())) in
     pop();stack.(!len)<-i;incr len
   done;
   L.init (!len-1)(fun j->let i=stack.(j)in i,y.(i)) in
 let upper=half 0 1 in upper @ half (n-1) (-1) @ [0,y.(0)]
(* Clockwise, starting at x=0. Check one turn per vertex and scan each
   x interval once per chain. Input has exactly one point per x. *)
let verify y closed =
 let h=Array.of_list closed in
 let m=Array.length h-1 in
 assert(m>=3 && h.(0)=(0,y.(0)) && h.(m)=h.(0));
 let returning=ref false in
 for i=0 to m-1 do
   let ((x,v) as a)=h.(i) and ((z,_) as b)=h.(i+1) in
   assert(x>=0 && x<n && v=y.(x));
   assert(cross a b h.((i+2) mod m)<0);
   if x=n-1 then returning:=true;
   assert(if !returning then z<x else x<z);
   for j=min x z+1 to max x z-1 do
     assert(cross a b (j,y.(j))<=0)
   done
 done;
 assert !returning
let peak ()=
 In_channel.with_open_text "/proc/self/status" In_channel.input_lines
 |> L.find_map(fun s->if String.starts_with ~prefix:"VmHWM:" s then
 Some(Scanf.sscanf s "VmHWM: %d kB" Fun.id)else None)|>Option.value ~default:0
let ()=
 let mode=Sys.argv.(5) in
 let checked=mode="count" in
 set_mode(if checked then Performance else Timing);
 method_id:="leaf";threshold:=6;
 let y=Array.copy initial in
 let sizes=chunk_input (Array.init(n-2)(fun i->names.(i+1),i+1)) k in
 let nch=Array.length sizes and largest=Array.fold_left(fun a (_,xs)->max a(Array.length xs))0 sizes in
 Gc.full_major();
 let t0=Sys.time()in
 let root=match mode with
 |"fresh"|"chain"->let f=if mode="fresh"then fresh else chain in
   let latest=ref(f y)in (fun()->latest:=f y),(fun()-> !latest)
 |_->let ask,export=make "tree" 2 initial in ask();ask,export in
 let init=Sys.time()-.t0 in
 let ask,export=root in
 let nodes,edges=if checked then graph_size()else 0,0 in
 let hull=L.length(export())in
 if checked then verify y (export());
 reset_stats();
 let sum=Array.make 6 0 in
 let t=Sys.time()in
 Array.iter(fun(i,v)->
   y.(i)<-v;
   if mode="count"||mode="time"then put !cells.(i) v;
   ask();
   if checked then(
     let s=stats()in
     Array.iteri(fun j x->sum.(j)<-sum.(j)+x)
     [|s.gets;s.forces;s.edge_signals;s.repair_checks;s.reevaluations;s.misses|];
     verify y (export());reset_stats()))changes;
 let dt=Sys.time()-.t in
 Printf.printf "%d,%d,%s,%d,%s,%d,%d,%d,%d,%d,%.0f,%.0f,%d" n seed scenario edits mode nch largest hull nodes edges (init*.1e6)(dt*.1e6)(peak());
 Array.iter(Printf.printf ",%d")sum;print_newline()
