(* Tree-pivot QuickHull variant, integer points with fixed distinct x in order. *)
open Engine
open Level_tree
module L=Stdlib.List
let seed=int_of_string Sys.argv.(1)
let n=int_of_string Sys.argv.(2)
let scenario=Sys.argv.(3)
let k=int_of_string Sys.argv.(4)
let edits=128
let rng=Random.State.make [|seed|]
let sample ()=Random.State.int rng 20001 - 10000
let initial=Array.init n(fun _->sample())
let changes=let ys=Array.copy initial in Array.init edits(fun e->
 let i=1+Random.State.int rng (n-2) in
 let y=match scenario with
 |"small"->ys.(i)+(if e mod 2=0 then 1 else -1)
 |"jump"->let z=sample() in if z=ys.(i) then z+1 else z
 |"extreme"->(if e mod 2=0 then 1 else -1)*(12000+e)
 |_->assert false in ys.(i)<-y;i,y)
let names=Array.init n Symbol.nat
let cells : int cell array ref=ref [||]
let point i=i,get !cells.(i)
let cross (x,y) (u,v) (i,j)=(u-x)*(j-y)-(v-y)*(i-x)
(* Independent gift wrapping, with the farther endpoint winning a tie. *)
let wrap ys=
 let pt i=i,ys.(i) in
 let dist i j=let d=ys.(i)-ys.(j) in (i-j)*(i-j)+d*d in
 let rec go i acc=
  let best=ref(if i=0 then 1 else 0) in
  for j=0 to n-1 do
   let c=cross (pt i) (pt !best) (pt j) in
   if c>0 || (c=0 && dist i j>dist i !best) then best:=j
  done;
  let acc=pt i::acc in if !best=0 then L.rev acc else go !best acc
 in go 0 []
let expected=let y=Array.copy initial in Array.init (edits+1)(fun e->
 if e>0 then(let i,v=changes.(e-1) in y.(i)<-v);wrap y)
(* Both coordinate differences and products fit in an OCaml 63-bit int. *)
let floor a b=let q=a/b in if a mod b<0 then q-1 else q
let side test upper (x,y) (u,v) i =
 let b=u-x in
 let num=y*b+(v-y)*(i-x) in
 let c= !cells.(i) in
 if not test then (if upper then get c*b>num else get c*b<num)
 else if upper then get_gt c (floor num b) else get_lt c (-floor (-num) b)

(* One pass. A survivor keeps its identity, never a stale coordinate. *)
let kernel ((test,hemi,a,p,b),chunk)=
 let left=ref [] and right=ref [] in
 Array.iter(fun ((_,i) as item)->
  if hemi=0 then (
   if side test true a b i then left:=item:: !left
   else if side test false a b i then right:=item:: !right)
  else if i<fst p then (
   if side test (hemi>0) a p i then left:=item:: !left)
  else if i>fst p && side test (hemi>0) p b i then right:=item:: !right
 ) chunk;
 Array.of_list(L.rev !left),Array.of_list(L.rev !right)
let rec first t=match get t with
 |Element(_,xs)->snd xs.(0)
 |Binary{left;_}->first left
 |Empty->assert false
let pivot t=match get t with
 |Binary{right;_}->first right
 |Element(_,xs)->
   (* Inside one chunk, recover the highest surviving gap. *)
   let j=ref(if Array.length xs=1 then 0 else 1) in
   for i=2 to Array.length xs-1 do
    if Symbol.level(fst xs.(i))>=Symbol.level(fst xs.(!j)) then j:=i
   done;snd xs.(!j)
 |Empty->assert false
let append id l r=match l,r with
 |None,t|t,None->t
 |Some left,Some right->
  Some(cell id (Binary{symbol=id;level=Symbol.level id;left;right}))
let rec chain (test,h,a,b,t)=
 let i=pivot t in let p=point i in
 let s=Symbol.tag names.(i) (if h>0 then "upper" else "lower") in
 let l,r=split_filter ~space:s kernel (test,h,a,p,b) t in
 let child tag a b=function None->None|Some x->
  memo (Symbol.tag s tag) chain (test,h,a,b,x) in
 let left=child "left" a p l in
 let right=child "right" p b r in
 let mid=Some(cell (Symbol.tag s "point") (Element(s,p))) in
 append (Symbol.tag s "join") (append (Symbol.tag s "joinL") left mid) right
let push h stack p=
 let rec pop=function b::a::tail when h*cross a b p>=0->pop(a::tail)|s->s in
 stack:=p::pop !stack
let combine a b upper lower=
 let half h visit=let s=ref[a] in visit(push h s);push h s b;L.tl !s in
 let u=half 1 upper in let d=half (-1) lower in
 L.rev_append u (b::L.rev(L.tl(L.rev d)))
let rec visit f t=match get t with
 |Empty->()|Element(_,p)->f p
 |Binary{left;right;_}->visit f left;visit f right
let solve (test,t)=
 let a=point 0 in let b=point(n-1) in
 let u,d=split_filter ~space:(Symbol.text "baseline") kernel (test,0,a,a,b) t in
 let half h tree f=match tree with None->()|Some x->
  Option.iter (visit f) (memo (Symbol.text(if h=1 then "top" else "bottom")) chain (test,h,a,b,x)) in
 combine a b (half 1 u) (half (-1) d)
let fresh y=
 let each f=for i=1 to n-2 do f(i,y.(i)) done in
 combine (0,y.(0)) (n-1,y.(n-1)) each each
let setup test y=
 cells:=Array.mapi(fun i v->cell (Symbol.tag names.(i) "y") v)y;
 let items=Array.init (n-2)(fun i->names.(i+1),i+1) in
 let t=Option.get(from_list(List.of_array(chunk_input items k))) in
 thunk (Symbol.text "root") solve (test,t)
let run rep alg=
 set_mode(if rep=0 then Performance else Timing);reset_stats();cells:=[||];Gc.full_major();
 let data=Array.copy initial and task=ref None in
 let t=Sys.time() in
 if alg<>"fresh" then task:=Some(setup (alg="test") data);
 let ask()=match !task with None->fresh data|Some r->force r in
 let a=ask() in let t1=Sys.time() in
 assert(a=expected.(0));reset_stats();
 let t2=Sys.time() in
 for e=1 to edits do
 let i,v=changes.(e-1) in
 (if alg="fresh" then data.(i)<-v else put !cells.(i) v);
 let ans=ask() in assert(ans=expected.(e))
 done;
 let t3=Sys.time() in let s=stats() in
 Printf.printf "%d,%d,%s,%d,%d,%s,%.0f,%.0f,%d,%d,%d,%d,%d,%d\n%!" seed n scenario k rep alg
 ((t1-.t)*.1e6) ((t3-.t2)*.1e6) s.edge_signals s.reevaluations s.misses s.repair_checks s.gets s.readers_scanned
let ()=for rep=0 to 7 do for j=0 to 2 do run rep [|"fresh";"exact";"test"|].((j+rep)mod 3) done done
