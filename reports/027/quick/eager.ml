type key=int*int
type span={winner:(int*key) option; data:piece}
and piece=Empty | Block of key array | Fork of Symbol.t*span*span
let block a p=if Array.length a=0 then {winner=None;data=Empty} else {winner=p;data=Block a}
let pair s a b=match a.data,b.data with
 | Empty,_->b | _,Empty->a
 | _->
    let winner=match a.winner,b.winner with
     | Some(i,(_,x)),Some(j,(_,y))->if (i,x)>(j,y) then a.winner else b.winner
     | Some _,_->a.winner|_->b.winner in
    {winner;data=Fork(s,a,b)}
let rec source (t,k)=match get t with
 |T.Element(s,b)->
   let v=Array.map(fun(sym,x)->match sym.Symbol.kind with Symbol.Nat i->x,i-1|_->assert false)b.base in
   Stdlib.List.iter(fun(j,x)->v.(j)<-x,snd v.(j))(Stdlib.List.rev b.updates);
   block v (if Symbol.whole_level s>=k then Some(Symbol.level s,v.(0))else None)
 |T.Binary{symbol=s;left;right;_}->
   let a=memo(Symbol.tag s "a") source (left,k) in
   let b=memo(Symbol.tag s "b") source (right,k) in pair s a b
 |_->assert false
let rec split_at_pivot (part,p)=match part.data with
 |Empty->assert false
 |Block v->
   Counters.add "work" (Array.length v);
   let a=Dynarray.create()and b=Dynarray.create()in
   Array.iter(fun x->if x<p then Dynarray.add_last a x else if x>p then Dynarray.add_last b x)v;
   let keep f=match part.winner with Some(_,x)when f x p->part.winner|_->None in
   block(Dynarray.to_array a)(keep (<)),block(Dynarray.to_array b)(keep (>))
 |Fork(s,l,r)->
   let a,b=memo(Symbol.tag s "l")split_at_pivot(l,p)in
   let c,d=memo(Symbol.tag s "r")split_at_pivot(r,p)in pair s a c,pair s b d
type answer=Chunk of key array|Pair of answer cell*answer cell
let rec solve (part,first,dest)=
 let node=match part.winner with
 | Some(_,p)->
   let pivot=Symbol.nat(snd p+1)in
   let a,b=within_space(Symbol.tag pivot "partition")(fun()->split_at_pivot(part,p))in
   let l=memo(Symbol.tag pivot "left")solve(a,first,Symbol.tag pivot "less")in
   let r=memo(Symbol.tag pivot "right")solve(b,Some p,Symbol.tag pivot "more")in Pair(l,r)
 | None->
   let rec gather t acc=match t.data with
   |Empty->acc |Block v->v::acc |Fork(_,a,b)->gather a (gather b acc) in
   let blocks=gather part [] in
   let v=Array.concat(match first with None->blocks|Some x->[|x|]::blocks)in
   Array.sort compare v;Chunk v in cell dest node
let sort (k,t)=solve(memo(Symbol.text "source")source(t,k),None,Symbol.text "answer")
