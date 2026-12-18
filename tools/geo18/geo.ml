module A = Adapton
let name = A.Symbol.text

(* @geometry *)
type box = { x:int; y:int; u:int; v:int }
type shape = { box:box; r:int }
let rect x y u v = {box={x;y;u;v}; r=0}
let disk x y r = {box={x;y;u=x;v=y}; r}
let bounds {box=b;r} =
  {x=b.x-r; y=b.y-r; u=b.u+r; v=b.v+r}
let distance a b =
  let dx = max 0 (max (a.box.x-b.box.u) (b.box.x-a.box.u)) in
  let dy = max 0 (max (a.box.y-b.box.v) (b.box.y-a.box.v)) in
  let d = dx*dx + dy*dy and r = a.r+b.r in
  if d <= r*r then (0,0) else (d,r)

(* @compare *)
(* Compare sqrt(a)-r with sqrt(b)-s. Inputs are bounded by the scene. *)
let rec order (a,r) (b,s) =
  if r < s then -(order (b,s) (a,r))
  else if r = s then compare a b
  else
    let d = r-s in
    let t = a-b-d*d in
    if t < 0 then -1 else compare (t*t) (4*d*d*b)

(* @address *)
let world = (rect 0 0 1024 1024).box
let depth = 8
let side lo hi mid =
  if lo >= mid then 1 else if hi <= mid then 0 else -1

let route shape =
  let b = bounds shape in
  let rec go p k a path =
    let path = (p,k,a)::path in
    let h = (a.u-a.x)/2 in
    let i = side b.x b.u (a.x+h) in
    let j = side b.y b.v (a.y+h) in
    if k = depth || i < 0 || j < 0 then path
    else
      let x = a.x+i*h and y = a.y+j*h in
      go (4*p+i+2*j) (k+1) {x;y;u=x+h;v=y+h} path
  in
  if b.x<0 || b.y<0 || b.u>1024 || b.v>1024 then
    invalid_arg "outside the scene";
  go 1 0 world []

(* @seams *)
(* Negative addresses separate side trees from quadrant paths. *)
let with_seams shape path =
  let p,k,a = List.hd path in
  let b = bounds shape in
  let xcut = side b.x b.u ((a.x+a.u)/2) < 0 in
  let ycut = side b.y b.v ((a.y+a.v)/2) < 0 in
  let rec split a k code path =
    if k=depth then path else
    let lo,hi,left,right =
      if xcut then b.y,b.v,a.y,a.v else b.x,b.u,a.x,a.u in
    let mid = (left+right)/2 in
    let bit = side lo hi mid in
    if bit<0 then path else
    let l,h = if bit=0 then left,mid else mid,right in
    let next = if xcut then {a with y=l;v=h} else {a with x=l;u=h} in
    let code = 2*code+bit in
    let axis = if xcut then 0 else 1 in
    let id = -((2*p+axis)*512+code) in
    split next (k+1) code ((id,k+1,next)::path)
  in
  if xcut=ycut then path else split a k 1 path

(* @reach *)
let with_reach shape path =
  let p,k,a = List.hd path in
  let x = (a.x+a.u)/2 and y = (a.y+a.v)/2 in
  let b = bounds shape in
  let reach = [|x-b.x; y-b.y; b.u-x; b.v-y|] in
  if k=depth || Array.exists ((>=) 0) reach then
    with_seams shape path
  else
    let hi = Array.make 4 (a.u-x) in
    let rec split j code path =
      if j=8 || (a.u-x) lsr (j/4) < 2 then path else
      let i = j mod 4 in
      let half = (a.u-x) lsr (1+j/4) in
      let bit = if reach.(i) > hi.(i)-half then 1 else 0 in
      if bit=0 then hi.(i) <- hi.(i)-half;
      let box = {x=x-hi.(0);y=y-hi.(1);
                 u=x+hi.(2);v=y+hi.(3)} in
      let code = 2*code+bit in
      let id = 200000+p*512+code in
      split (j+1) code ((id,k+j+1,box)::path)
    in split 0 1 path

(* @storage *)
type 'a slot = Plain of 'a ref | Tracked of 'a A.cell
let slot tracked label value =
  if tracked then Tracked (A.cell (name label) value)
  else Plain (ref value)
let read = function Plain r -> !r | Tracked c -> A.get c
let write s v = match s with
  | Plain r -> r := v
  | Tracked c -> A.poke c v

