open Adapton
module L = Stdlib.List
external clock_ns : unit -> int = "clock_ns"
let tc = Sys.argv.(1)="type"
let rec merge a b = match a,b with
| [],l | l,[] -> l
| x::xs,y::ys -> if x<=y then x::merge xs b else y::merge a ys
let combine a b = if tc then (if a=b then a else [2]) else merge a b
let () =
  set_mode Timing;
  let xs = Array.init 8 (fun i -> if tc then 0 else i+10) in
  let c = Array.mapi (fun i x -> cell (Symbol.text ("x"^string_of_int i)) [x]) xs in
  let rec build i =
    let name = Symbol.text ("t"^string_of_int i) in
    if i>=4 then thunk name (fun (a,b)->let x=get a in combine x (get b)) (c.(2*i-8),c.(2*i-7))
    else let a=build (2*i) in thunk name (fun (a,b)->let x=force a in combine x (force b)) (a,build (2*i+1))
  in
  let root=build 1 in
  for i=0 to 10000 do
    let p=((i-1)/2) mod 8 in
    if i>0 then xs.(p)<-(if i mod 2=1 then 1 else if tc then 0 else p+10);
    let t=clock_ns () in
    if i>0 then put c.(p) [xs.(p)];
    let got=force root in
    let dt=clock_ns ()-t in
    if got<>(if tc then [if Array.mem 1 xs then 2 else 0] else L.sort compare (Array.to_list xs)) then failwith "wrong";
    if i>0 then Printf.printf "T %d\n" dt;
    if L.mem i [0;1;10;100;1000;10000] then (
      Gc.full_major ();
      let dead=ref 0 in
      ST.iter (fun (s:slot)->dead:= !dead+s.dead) !g.slots;
      let n,e=graph_size () in
      if e<>14 then failwith "unexpected edges";
      Printf.printf "C %d %d %d %d %d %.0f -1\n" i n e !dead ((Gc.stat ()).live_words*8) (Gc.allocated_bytes ()))
  done
