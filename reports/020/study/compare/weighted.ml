(* Weighted fork experiment. Weight IDs are tiles or directed arcs. *)
open Engine
let seed=int_of_string Sys.argv.(1)
let k=int_of_string Sys.argv.(2)
let arc=Sys.argv.(3)="arc"
let level=int_of_string Sys.argv.(4)
let edits=128
let w=14*k and h=16*k
let n=w*h
let start=w/2 and goal=6*k*w+10*k
let man a b=abs(a/w-b/w)+abs(a mod w-b mod w)
let neighbors u f=
 if u>=w then f(u-w);
 if u mod w<w-1 then f(u+1);
 if u<n-w then f(u+w);
 if u mod w>0 then f(u-1)
let mask=In_channel.with_open_text "../snapshots.txt" (fun f->
 Stdlib.List.find_map(fun l->match String.split_on_char ' ' l with
 |[a;"0";_;_;s] when int_of_string a=seed->Some s|_->None)(In_channel.input_lines f)|>Option.get)
let base=Array.init n(fun i->mask.[(i/w mod 16)*14+i mod w mod 14]<>'#')
let ()=Stdlib.List.iter(fun u->base.(u)<-true)[start;goal;start+1;start+w;goal-1;goal-w;(h-1)*w;(h-1)*w+1]
(* Two chambers separated by a diagonal wall, connected only at the
   opposite corners. Open the perimeter to ensure two equal-length routes. *)
let ()=for u=0 to n-1 do
 let x=u mod w-start and y=u/w in
 if x<0 || x>3*k || y>6*k then base.(u)<-false
 else if x=0 || x=3*k || y=0 || y=6*k then base.(u)<-true
 else if x=min (3*k-1) ((y+1)/2) then base.(u)<-false
done
let index u v=if not arc then v else 4*u+(if v=u-w then 0 else if v=u+1 then 1 else if v=u+w then 2 else 3)
let ids=Array.make (if arc then n*4 else n) (-1)
let size=ref 0
let ()=Array.iteri(fun u ok->if ok then neighbors u(fun v->if base.(v) && ids.(index u v)<0 then
 (ids.(index u v)<- !size;incr size))) base
let rng=Random.State.make [|seed|]
let initial=Array.init !size(fun _->1+Random.State.int rng 8)
let changes=let a=Array.copy initial in Array.init edits(fun _->
 let i=Random.State.int rng !size in let v=1+(a.(i)+Random.State.int rng 7) mod 8 in a.(i)<-v;i,v)
let names=Array.init !size(fun i->Symbol.tag(Symbol.nat i)"cost")
let boundary=Array.init n(fun u->Symbol.whole_level(Symbol.nat u)>=level)
let pages=Array.init n(fun u->Symbol.whole_level(Symbol.tag(Symbol.nat u)"page")>=5)
let page_of=Array.make n 0
let first=let a=ref[0] and j=ref 0 in for u=1 to n-1 do
 if pages.(u) then (incr j;a:=u:: !a);page_of.(u)<- !j done;Array.of_list(Stdlib.List.rev !a)
let m=Array.length first
let length i=(if i+1=m then n else first.(i+1))-first.(i)
let span_name j=if j<0 then Symbol.text "begin" else Symbol.tag(Symbol.nat j)"after"
let root=Symbol.text "root"
let cells : int cell array ref=ref [||]
let use_test=ref false
let enter i limit=
 let c= !cells.(i) in
 if !use_test && limit<=8 && not(get_lt c limit) then 0 else get c
module Q=Set.Make(struct type t=int*int*int let compare=Stdlib.compare end)
let initial_q=Q.singleton(man start goal,0,start)
let astep cost read write q =
 let ((_,d,u) as elt)=Q.min_elt q in
 let q=ref(Q.remove elt q) and code=read u in
 if code/n=d then (
 if u=goal then raise Exit else
 neighbors u(fun v->if base.(v) then (
 let limit=read v/n-d in
 if limit>1 then (
 let z=cost ids.(index u v) limit in
 if z>0 && z<limit then (
 write v ((d+z)*n+(if d=0 then v else code mod n));
 q:=Q.add(d+z+man v goal,d+z,v) !q)))));
 !q
let fresh_a open_tile =
 let best=Array.make n max_int in best.(start)<-0;
 let step=astep open_tile (Array.get best) (Array.set best) in
 let rec go q=if Q.is_empty q then (-1,-1) else go(step q) in
 try go initial_q with Exit->best.(goal)/n,best.(goal) mod n
type 'a result=Done of (int*int) | Next of 'a
let flat_span (j,tag,q0,t)=
 let cache=Array.copy t and dirty=Array.make m false in
 let page i=cache.(i) in
 let read u=let i=page_of.(u) in (page i).(u-first.(i)) in
 let write u code=let i=page_of.(u) in
 if not dirty.(i) then (dirty.(i)<-true;cache.(i)<-Array.copy(page i));
 (page i).(u-first.(i))<-code in
 if j<0 then write start 0;
 let step=astep enter read write in
 let rec go q=if Q.is_empty q then Done(-1,-1) else
 let _,d,u=Q.min_elt q in
 let cut=boundary.(u) && read u/n=d in
 let q=step q in
 if cut then Next(u,q,cache)
 else go q in
 try go q0 with Exit->Done(read goal/n,read goal mod n)
let flat_search t=
 let rec go j (q,t)=let tag=span_name j in
 match memo tag flat_span (j,tag,q,t) with
 |Done a->a|Next(u,q,t)->go u (q,t) in go (-1) (initial_q,t)
let expected=let a=Array.copy initial in Array.init (edits+1)(fun e->
 if e>0 then (let i,v=changes.(e-1) in a.(i)<-v);
 fresh_a(fun i _->a.(i)))
let run rep alg=
 set_mode(if rep=0 then Performance else Timing);reset_stats();cells:=[||];Gc.full_major();
 let data=Array.copy initial and task=ref None in
 use_test:=alg="test";
 let t=Sys.time() in
 if alg<>"fresh" then (
 cells:=Array.mapi(fun i w->cell names.(i) w)data;
 task:=Some(thunk root flat_search (Array.init m(fun i->Array.make(length i)max_int))));
 let ask()=match !task with None->fresh_a(fun i _->data.(i))|Some r->force r in
 let a=ask() in let t1=Sys.time() in
 assert(a=expected.(0));reset_stats();
 let t2=Sys.time() in
 for e=1 to edits do
 let i,v=changes.(e-1) in
 (if alg="fresh" then data.(i)<-v else put !cells.(i) v);
 let ans=ask() in assert(ans=expected.(e))
 done;
 let t3=Sys.time() in let s=stats() in
 Printf.printf "%d,%d,%s,%d,%d,%s,%.0f,%.0f,%d,%d,%d,%d,%d,%d\n%!" seed k Sys.argv.(3) level rep alg
 ((t1-.t)*.1e6) ((t3-.t2)*.1e6) s.edge_signals s.reevaluations s.misses s.repair_checks s.gets s.readers_scanned
let ()=for rep=0 to 7 do for j=0 to 2 do run rep [|"fresh";"exact";"test"|].((j+rep)mod 3) done done