(* @gap *)
let pivot = disk 512 512 0
module Key = struct
  type t = (int * int) * int
  let compare (a,i) (b,j) =
    let c = order a b in if c=0 then compare i j else c
end
module Keys = Set.Make(Key)

type summary = {
  mutable local : Keys.t;
  head : Key.t option slot option;
  best : (int * int) option slot;
}

let smaller a b = match a,b with
  | None,x | x,None -> x
  | Some d,Some e -> if order d e <= 0 then a else b

let gap_bound q (d,r) =
  let b = q.box in
  let far a b = max (abs (a-512)) (abs (b-512)) in
  let x = far b.x b.u and y = far b.y b.v in
  let squared = x*x + y*y in
  let root = int_of_float (sqrt (float squared)) in
  let up = if root*root < squared then root+1 else root in
  let radius = r + q.r + up in
  if d <= radius*radius then (0,0) else (d,radius)

(* @nodes *)
type node = {
  groups : (int * box * int list) list;
  children : (int * box * int) list;
  minimum : int;
}
type scene = {
  width:int; tracked:bool; seams:bool; reach:bool; ranked:bool;
  set_only:bool;
  links: Key.t option slot array;
  gaps:bool; summaries:(int,summary) Hashtbl.t;
  objects:shape slot array;
  nodes:(int,node slot) Hashtbl.t;
}

(* @insert *)
let bucket s shape =
  let path = route shape in
  let path = if s.reach then with_reach shape path else if s.seams then with_seams shape path else path in
  let rec ensure = function
    | [] -> None
    | (p,k,b)::rest ->
      if k mod s.width <> 0 then ensure rest
      else begin
        if not (Hashtbl.mem s.nodes p) then (
          let parent = ensure rest in
          let empty = {groups=[];children=[];minimum=max_int} in
          let c = slot s.tracked ("region/"^string_of_int p) empty in
          Hashtbl.add s.nodes p c;
          if s.gaps then Hashtbl.add s.summaries p
            {local=Keys.empty;
             head=(if Array.length s.links=0 then None else
               Some (slot s.tracked ("head/"^string_of_int p) None));
             best=slot s.tracked ("gap/"^string_of_int p) None};
          Option.iter (fun up ->
            let old = read up in
            write up {old with children=(p,b,max_int)::old.children}) parent);
        Some (Hashtbl.find s.nodes p)
      end
  in
  let p,_,b = List.hd path in
  Option.get (ensure path),p,b,List.tl path

(* @minimum *)
let least ids = List.fold_left min max_int ids

let rec publish s p cell old node ancestors =
  if not s.ranked then write cell node else
  let local = List.fold_left (fun lo (_,_,ids) ->
    min lo (least ids)) max_int node.groups in
  let minimum = List.fold_left (fun lo (_,_,m) ->
    min lo m) local node.children in
  write cell {node with minimum};
  if minimum <> old.minimum then match ancestors with
  | [] -> ()
  | (up,_,_)::rest ->
    let parent = Hashtbl.find s.nodes up in
    let before = read parent in
    let children = List.map (fun ((q,b,_) as link) ->
      if p=q then (q,b,minimum) else link) before.children in
    publish s up parent before {before with children} rest

let change s (cell,p,b,ancestors) f =
  let node = read cell in
  let rec edit = function
    | [] -> [p,b,f []]
    | (q,_,ids)::rest when q=p ->
        (match f ids with [] -> rest | xs -> (p,b,xs)::rest)
    | g::rest -> g::edit rest
  in publish s p cell node {node with groups=edit node.groups} ancestors

(* @links *)
let splice s data key adding =
  match data.head with
  | None -> ()
  | Some head ->
    let before = Keys.find_last_opt (fun x ->
      Key.compare x key < 0) data.local in
    let after = Keys.find_first_opt (fun x ->
      Key.compare x key > 0) data.local in
    let link = match before with
      | None -> head
      | Some (_,id) -> s.links.(id) in
    if adding then (
      write s.links.(snd key) after;
      write link (Some key))
    else write link after

(* @membership *)
let mark_occupancy (cell,p,b,_) occupied =
  let node = read cell in
  (* One logical bucket per node in this layout. No duplicate IDs. *)
  let groups = if occupied then [p,b,[]] else [] in
  write cell {node with groups}

