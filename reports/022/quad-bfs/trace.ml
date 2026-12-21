(* Compare memo inputs without reading any DCG cell. *)
let prior=Hashtbl.create 32
let observe u ((q,t,r,c,d) as s)=
 (match Hashtbl.find_opt prior u with
 | None->()
 | Some(a,b,x,y,z)-> Printf.eprintf "arg %d %b %b %b\n" u (q=a) (t=b) ((r,c,d)=(x,y,z)));
 Hashtbl.replace prior u s
let edge_names=Hashtbl.create 32768
let dump i=
 let open History in
 let name v=Option.fold ~none:"Here" ~some:Symbol.to_string v.space in
 let h=Engine.history()in
 Printf.eprintf "edit %d %d\n" i (if i=0 then -1 else targets.(i-1));
 List.iter(fun (_,id,x)->Hashtbl.replace edge_names id (name x.source,name x.target,
   match x.action with A_get _->"get"|A_put _->"put"|_->"force")) h.edges;
 List.iter(fun (t,event)->
  let log k id=let a,b,c=Hashtbl.find edge_names id in
    Printf.eprintf "%d %s %d %s %s %s\n" t k id a c b in
  match event with
  | Edge_signaled id->log "signal" id
  | Edge_aligned id->log "clean" id
  | Force_begin(id,v)->log (if v=None then "miss" else "cached") id
  | Repair_end(v,o)->Printf.eprintf "%d %s %s\n" t (if o=Aligned then "aligned" else "rerun") (name v)
  | Remove_edge id->Hashtbl.remove edge_names id
  | _->())h.events;
 Printf.eprintf "end %d\n%!" (List.length h.events);
 !e.h_edges<-[];!e.h_nodes<-[];!e.h_events<-[]
