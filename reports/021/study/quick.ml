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

(* Directed area > best. A test captures a scalar bound on the y cell.
   Coordinate differences and all products fit in signed 63-bit integers. *)
let above test ((x,y),(u,v)) i best =
 let dx=u-x and c= !cells.(i) in
 let z=best+dx*y+(v-y)*(i-x) in
 if not test then dx*get c>z
 else if dx>0 then get_gt c (floor z dx)
 else get_lt c (-floor z (-dx))

(* One input traversal, two output trees. Test both directed lines in order.
   With opposite lines this is also the initial hemisphere split. *)
let classify ((test,l,r),chunk) =
 let a=ref [] and b=ref [] in
 Array.iter (fun ((_,i) as item)->
   if above test l i 0 then a:=item:: !a
   else if above test r i 0 then b:=item:: !b) chunk;
 Array.of_list(L.rev !a),Array.of_list(L.rev !b)

let champion ((test,((a,b) as line)),chunk) =
 let winner=ref (-1,0) in
 Array.iter (fun (_,i)->
   if above test line i (snd !winner) then
    winner:=i,cross a b (point i)) chunk;
 !winner

let rec reduce (arg,t) = match get t with
 |Empty->(-1,0)
 |Element(s,xs)->memo (Symbol.tag s "leaf") champion (arg,xs)
 |Binary{symbol;left;right;_}->
   let a=memo (Symbol.tag symbol "before") reduce (arg,left) in
   let b=memo (Symbol.tag symbol "after") reduce (arg,right) in
   if snd a>=snd b then a else b

type output = Nil | Cons of (int*int) * output cell
let tail i : output cell = cell_at (Symbol.tag names.(i) "next")
let head : output cell = cell_at (Symbol.text "head")
let last : output cell = cell_at (Symbol.text "end")
let segment (x,_) (u,_) = Symbol.call (Symbol.tag names.(x) "to") names.(u)

(* The left call writes up to mid. The right call owns mid's tail.
   Only the consumer reads the output cells. *)
let rec emit (test,a,b,tree,dest,rest) =
 match tree with
 |None->put dest rest
 |Some t->
   let s=segment a b in
   let i,_=within_space (Symbol.tag s "max")
      (fun ()->reduce ((test,(a,b)),t)) in
   assert(i>=0);
   let p=point i in
   let next=tail i in
   let mid=Cons(p,next) in
   let l,r=split_filter ~space:(Symbol.tag s "split") classify
       (test,(a,p),(p,b)) t in
   memo (segment a p) emit (test,a,p,l,dest,mid);
   memo (segment p b) emit (test,p,b,r,next,rest)

let solve (test,t) =
 let a=point 0 in let b=point(n-1) in
 let u,d=split_filter ~space:(Symbol.text "hemi") classify
    (test,(a,b),(b,a)) t in
 put head (Cons(a,tail 0));
 memo (segment a b) emit (test,a,b,u,tail 0,Cons(b,tail(n-1)));
 memo (segment b a) emit (test,b,a,d,tail(n-1),Cons(a,last));
 put last Nil

let rec collect acc c=match get c with
 |Nil->L.rev acc
 |Cons(p,next)->collect (p::acc) next

(* Plain QuickHull on arrays and lists, with the same closed order and ties. *)
let fresh ys =
 let pt i=i,ys.(i) in
 let rec go a b xs rest=match xs with
 |[]->rest
 |first::others->
   let p=L.fold_left(fun p q->if cross a b q>cross a b p then q else p) first others in
   let l=ref [] and r=ref [] in
   L.iter(fun q->if cross a p q>0 then l:=q:: !l
       else if cross p b q>0 then r:=q:: !r) xs;
   go a p (L.rev !l) (p::go p b (L.rev !r) rest) in
 let a=pt 0 and b=pt(n-1) and l=ref [] and r=ref [] in
 for i=n-2 downto 1 do
   let p=pt i in let z=cross a b p in
   if z>0 then l:=p:: !l else if z<0 then r:=p:: !r
 done;
 a::go a b !l (b::go b a !r [a])

let chunks=ref 0 and longest=ref 0
let setup test y=
 cells:=Array.mapi(fun i v->cell (Symbol.tag names.(i) "y") v)y;
 let items=Array.init (n-2)(fun i->names.(i+1),i+1) in
 let leaves=chunk_input items k in
 chunks:=Array.length leaves;
 longest:=Array.fold_left(fun m (_,xs)->max m (Array.length xs)) 0 leaves;
 let t=Option.get(from_list(List.of_array leaves)) in
 thunk (Symbol.text "root") solve (test,t)
let answers=Array.map(fun l->l@[L.hd l]) expected
let run rep alg =
 set_mode(if rep=0 then Performance else Timing);
 reset_stats(); cells:=[||]; chunks:=0;longest:=0;Gc.full_major();
 let y=Array.copy initial and task=ref None in
 let query ()=match !task with
 |None->fresh y
 |Some r->force r;collect [] head in
 let times=Array.make (edits+1) 0. in
 let t0=Sys.time() in
 if alg<>"fresh" then task:=Some(setup (alg="test") y);
 let a=query() in let t1=Sys.time() in
 times.(0)<-t1-.t0; assert(a=answers.(0));reset_stats();
 let t2=Sys.time() in
 for e=1 to edits do
   let i,v=changes.(e-1) in
   (if alg="fresh" then y.(i)<-v else put !cells.(i) v);
   let ans=query() in
   times.(e)<-times.(0)+.(Sys.time()-.t2);
   if ans<>answers.(e) then failwith(Printf.sprintf "wrong hull %s at %d" alg e)
 done;
 let t3=Sys.time() in let s=stats() in
 if rep>0 then begin
   Printf.eprintf "%d,%d,%s,%d,%d,%s" seed n scenario k rep alg;
   Array.iter(fun t->Printf.eprintf ",%.0f" (t*.1e6)) times;
   Printf.eprintf "\n%!"
 end;
 Printf.printf "%d,%d,%s,%d,%d,%s,%.0f,%.0f,%d,%d,%d,%d,%d,%d,%d,%d\n%!"
 seed n scenario k rep alg ((t1-.t0)*.1e6) ((t3-.t2)*.1e6) s.edge_signals
 s.reevaluations s.misses s.repair_checks s.gets s.puts !chunks !longest
let ()=for rep=0 to 5 do for j=0 to 2 do
 run rep [|"fresh";"exact";"test"|].((j+rep)mod 3)
done done
