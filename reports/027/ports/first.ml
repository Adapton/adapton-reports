(* Use (key, original slot) to preserve stable ties across independent leaves. *)
let slot s=match s.Symbol.kind with Symbol.Nat i->i | _->assert false
let before (v,s) (w,t)=v<w || (v=w && slot s<slot t)
let filter_leaf (b,(w,t)) =
 let a=match b.updates with
 | []->b.base
 | edits->
    let a=Array.copy b.base in
    Stdlib.List.iter(fun (j,x)->a.(j)<-fst a.(j),x)(Stdlib.List.rev edits);a in
 let kept=Dynarray.create() in
 Array.iter(fun(s,v)->if v<w || (v=w && slot s<slot t)then Dynarray.add_last kept (v,s))a;
 let v=Dynarray.to_array kept in
 Counters.add "scan" (Array.length a);
 Counters.add "kept" (Array.length v);
 Array.stable_sort(fun (x,_) (y,_)->Int.compare x y)v;v
let leaf (_,limit) s b=memo(Symbol.tag s "leafSort")filter_leaf(b,limit)
let join _ _ a b =
 let m=Array.length a and n=Array.length b in
 if m=0 then b else if n=0 then a else (
  let i=ref 0 and j=ref 0 in
  Counters.add "chunkMerged" (m+n);
  Array.init (m+n)(fun _->
   if !j=n || (!i<m && before a.(!i) b.(!j)) then
    (incr i;a.(!i-1)) else (incr j;b.(!j-1))))
let sort (cuts,t) = within_space (Symbol.text "outputTree")(fun()->
 let a=LT.reduce_env (get t) cuts [||] leaf join in
 let len=ref(Array.length a)in
 if before a.(0) (fst cuts) then (
  len:=0;while !len<Array.length a && before a.(!len) (fst cuts) do incr len done);
 let s=snd a.(0)in
 Some(cell (Symbol.tag s "oelement") (T.Element(s,Array.sub a 0 !len))))
