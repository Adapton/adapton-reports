(* A persistent candidate tree. Retain each input split when both sides survive.
   Contract unary gaps. No recursive subproblem returns a hull. *)
type candidates = E | Block of int array | Fork of candidates * candidates
let join l r=match l,r with E,t|t,E->t|_->Fork(l,r)
let owner=Array.make n 0
let slots:int cell array ref=ref [||]
let make_input ()=
 let ranges=ref [] and lo=ref 1 in
 for i=2 to n-1 do
  if i=n-1 || boundary i then(ranges:=(!lo,i):: !ranges;lo:=i)
 done;
 let ranges=Array.of_list(L.rev !ranges)in
 slots:=Array.mapi(fun j(l,r)->Array.fill owner l (r-l)j;
   cell(Symbol.tag names.(l)"omit")(-1))ranges;
 let len=Array.length ranges in
 let rec tree lo hi depth=
  if hi=lo+1 then let l,r=ranges.(lo)in Block(Array.init(r-l)((+)l)),depth
  else(
    let gap=ref(lo+1)in
    for j=lo+2 to hi-1 do
     if Symbol.level names.(fst ranges.(j))>=Symbol.level names.(fst ranges.(!gap))then gap:=j
    done;
    let a,x=tree lo !gap(depth+1)in let b,y=tree !gap hi(depth+1)in Fork(a,b),max x y)in
 let t,depth=tree 0 len 0 in
 t,len,Array.fold_left(fun m(l,r)->max m(r-l))0 ranges,depth

let scanned=ref 0 and merged=ref 0
let rec split a p b skip t=match t with
 |E->E,E
 |Fork(x,y)->let l,r=split a p b skip x in let u,v=split a p b skip y in join l u,join r v
 |Block xs->
   let n=Array.length xs in
   let buf=Array.make n 0 and l=ref 0 and r=ref n in
   Array.iter(fun i->if i<>skip && i<>p then(
     if turn a p i>0. then(buf.(!l)<-i;incr l)
     else if turn p b i>0. then(decr r;buf.(!r)<-i)))xs;
   let left=if !l=0 then E else if !l=n then t else Block(Array.sub buf 0 !l)in
   let right=if !r=n then E else if !r=0 then t else Block(Array.init(n- !r)(fun i->buf.(n-1-i)))in
   left,right
(* With one missing ID, the best two static candidates suffice. Only the
   champion's membership can affect this choice. If absent, no other ID is. *)
let winner a b t=
 let best=ref(-1)and second=ref(-1)and high=ref 0. and low=ref 0. in
 let rec scan=function
 |E->()|Fork(l,r)->scan l;scan r
 |Block xs->Array.iter(fun i->
    let z=turn a b i in
    if z> !high then(second:= !best;low:= !high;best:=i;high:=z)
    else if z> !low then(second:=i;low:=z))xs in
 scan t;let i= !best in assert(i>=0);
 if get_eq !slots.(owner.(i)) i then !second,i else i,-1

(* A cons owns its right continuation before the left descent. The next slot
   inside a chunk is private. At a cut the pivot symbol names the suspension. *)
type task = Hull of int*int*candidates | Cons of (int*Symbol.t)*task list
let push a b tree rest=match tree with E->rest|_->Hull(a,b,tree)::rest
let nil ()=None
let rec produce stack=
 let buf=Dynarray.create()in
 let pack next=let chunk=Dynarray.to_array buf in Some{name=snd chunk.(0);chunk;next}in
 let rec advance=function
 |[]->if Dynarray.is_empty buf then None else pack(thunk(Symbol.text "end")nil())
 |Hull(a,b,t)::rest->
    let p,skip=winner a b t in
    if p<0 then advance rest else(
     let l,r=split a p b skip t in
     let mid=Cons((p,names.(p)),push p b r rest)in
     advance(push a p l [mid]))
 |[Cons((_,s)as item,tail)]as todo->
    if not(Dynarray.is_empty buf)&&chunk_boundary s height_level
    then pack(thunk(Symbol.tag s "more")produce todo)
    else(Dynarray.add_last buf item;advance tail)
 |_->assert false
 in advance stack
let start t=
 let b=n-1 in
 let u,l=split 0 b 0 (-1)t in
 let close=Cons((0,Symbol.tag names.(0)"close"),[])in
 let right=Cons((b,names.(b)),push b 0 l [close])in
 produce [Cons((0,names.(0)),push 0 b u [right])]
let demand h=chunk_stream_tree(force h)
let build ()=
 let t,len,longest,depth=make_input()in
 let h=thunk(Symbol.text "head")start t in
 let root=thunk(Symbol.text "demand")demand h in
 (fun i undo->put !slots.(owner.(i))(if undo then -1 else i)),(fun()->force root),len,longest,depth
