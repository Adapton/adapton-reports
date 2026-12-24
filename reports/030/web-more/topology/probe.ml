let generate seed n =
 let state=ref (Int64.of_int seed) in
 Array.init n (fun i ->
   state:=Int64.rem (Int64.logand (Int64.mul !state 48271L) 0xffffffffL) 0x7fffffffL;
   i+1, Int64.to_int !state mod (n*137))
(* One immutable array per symbol chunk, with one optional missing slot.
   The identity of the chunk survives even when its first item is absent. *)
open Adapton
module T=Level_tree
module L=Stdlib.List
type item = (int * int) * Symbol.t
type block = int * item array
let reverse (missing,a) =
 let n=Array.length a in
 Array.init (if missing<0 then n else n-1) (fun i->
  let j=n-1-i in a.(if missing>=0 && j<=missing then j-1 else j))
let trial n k seed =
 let raw=Array.mapi(fun i (_,x)->(i,x),Symbol.nat i)(generate seed n) in
 assert(Array.length Sys.argv=66);
 let positions=Array.init 64 (fun j->int_of_string Sys.argv.(j+2)) in
 set_mode Performance;
 let owner=Array.make n (0,0) and blocks=ref [] and first=ref 0 and count=ref 0 in
 for j=1 to n do
  if j=n || T.chunk_boundary(snd raw.(j)) k then (
   let a=Array.sub raw !first (j- !first)in
   Array.iteri(fun i _->owner.(!first+i)<-(!count,i))a;
   blocks:=(snd a.(0),(-1,a)):: !blocks;incr count;first:=j)
 done;
 let chunks=Array.of_list(L.rev !blocks)in
 let rec balanced a b = if b-a=1 then [0] else
   let mid=(a+b)/2 in L.map succ (balanced a mid @ balanced mid b) in
 let depths=Eager.fold_shape chunks (fun _->[0]) (fun _ l r->L.map succ (l@r)) in
 let mean ds=let a=Array.of_list ds in
   float(Array.fold_left(fun sum p->sum+a.(fst owner.(p)))0 positions)/.64. in
 let calls=ref 0 and items=ref 0 and expected=ref 0 in
 let current=ref None and unchanged=ref 0 in
 let measured ((_,a) as b) =
   (match !current with Some target when target!=a -> incr unchanged | _ -> ());
   incr calls;let a=reverse b in items:= !items+Array.length a;a in
 let edit,ask,inspect=Eager.build measured chunks in
 ask();calls:=0;items:=0;
 Array.iter(fun p->
   let j,i=owner.(p) in
   current:=Some(snd(snd chunks.(j)));
   expected:= !expected+2*Array.length(snd(snd chunks.(j)))-1;
   edit j i; ask();edit j (-1);ask()) positions;
 assert(Array.concat (L.map snd (inspect()))=Array.init n(fun i->raw.(n-1-i)));
 assert(!calls - !unchanged = 128);
 Printf.printf "%d %d %.3f %.3f %d %d %d\n" seed !count (mean(balanced 0 !count)) (mean depths) !calls !items !expected
let ()=trial 50000 10 (int_of_string Sys.argv.(1))
