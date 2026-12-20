open Adapton
open Index
module R=Stdlib.Random.State
module L=Stdlib.List
let mode=Sys.argv.(1)
let trace=mode="trace" and timed=mode="time" and counts=mode="count"
let generate n k seed =
 let rng=R.make [|seed|] and edits=R.make[|seed;71|] in
 let keys=Array.init n Symbol.nat in
 let points=Array.mapi(fun id s->let x=R.int rng 65536 in let y=R.int rng 65536 in
  {id;x;y;mark=Symbol.whole_level(Symbol.tag s "spatial")>=k})keys in
 let ids=Array.init n Fun.id in
 let schedule=Array.init(min 64 n)(fun i->let j=i+R.int edits(n-i)in
  let u=ids.(j)in ids.(j)<-ids.(i);u)in
 keys,points,schedule
let fresh n src =
 let owner=Array.make n None and first=ref None and len=ref n in
 let rec prep=function
 |Chunk(_,xs)->let slot=ref(-1)in first:=Some xs.(0);
   Array.iteri(fun i p->owner.(p.id)<-Some(slot,i))xs;
   (fun buf offset->
    let m=Array.length xs in
    if !slot<0 then (Array.blit xs 0 buf offset m;offset+m)
    else (Array.blit xs 0 buf offset !slot;
      Array.blit xs (!slot+1) buf (offset+ !slot) (m- !slot-1);offset+m-1))
 |Pair(_,a,b)->let l=prep a and r=prep b in fun buf offset->r buf (l buf offset) in
 let gather=prep src in
 (fun id remove->let s,i=Option.get owner.(id)in len:=(if remove then n-1 else n);s:=if remove then i else -1),
 (fun()->let buf=Array.make !len (Option.get !first)in let actual=gather buf 0 in assert(actual= !len);classify 15 buf)
let log tree out =
 assert(!e.stack=[]);
 let file=open_out_gen[Open_creat;Open_append;Open_text]0o644 "layout.txt"in
 let name c=Symbol.to_string(cell_name c) in
 let row c s=Printf.fprintf file "%s %s\n"(name c)s in
 let ids a=String.concat ","(Array.to_list(Array.map(fun p->string_of_int p.id)a))in
 let rec input c=match Option.get(peek c)with
 |T.Element(_,b)->row c(ids(active b))
 |T.Binary{left;right;_}->row c(name left^" "^name right);input left;input right
 |_->assert false in
 let rec output c=match Option.get(peek c)with
 |Points a->row c(ids a)
 |Children cs->row c(String.concat " "(Array.to_list(Array.map(function None->"-"|Some c->name c) cs)));Array.iter (Option.iter output) cs in
 Printf.fprintf file "@\n";input tree;output out;close_out file
let trial n k seed rep inc =
 let keys,points,schedule=generate n k seed in
 if trace && Array.length Sys.argv>2 then schedule.(0)<-int_of_string Sys.argv.(2);
 let last=if trace||mode="smoke"then 2 else 128 in
 let times=Array.make(last+1)0. in
 set_mode(if trace then History else if counts then Performance else Timing);Gc.full_major();
 let start=Sys.time()in
 let src=source keys points k in
 let edit,ask,inspect=if inc then (
  let f,g,t=incremental n src in let result=ref None in
  f,(fun()->result:=Some(g())),(fun()->let c=Option.get !result in
    if trace then (Observe.capture();log t c);
    let actual=range(0,0,65536,c)(7000,11000,41000,58000) in
    export c,actual))
 else (let f,g=fresh n src in let result=ref None in
  f,(fun()->result:=Some(g())),(fun()->Option.get !result,[])) in
 for step=0 to last do
  let id=if step=0 then -1 else schedule.((step-1)/2) and remove=step mod 2=1 in
  if counts then(reset_stats();signals:=0;readers:=0;checks:=0);
  if step>0 then edit id remove;
  ask();times.(step)<-(Sys.time()-.start)*.1e6;
  if counts then(let s=stats() in Printf.printf "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n" n k seed step id !signals !readers !checks s.reevaluations s.misses s.puts s.forces)
  else if not timed then (
   let got,hits=inspect()in
   let raw=active(points,if remove then id else -1)in
   assert(got=classify 15 raw);
   if inc then assert(L.sort compare hits=(Array.to_list raw |> L.filter_map(fun p->
    if p.x>=7000 && p.y>=11000 && p.x<41000 && p.y<58000 then Some p.id else None)));
   if step=0 then (
    let rec sizes=function Bucket(_,a)->[Array.length a]|Fork q->Array.to_list q|>L.concat_map sizes in
    let rec lens=function Chunk(_,a)->[Array.length a]|Pair(_,a,b)->lens a@lens b in
    let summary xs=Printf.sprintf "%d/%d"(L.length xs)(L.fold_left max 0 xs) in
    Printf.eprintf "%d K%d %d first %d input %s output %s\n" n k seed schedule.(0)(summary(lens src))(summary(sizes got))))
 done;
 if timed then(Printf.printf "%d,%d,%d,%d,%b" n k seed rep inc;Array.iter(Printf.printf ",%.0f")times;print_newline());
 if trace then(
  let file=open_out_gen[Open_append;Open_text]0o644 "layout.txt"in
  Array.iter(fun p->Printf.fprintf file "%d %d %d %b\n"p.id p.x p.y p.mark)points;close_out file;
  print_endline(History.to_json(history())))
let ()=if trace||mode="smoke"then trial 24 2 12345 1 true else
 L.iter(fun k->L.iter(fun seed->for rep=1 to (if timed then 3 else 1)do
  if timed then(let first=(rep+seed)mod 2=0 in trial 10000 k seed rep first;trial 10000 k seed rep (not first))
  else (trial 10000 k seed rep true;if mode="check"then trial 10000 k seed rep false) done)[12345;12346;12347])[7;8;9;10]
