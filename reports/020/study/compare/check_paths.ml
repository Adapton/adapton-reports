(* Link after the definitions in weighted.ml, omitting its final driver.
   Reverse Dijkstra charges the forward cost on the reversed edge. *)
let verify data (distance,first_step) =
 let dist=Array.make n max_int in
 dist.(goal)<-0;
 let q=ref(Q.singleton(0,0,goal)) in
 while not(Q.is_empty !q) do
   let ((d,_,u) as top)=Q.min_elt !q in
   q:=Q.remove top !q;
   if d=dist.(u) then neighbors u (fun v->
     if base.(v) then (
       let c=d+data.(ids.(index v u)) in
       if c<dist.(v) then (dist.(v)<-c;q:=Q.add(c,0,v) !q)))
 done;
 assert (dist.(start)=distance && man start first_step=1 &&
   dist.(first_step)+data.(ids.(index start first_step))=distance)
let ()=
 let a=Array.copy initial in
 Array.iteri (fun e answer ->
   if e>0 then (let i,v=changes.(e-1) in a.(i)<-v);
   verify a answer) expected
