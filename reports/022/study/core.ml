open Adapton
open Tc
let emit name seed inc xs =
 Printf.printf "%s,%d,%b" name seed inc;
 Array.iter(fun t->Printf.printf ",%.3f"(1e6*.t))xs;print_newline()
let trial name seed len f =
 for j=0 to 1 do
 let inc=(j=seed mod 2)in
 set_mode Timing;Gc.full_major();
 let ts=Array.make len 0. in
 let t=Sys.time()in
 f inc (fun i->ts.(i)<-Sys.time()-.t);
 emit name seed inc ts done
let lists seed sort tree_mode remove =
 let n=10000 and rng=Stdlib.Random.State.make [|seed|]in
 let idx=Array.init n Fun.id in
 let edits=Stdlib.List.init 128(fun i->
 let j=i+Stdlib.Random.State.int rng (n-i)in
 let p=idx.(j)in idx.(j)<-idx.(i);
 p,(if remove then None else Some(Stdlib.Random.State.int rng (137*n))))in
 let a=Array.map snd(Random.generate_random_input seed n)in
 trial (if remove then "remove" else if sort then if tree_mode then "st" else "sl" else if tree_mode then "lt" else "ll") seed 129(fun inc mark->
 if inc then (let j=ref 0 in Ltbench.program ~sort ~tree_mode n 7 seed edits ~step:(fun _ _ _->mark !j;incr j))
 else(
 let ask j=let b=if remove then Array.of_list(Stdlib.List.filter((<=)0)(Array.to_list a))else Array.copy a in
 if sort then Array.stable_sort Int.compare b;ignore(Sys.opaque_identity b);mark j in
 ask 0;Stdlib.List.iteri(fun j (p,x)->a.(p)<-Option.value ~default:(-1)x;ask(j+1))edits))
let checkers seed variant =
 let n=2500 in
 let defs=program true n in
 trie_depth:=(if variant="shallow"then Some(max 0(H.depth_for(2*n)-3))else None);
 trial variant seed 73(fun inc mark->
 let update=if not inc then(let ask _=ignore(Sys.opaque_identity(fresh defs))in ask 0;ask)
 else if variant="direct"then(
 let lp=Loop.make ~name:(Symbol.text "defs") ~k:4 (Array.map(fun(x,e)->Symbol.text("def-"^x),(x,e))defs) ~init:TUnknown direct_step in
 ignore(Loop.run lp);fun i->Loop.replace lp i defs.(i);ignore(Loop.run lp))
 else(let r=setup ~k:4 defs in fun i->edit r i(snd defs.(i)))in
 mark 0;for j=0 to 71 do
 let i=[|0;n/2;n-1|].(j/3 mod 3)in
 defs.(2*i)<-fst defs.(2*i),edit_exp i [|"same";"new";"orig"|].(j mod 3);
 update (2*i);mark(j+1)done)
let scopes seed =
 let states=Array.map(fun s->Array.init 6(fun i->Char.code s.[i]-48))[|"104006";"124006";"104206";"104306";"104356";"104056";"004056";"104056";"104006";"704006";"104006"|]in
 trial "scope" seed 11(fun inc mark->
 let init=((0,0),(0,0,0,0))in
 if inc then(let lp=Loop.make ~name:(Symbol.text "scope") ~k:0 ~init (Array.mapi(fun i d->slot i,d)states.(0))scope_step in
 Array.iteri(fun j a->if j>0 then Array.iteri(fun i d->if d<>states.(j-1).(i)then Loop.replace lp i d)a;
 ignore(Loop.run lp);mark j)states)
 else Array.iteri(fun j a->let id=ref 0 and ty=ref 0 in
 ignore(Sys.opaque_identity(Array.map(fun tag->let cost=if !ty=1 then 0 else 1 in
 match tag with
 |0|7->tag,0,0,0
 |1|2|3->id:=min 2 tag;ty:=(if tag=3 then 2 else 1);tag,0,0,100*(!ty-1)
 |4->tag,!id,!id,2*cost
 |5->let old= !id in id:=3;ty:=1;tag,old,0,cost
 |_->tag,!id,0,(if !id=0 then 301 else (!ty-1)*100))a));mark j)states)
let ()=
 for seed=12345 to 12347 do
 Stdlib.List.iter(fun t->lists seed false t false;lists seed true t false)[false;true];
 lists seed true false true;
 Stdlib.List.iter(checkers seed)["trie";"shallow";"direct"]done;
 for i=1 to 101 do scopes i;
 rename "F,0.0,0.1,1.0,F,I,1.0,5.3" 0 "3,0,3,1,0" "-";
 rename "F,0.0,1.0,2.0,0.0,1.2,5.0,1.4,2.4,3.1,2.8,3.0,0.1,I,I,7.4,10.5" 2 "3,5,7,10,8" "-" done
