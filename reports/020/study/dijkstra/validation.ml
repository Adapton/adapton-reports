(* Independent oracle and non-restoring edits, outside the timed runs. *)
let bellman g =
 let d=Array.make (Array.length g) inf in d.(0)<-0;
 let again=ref true in
 while !again do
   again:=false;
   Array.iteri(fun u adj->if d.(u)<>inf then List.iter(fun(v,w)->
     if d.(u)+w<d.(v) then (d.(v)<-d.(u)+w;again:=true))adj)g
 done;d
let ()=
 List.iter(fun unit_cost->
   let g,es=graph 100 12345 unit_cost in
   let saved=Array.copy g in
   set_mode Performance;
   let d,update,check=build g in
   let state=Random.State.make [|915|] in
   let detached=ref 0 in
   let toggle (u,v)=
     let flip x y=
       if List.mem_assoc y g.(x) then g.(x)<-List.remove_assoc y g.(x)
       else g.(x)<-(y,List.assoc y saved.(x))::g.(x) in
     flip u v;flip v u;update u v;
     assert(d=bellman g);check();
     if Array.mem inf d then incr detached in
   Array.iter toggle es;
   assert(Array.for_all ((=)inf) (Array.sub d 1 99));
   Array.iter toggle es;
   for i=1 to 2000 do toggle es.(Random.State.int state (Array.length es)) done;
   Printf.printf "unit=%b checked 2360 states including %d disconnected\n" unit_cost !detached)
 [false;true]
