(* Persistent byte trie for text identifiers. Complete prefixes name cells within
   each version. Splitting a compressed path leaves the old child intact.
   Only the root carries a count, updated from the changed binding's presence. *)
module A = Adapton
module P = A.Proj
type 'a node = {prefix:string; value:'a option; children:(char * 'a node A.cell) list; count:int}
type 'a t = 'a node A.cell
let compressed = Sys.argv.(1)="radix"
let addr name prefix = A.Symbol.call name (A.Symbol.text ("/" ^ prefix))
let empty name _depth = A.cell (addr name "") {prefix="";value=None;children=[];count=0}
let size (root:'a t) : int = A.get_at root [P.Field 3]
let common a b start =
  let stop = min (String.length a) (String.length b) in
  let rec loop i = if i=stop || a.[i]<>b.[i] then i else loop (i+1) in loop start
let find (root:'a t) key : 'a option =
  let rec go (c:'a t) i =
    let prefix : string = A.get_at c [P.Field 0] in
    let j = String.length prefix in
    if common prefix key i <> j then None
    else if j=String.length key then (A.get_at c [P.Field 1] : 'a option)
    else match (A.get_at c [P.Field 2;P.key key.[j]] : 'a t option) with
      | None -> None | Some child -> go child j
  in go root 0
let add root name key value =
  let len=String.length key in
  let put node=A.cell (addr name node.prefix) node in
  let rec fresh i =
    let j = if compressed then len else i+1 in
    let prefix=String.sub key 0 j in
    if j=len then put {prefix;value=Some value;children=[];count=0}
    else put {prefix;value=None;children=[key.[j],fresh j];count=0}
  and go old i =
    let node=A.get old in
    let j=common key node.prefix i in
    if j<String.length node.prefix then (
      let prefix=String.sub key 0 j and old_child=node.prefix.[j],old in
      if j=len then put {prefix;value=Some value;children=[old_child];count=0},1
      else put {prefix;value=None;children=[old_child;key.[j],fresh j];count=0},1
    ) else
      let node,delta =
        if j=len then {node with value=Some value},(if Option.is_some node.value then 0 else 1)
        else
          let k=key.[j] in
          let child,d=match List.assoc_opt k node.children with
          | None -> fresh j,1 | Some c -> go c j in
          {node with children=(k,child)::List.remove_assoc k node.children},d
      in
      put (if j=0 then {node with count=node.count+delta} else node),delta
  in fst (go root 0)