let iter_members s p ids visit =
  if not s.set_only then List.iter visit ids else
  let rec walk = function
    | None -> ()
    | Some (_,i) -> visit i; walk (read s.links.(i))
  in
  let head = Option.get (Hashtbl.find s.summaries p).head in
  walk (read head)

(* @refresh *)
let best s p = read (Hashtbl.find s.summaries p).best

let refresh s ((_,p,_,ancestors) as home) id old fresh =
  let data = Hashtbl.find s.summaries p in
  let was_empty = Keys.is_empty data.local in
  let key v = distance pivot v,id in
  Option.iter (fun v ->
    splice s data (key v) false;
    data.local <- Keys.remove (key v) data.local) old;
  Option.iter (fun v ->
    splice s data (key v) true;
    data.local <- Keys.add (key v) data.local) fresh;
  if s.set_only && was_empty <> Keys.is_empty data.local then
    mark_occupancy home was_empty;
  let rec up p path =
    let entry = Hashtbl.find s.summaries p in
    let here = Option.map fst (Keys.min_elt_opt entry.local) in
    let node = read (Hashtbl.find s.nodes p) in
    let value = List.fold_left (fun acc (child,_,_) ->
      smaller acc (best s child)) here node.children in
    if value <> read entry.best then (
      write entry.best value;
      match path with [] -> ()
      | (parent,_,_)::rest -> up parent rest)
  in up p ancestors

let lower_bound s q p box =
  let spatial = distance q {box;r=0} in
  if not s.gaps then Some spatial else
  Option.map (fun d ->
    let bound = gap_bound q d in
    if order bound spatial > 0 then bound else spatial
  ) (best s p)

let build tracked width input =
  let objects = Array.mapi (fun i v ->
    slot tracked ("object/"^string_of_int i) v) input in
  let s = {width=max 1 width;seams=(width=0);reach=(width<0);ranked=(width= -2);
           set_only=(width= -5);
           links=(if width<= -4 then Array.mapi (fun i _ ->
             slot tracked ("next/"^string_of_int i) None) input else [||]);
           gaps=(width<= -3);summaries=Hashtbl.create 16;tracked;objects;nodes=Hashtbl.create 128} in
  Array.iteri (fun i v ->
    let home = bucket s v in
    if not s.set_only then change s home (List.cons i);
    if s.gaps then refresh s home i None (Some v)) input;
  s

(* @move *)
let move s id shape =
  let c = s.objects.(id) in
  let previous = read c in
  let old = bucket s previous and dest = bucket s shape in
  let _,p,_,_ = old and _,q,_,_ = dest in
  if not s.set_only && p <> q then (
    change s old (List.filter ((<>) id));
    change s dest (List.cons id));
  if s.gaps then (
    if p=q then refresh s old id (Some previous) (Some shape)
    else (
      refresh s old id (Some previous) None;
      refresh s dest id None (Some shape)));
  write c shape

(* @intersections *)
type query = Probe of shape | Object of int
let resolve s = function
  | Probe q -> q,-1
  | Object id -> read s.objects.(id),id

let intersects s query =
  let q,skip = resolve s query in
  let overlaps box = distance q {box;r=0} = (0,0) in
  let found = ref [] in
  let rec visit p =
    let n = read (Hashtbl.find s.nodes p) in
    List.iter (fun (home,b,ids) ->
      if overlaps b then iter_members s home ids (fun i ->
        if i<>skip && distance q (read s.objects.(i))=(0,0)
        then found := i::!found)) n.groups;
    List.iter (fun (child,b,_) ->
      if (if s.gaps then lower_bound s q child b = Some (0,0)
          else overlaps b) then visit child) n.children
  in
  if not s.gaps || lower_bound s q 1 world = Some (0,0)
  then visit 1;
  List.sort compare !found

(* @queue *)
type work =
  | Region of int * int | Group of int list * int | Hit of int
  | Candidate of int * int | Follow of int * int
type heap = Empty | Heap of (int*int) * work * heap list
let tie = function Hit i -> i | Region (_,m) | Group (_,m)
  | Candidate (_,m) | Follow (_,m) -> m
let merge a b = match a,b with
  | Empty,x | x,Empty -> x
  | Heap (d,x,l),Heap (e,y,r) ->
    let c = order d e in
    if c<0 || (c=0 && tie x <= tie y) then Heap (d,x,b::l)
    else Heap (e,y,a::r)
