(* Frozen gem decisions. Bits of the precomputed board are immutable. *)
open Engine
type board = {seed:int; tick:int; start:int; hazel:int; tiles:string; goals:int list}
let load s = Scanf.sscanf s "%d %d %d %d %s" (fun seed tick start hazel tiles ->
 assert(String.length tiles=224);
 let goals=List.filter (fun i->List.mem tiles.[i] ['G';'g']) (List.init 224 Fun.id) in
 {seed;tick;start;hazel;tiles;goals})
let boards=Array.of_list(List.map load (In_channel.with_open_text "snapshots.txt" In_channel.input_lines))
let neighbors u f =
 if u>=14 then f(u-14);
 if u mod 14<13 then f(u+1);
 if u<210 then f(u+14);
 if u mod 14>0 then f(u-1)
let goal b u = b.tiles.[u]='g'||b.tiles.[u]='G'
let allowed b strict u = match b.tiles.[u] with '#'->false | 's'|'G'->not(strict()) | _->true
let man a b=abs(a mod 14-b mod 14)+abs(a/14-b/14)
module Q=Set.Make(struct type t=int*int*int let compare=Stdlib.compare end)
let astar b strict =
 let h u=List.fold_left(fun m v->min m (man u v)) 224 b.goals in
 let dist=Array.make 224 max_int and first=Array.make 224 (-1) in
 dist.(b.start)<-0;
 let rec loop q=if Q.is_empty q then (-1,-1) else
 let ((_,d,u) as top)=Q.min_elt q in let q=ref(Q.remove top q) in
 if d<>dist.(u) then loop !q else if goal b u then (d,first.(u)) else (
 neighbors u (fun v->if d+1<dist.(v)&&allowed b strict v then (
 dist.(v)<-d+1;first.(v)<-(if d=0 then v else first.(u));
 q:=Q.add(d+1+h v,d+1,v) !q));
 loop !q) in
 if b.goals=[] then (-1,-1) else loop (Q.singleton(h b.start,0,b.start))
(* Hazel spread prepends each neighbor to the next layer. Level 0 has no shooter. *)
let spread b strict =
 let seen=Array.make 224 false in
 let seeds=List.filter(fun u->allowed b strict u)b.goals in
 List.iter(fun u->seen.(u)<-true)seeds;
 let rec loop d layer out=match layer,out with
 |[],[]->(-1,-1)
 |[],_->loop(d+1)out[]
 |u::rest,_->if man u b.start=1 then (d,u) else (
 let acc=ref out in
 neighbors u(fun v->if not seen.(v)&&allowed b strict v then (seen.(v)<-true;acc:=v:: !acc));
 loop d rest !acc)
 in loop 1 seeds []
let is_bfs=Sys.getenv_opt "BFS"=Some "1"
let solve=if is_bfs then spread else astar
(* Independent reverse breadth-first distances. Allow departure from a risky start. *)
let oracle b strict =
 let d=Array.make 224 (-1) and q=Queue.create() in
 let add v n=if d.(v)<0 && (v=b.start || allowed b (fun()->strict) v)
 then (d.(v)<-n;Queue.add v q) in
 List.iter(fun v->add v 0)b.goals;
 while not(Queue.is_empty q)do let u=Queue.take q in
 if u<>b.start then neighbors u (fun v->add v (d.(u)+1)) done;
 let check v=if d.(b.start)<0 then assert(v<0) else
 assert(v>=0 && man v b.start=1 && d.(v)=d.(b.start)-1) in
 if not strict then check b.hazel;
 let n,v=solve b(fun()->strict) in assert(n=d.(b.start));check v;
 if is_bfs && not strict then assert(v=b.hazel); n,v
let baseline=Array.map(fun b->oracle b false)boards
let edited=Array.map(fun b->oracle b true)boards
let count f=Array.fold_left (fun n i->n+Bool.to_int(f i)) 0 (Array.init(Array.length boards)Fun.id)
let () =
 Printf.printf "n=%d ties=%d changed=%d first=%d cost=%d lost=%d\n" (Array.length boards)
 (count(fun i->snd baseline.(i)<>boards.(i).hazel))
 (count(fun i->baseline.(i)<>edited.(i))) (count(fun i->snd baseline.(i)<>snd edited.(i)))
 (count(fun i->fst baseline.(i)<>fst edited.(i))) (count(fun i->fst baseline.(i)>=0&&fst edited.(i)<0));
 Array.iteri(fun i b->if edited.(i)<>baseline.(i) then
 Printf.printf "%d %d:%d start=%d hazel=%d %d/%d -> %d/%d\n" i b.seed b.tick b.start b.hazel (fst baseline.(i)) (snd baseline.(i)) (fst edited.(i)) (snd edited.(i)))boards
let make_graph ids =
 let rule=cell(Symbol.text "protect")false in
 let plan i=solve boards.(i)(fun()->get rule) in
 let ts=Array.map(fun i->thunk(Symbol.nat i)plan i)ids in
 fun k->if k>0 then put rule(k mod 2=1); Array.map force ts
let trace ids =
 set_mode History;
 let run=make_graph ids in
 for k=0 to 2 do Array.iteri(fun j a->assert(a=(if k=1 then edited else baseline).(ids.(j))))(run k) done;
 History.to_json(history())
let ()=if Array.length Sys.argv>1 then (
 let ids=Array.map int_of_string (Array.sub Sys.argv 1 (Array.length Sys.argv-1)) in
 let t=trace ids in assert(t=trace ids);
 Out_channel.with_open_text "history.json"(fun oc->output_string oc t);exit 0)
let n=Array.length boards
let ids=Array.init n Fun.id
let make kind=match kind with
 |"adapton"->make_graph ids
 |"fresh"->(fun k->Array.map(fun b->solve b(fun()->k mod 2=1))boards)
 |"manual"->let reads=Array.make n false and last=Array.make n (-1,-1) in
 (fun k->Array.mapi(fun i b->
 if k=0||reads.(i) then (reads.(i)<-false;last.(i)<-solve b(fun()->reads.(i)<-true;k mod 2=1));last.(i))boards)
 |_->assert false
let ()=set_mode Performance;let run=make_graph ids in
 for k=0 to 2 do reset_stats();ignore(run k);let s=stats() in
 Printf.printf "phase %d reads=%d reruns=%d\n" k s.gets s.reevaluations done
let bench rep kind =
 set_mode Timing;Gc.full_major();
 let t=Unix.gettimeofday() in let run=make kind in
 for k=0 to 20 do
 let start=if k=0 then t else Unix.gettimeofday() in
 let a=run k in let ms=(Unix.gettimeofday()-.start)*.1000. in
 assert(a=(if k mod 2=0 then baseline else edited));
 Printf.printf "time,%d,%s,%d,%.6f\n" rep kind k ms done
let ()=for r=0 to 15 do for i=0 to 2 do bench r [|"fresh";"manual";"adapton"|].((r+i)mod 3) done done
