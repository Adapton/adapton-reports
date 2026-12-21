(* High gaps carry rank. A low gap's whole right subtree is also low. *)
let rec limited ((c:int chunk_list),left,parent,(need,limit)) =
 match c with
 |Some cl when level_lte (Symbol.level cl.name) parent ->
   let s=cl.name and leaf=single cl in
   let right,next,rest =
    if need<=leaf.count then leaf.out,None,0
    else if Symbol.whole_level s>=limit then
     memo (Symbol.tag s "guide") guide (cl,leaf.out,(need-leaf.count,limit))
    else
     let part,next=memo (Symbol.tag s "orec1") descend (cl,leaf) in
     if need<=part.count then
       memo (Symbol.tag s "takeR") trim (part,need),None,0
     else part.out,next,need-part.count in
   let tree=join "prefix" s left right in
   if rest=0 then tree,None,0
   else memo (Symbol.tag s "spine") limited (next,tree,parent,(rest,limit))
 |_->left,c,need
and guide ((cl:int chunk_cell),leaf,budget)=
 limited(force cl.next,leaf,Some(Symbol.level cl.name),budget)
let limited_prefix (c:int chunk_list) rank limit =
 let cl=Option.get c in
 let first=single cl in
 if rank<=first.count then Some first.out else
 let tree,_,rest=limited(force cl.next,first.out,None,(rank-first.count,limit)) in
 assert(rest=0);Some tree
