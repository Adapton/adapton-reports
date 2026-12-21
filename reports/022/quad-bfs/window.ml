(* The grid is undirected and bipartite. Every edge out of depth d
   reaches d-1 or d+1. Keep the former and deduplicate the latter.
   Lists preserve the exact tie order of fresh_bfs. *)
let layer_name d=Symbol.tag(Symbol.nat d)"layer"
let cuts=Array.init (n+1)(fun d->Symbol.whole_level(layer_name d)>=span_level)
let rec layers (d,prev,cur)=
 bump spans;
 let reads=Hashtbl.create 16 in
 let seen=Array.make n 0 in
 let rec walk d prev cur=
  List.iter(fun u->seen.(u)<-d)prev;
  let rec expand next=function
   | [] when next=[] -> -1,-1
   | [] when cuts.(d+1) -> memo (layer_name(d+1)) layers (d+1,cur,next)
   | [] -> walk (d+1) cur next
   | u::tail ->
    bump pops;
    if man u start=1 then d,u else (
     let acc=ref next in
     neighbors u(fun v->if seen.(v)<>d then (
       seen.(v)<-d;
       if enter reads v then acc:=v:: !acc));
     expand !acc tail)
  in expand [] cur
 in walk d prev cur
let window _=layers(1,[],[goal])

(* Diagnostic control, K0 only. Keep the identical pair and ALSO require
   equal cumulative membership at each boundary. The extra argument is
   deliberately redundant. No timing claim for this control. *)
let rec control (d,prev,cur,all)=
 bump spans;
 let reads=Hashtbl.create 16 and seen=Array.make n false in
 List.iter(fun u->seen.(u)<-true)prev;
 let rec expand next=function
 | [] when next=[] -> -1,-1
 | [] ->
   let more=Bytes.copy all in
   List.iter(fun u->Bytes.set more u '1')next;
   memo (layer_name(d+1)) control (d+1,cur,next,more)
 | u::tail ->
   bump pops;
   if man u start=1 then d,u else (
    let acc=ref next in
    neighbors u(fun v->if not seen.(v) then (
      seen.(v)<-true;
      if enter reads v then acc:=v:: !acc));
    expand !acc tail)
 in expand [] cur
let retain _=
 assert(span_level=0);
 let all=Bytes.make n '0' in Bytes.set all goal '1';
 control(1,[],[goal],all)
