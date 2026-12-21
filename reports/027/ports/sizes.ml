(* Store the sizes beside the actual output handles. No budget enters build. *)
type sized={out:int out_chunk tree; count:int; fork:(Symbol.t*sized*sized) option}
let single (cl:int chunk_cell) =
 {out=out_leaf cl.name cl.chunk; count=live cl.chunk; fork=None}
let join tag s a b=
 cell (Symbol.tag s tag) (Binary{symbol=s;level=Symbol.level s;left=a;right=b})
let rec complete (c,left,parent) =
 match c with
 | Some cl when Symbol.level cl.name<=parent ->
  let right,next=memo (Symbol.tag cl.name "orec1") descend (cl,single cl) in
  let node={out=join "obinary" cl.name left.out right.out;
            count=left.count+right.count;fork=Some(cl.name,left,right)} in
  memo (Symbol.tag cl.name "orec2") complete (next,node,parent)
 | _ ->left,c
and descend ((cl:int chunk_cell),leaf) =
 complete(force cl.next,leaf,Symbol.level cl.name)
let rec trim (tree,need) =
 match tree.fork with
 |None->tree.out
 |Some(s,l,r)->
  if need<=l.count then memo (Symbol.tag s "takeL") trim (l,need)
  else join "prefix" s l.out (memo (Symbol.tag s "takeR") trim (r,need-l.count))
(* Walk only the rising gap spine. Each complete right child has no rank argument. *)
let rec spine (c,left,need) =
 let cl=Option.get c in
 let leaf=single cl in
 let right,next=if need<=leaf.count then leaf,None else
   memo (Symbol.tag cl.name "orec1") descend (cl,leaf) in
 if need<=right.count then
   join "prefix" cl.name left (memo (Symbol.tag cl.name "takeR") trim (right,need))
 else
   let tree=join "obinary" cl.name left right.out in
   memo (Symbol.tag cl.name "spine") spine (next,tree,need-right.count)
let sized_prefix (c:int chunk_list) rank =
 let cl=Option.get c in
 let first=single cl in
 Some(if rank<=first.count then first.out else spine(force cl.next,first.out,rank-first.count))