let push d x h = merge (Heap (d,x,[])) h
let rec pairs = function
  | [] -> Empty | [x] -> x
  | a::b::rest -> merge (merge a b) (pairs rest)

(* @cursor *)
let enqueue q floor h = function
  | None -> h
  | Some (gap,id) ->
    let lower = gap_bound q gap in
    let d = if order lower floor > 0 then lower else floor in
    let tie = if q=pivot then id else -1 in
    push d (Candidate (id,tie)) h

(* @expand *)
let rec advance s q skip = function
  | Empty -> None
  | Heap (d,task,children) ->
    let rest = pairs children in
    match task with
    | Hit i -> Some ((i,d),rest)
    | Candidate (i,key) ->
      let h = push d (Follow (i,key)) rest in
      if i=skip then advance s q skip h
      else if q=pivot then Some ((i,d),h)
      else
        let exact = distance q (read s.objects.(i)) in
        advance s q skip (push exact (Hit i) h)
    | Follow (i,_) ->
      let h = enqueue q d rest (read s.links.(i)) in
      advance s q skip h
    | Region (p,_) ->
      let n = read (Hashtbl.find s.nodes p) in
      let lower box = distance q {box;r=0} in
      let h = List.fold_left (fun h (p,b,m) ->
        let key = if s.ranked then m else -1 in
        match lower_bound s q p b with
        | None -> h
        | Some bound -> push bound (Region (p,key)) h) rest n.children in
      let h = List.fold_left (fun h (p,b,ids) ->
        if Array.length s.links>0 then
          let head = Option.get (Hashtbl.find s.summaries p).head in
          enqueue q (lower b) h (read head)
        else
        let key = if s.ranked then least ids else -1 in
        push (lower b) (Group (ids,key)) h) h n.groups in
      advance s q skip h
    | Group (ids,_) ->
      let h = List.fold_left (fun h i ->
        if i=skip then h else
          push (distance q (read s.objects.(i))) (Hit i) h
      ) rest ids in
      advance s q skip h

(* @stream *)
type step = Done | Next of (int * (int*int)) * step A.thunk
let start = push (0,0) (Region (1,-1)) Empty
let nearest s query =
  let rec next (rank,q,skip,h) =
    match advance s q skip h with
    | None -> Done
    | Some (hit,rest) ->
      let tail = A.thunk (name ("tail/"^string_of_int rank))
        next (rank+1,q,skip,rest) in
      Next (hit,tail)
  in
  A.thunk (name "first") (fun query ->
    let q,skip = resolve s query in
    next (1,q,skip,start)) query

let rec take k thunk =
  if k=0 then [] else match A.force thunk with
    | Done -> []
    | Next ((id,_),tail) -> id :: take (k-1) tail
(* @omit *)

let index tracked width input query k =
  let s = build tracked width input in
  let ask =
    if not tracked then
      if k=0 then fun () -> intersects s query
      else fun () ->
        let q,skip = resolve s query in
        let rec prefix n h = if n=0 then [] else
          match advance s q skip h with None -> []
          | Some ((id,_),rest) -> id :: prefix (n-1) rest
        in prefix k start
    else if k=0 then
      let t = A.thunk (name "overlaps") (intersects s) query in
      fun () -> A.force t
    else
      let t = nearest s query in fun () -> take k t
  in (move s,ask)

(* @scan *)
let compare_hit (i,d) (j,e) =
  let c = order d e in if c=0 then compare i j else c

let scan ?(stop=false) input query k =
  let q,skip = match query with Probe q -> q,-1 | Object i -> input.(i),i in
  if k=0 then (
    let found = ref [] in
    for i=Array.length input-1 downto 0 do
      if i<>skip && distance q input.(i)=(0,0) then found:=i::!found
    done; !found)
  else (
    let best = Array.make k (-1,(0,0)) and used = ref 0 in
    let rec loop i = if i<Array.length input then (
      let obj = input.(i) in
      if i<>skip then (
        let x = i,distance q obj in
        if !used<k || compare_hit x best.(k-1)<0 then (
          let j = ref (min !used (k-1)) in
          while !j>0 && compare_hit x best.(!j-1)<0 do
            best.(!j)<-best.(!j-1); decr j
          done;
          best.(!j)<-x; used:=min k (!used+1)));
      if not (stop && !used=k && snd best.(k-1)=(0,0)) then
        loop (i+1))
    in loop 0;
    List.init !used (fun i -> fst best.(i)))
(* @end *)
