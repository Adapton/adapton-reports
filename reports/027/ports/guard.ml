let slot s=match s.Symbol.kind with Symbol.Nat i->i-1 | _->assert false
let key x=if x<0 then lnot x else x
let le x y=key x<=key y
let materialize (head,b,nil,stop) =
 let a=match b.updates with
 | []->b.base
 | edits->
    let a=Array.copy b.base in
    Stdlib.List.iter(fun (j,x)->a.(j)<-fst a.(j),x)(Stdlib.List.rev edits);a in
 let moved=LT.boundary k head && snd a.(0)<>snd b.base.(0) in
 let kept=Dynarray.create() in
 let start=slot head in
 if moved && snd b.base.(0)*n+start<stop then
   Dynarray.add_last kept (head,lnot(snd b.base.(0)));
 Array.iteri(fun j ((s,x) as item)->
   if x*n+start+j<stop then
    if moved && j=0 then (
     let rec below i=let u=Symbol.call head (Symbol.nat i)in
      if LT.boundary k u then below(i+1)else u in
     Dynarray.add_last kept (below 1,x))
    else Dynarray.add_last kept item)a;
 Counters.add "scan" (Array.length a);
 Counters.add "kept" (Dynarray.length kept - (if moved && snd b.base.(0)*n+start<stop then 1 else 0));
 if Dynarray.length kept=0 then None else T.leaf_sort(head,Dynarray.to_array kept,nil,le)
let sort_leaf stop head b =
 memo (Symbol.call (Symbol.text "chunkSort") head) materialize (head,b,thunk_at LT.nil_name,stop)
let join _ symbol l r=LT.sort_binary (k,le) symbol l r
let rank=(n*(int_of_string(Sys.getenv "DEMAND") mod 100)+99)/100
let sort (stop,t) =
 let ask name bound=within_space (Symbol.text name)(fun()->
  let stream=LT.reduce_env (get t) bound None sort_leaf join in
  match stream with None->None | Some _->T.limited_prefix stream rank (k+1)) in
 match ask "filtered" stop with
 |Some _ as answer->answer
 |None->Counters.inc "fallback";ask "fallback" max_int
