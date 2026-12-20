(* Validation only. Cache the initial immutable arrays after checking
   every entry against a fresh tree. An omission can collapse a branch
   but cannot split a leaf. Compare every reachable path at each step. *)
type reference = Leaf of point array | Branch of int * reference array
let rec population = function
 | Leaf a -> marked a
 | Branch (n,_) -> n
let rec reference = function
 | Bucket(_,xs) -> Leaf xs
 | Fork qs ->
    let cs=Array.map reference qs in
    Branch(Array.fold_left(fun n t->n+population t)0 cs,cs)
let rec flatten = function
 | Leaf xs -> Array.to_list xs
 | Branch(_,cs) -> L.concat_map flatten (Array.to_list cs)
let rec verify bit omit prior cell =
 let leaf a=match cell with
 | None -> assert(Array.length a=0)
 | Some c -> match Option.get(peek c) with
   | Points xs -> assert(Array.length xs>0 && (a==xs || (Array.length a=Array.length xs && Array.for_all2(fun p q->p==q || p=q)a xs)))
   | _ -> assert false in
 let without p a =
  let b=Array.of_list(L.filter(fun x->x.id<>p.id)a)in
  assert(Array.length b+1=L.length a);leaf b in
 match prior,omit with
 | Leaf a,None -> leaf a
 | Leaf a,Some p -> without p (Array.to_list a)
 | Branch(2,_),Some p when p.mark ->
   without p (L.sort(fun a b->compare a.id b.id)(flatten prior))
 | Branch(_,cs),_ ->
   match Option.get(peek(Option.get cell)) with
   | Children out -> assert(Array.length out=4);
     Array.iteri(fun j t->
      let child=match omit with Some p when quadrant bit p=j->omit |_->None in
      verify (bit-1) child t out.(j))cs
   | _ -> assert false
