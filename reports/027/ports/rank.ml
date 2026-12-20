(* Charge only live keys. A sticky separator can occupy slot zero. *)
let live a = Array.length a - (if fst a.(0)<0 then 1 else 0)
let rec ranked ((c:int chunk_list),left,parent,need) =
 match c with
 |None -> left,None,need
 |Some cl ->
  let level=Symbol.level cl.name in
  if not(level_lte level parent) then left,c,need else
  let leaf=out_leaf cl.name cl.chunk in
  let remaining=need-live cl.chunk in
  let right,next,rest=
   if remaining<=0 then leaf,None,0
   else memo (Symbol.tag cl.name "orec1") ranked_tail (cl,leaf,Some level,remaining) in
  let tree=cell (Symbol.tag cl.name "obinary") (Binary{symbol=cl.name;level;left;right}) in
  if rest=0 then tree,None,0
  else memo (Symbol.tag cl.name "orec2") ranked (next,tree,parent,rest)
and ranked_tail ((cl:int chunk_cell),left,parent,need)=ranked(force cl.next,left,parent,need)
let through_rank (c:int chunk_list) rank =
 match c with
 | None -> None
 | Some cl ->
  let leaf=out_leaf cl.name cl.chunk in
  let need=rank-live cl.chunk in
  if need<=0 then Some leaf else
  let tree,_,rest=ranked(force cl.next,leaf,None,need) in
  assert(rest=0);Some tree
