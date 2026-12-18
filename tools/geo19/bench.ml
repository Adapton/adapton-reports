module A = Adapton
module L = A.Level_tree
module S = A.Symbol
type item = int * int * int * int * int  (* ID, xmin, ymin, xmax, ymax *)
let id (i,_,_,_,_) = i
let width = 64
let steps = 32
let side = 65536
let random_item rng i =
  let x = Random.State.int rng (side-32) in
  let y = Random.State.int rng (side-32) in
  let w = 1 + Random.State.int rng 31 in
  let h = 1 + Random.State.int rng 31 in
  i,x,y,x+w,y+h

(* @input *)
let sequence blocks =
  let names = Array.init (Array.length blocks) S.nat in
  let leaves = Array.mapi (fun j a -> L.leaf_of names.(j) a) blocks in
  let rec make lo hi =
    if hi=lo+1 then leaves.(lo) else (
      let cut = ref (lo+1) in
      for j=lo+2 to hi-1 do
        if S.level names.(j) > S.level names.(!cut) then cut := j
      done;
      let symbol = names.(!cut) in
      let left = make lo !cut in
      let right = make !cut hi in
      A.cell (S.tag symbol "branch")
        (L.Binary {symbol;level=S.level symbol;left;right}))
  in
  let root = make 0 (Array.length blocks) in
  let write j a =
    blocks.(j) <- a;
    A.put leaves.(j) (L.Element (names.(j),a))
  in root,write

let rec iter f t = match A.get t with
  | L.Empty -> ()
  | L.Element (_,a) -> Array.iter f a
  | L.Binary b -> iter f b.left; iter f b.right

(* @shadow *)
type view = Leaf of item array | Fork of view * view
let leaf _ a = Leaf a
let branch _ l r = Fork (l,r)
let observe root = L.reduce_up (A.get root) (Leaf [||]) leaf branch

(* @diff *)
let reconcile before after apply =
  let counts = ref (0,0,0) in
  let pending = Hashtbl.create 128 in
  let old x = Hashtbl.add pending (id x) x in
  let fresh x =
    let i = id x in
    let prior = Hashtbl.find_opt pending i in
    Hashtbl.remove pending i;
    if prior <> Some x then apply i (Some x)
  in
  let rec visit previous f a b =
    if a != b then match a,b with
      | Leaf x, Leaf y ->
        if previous then (let c,m,n = !counts in counts := (c+1,m+Array.length x,n+Array.length y));
        Array.iter f (if previous then x else y)
      | Fork (l,r), Fork (u,v) -> visit previous f l u; visit previous f r v
      | _ -> failwith "changed block topology"
  in
  visit true old before after;
  visit false fresh before after;
  Hashtbl.iter (fun i _ -> apply i None) pending; !counts

(* @spatial *)
let home (_,x,y,u,v) =
  let rec descend node a b size =
    let h = size/2 in
    let i = if x>=a+h then 1 else if u<=a+h then 0 else -1 in
    let j = if y>=b+h then 1 else if v<=b+h then 0 else -1 in
    if size=1024 || i<0 || j<0 then node
    else descend (node*4+i+2*j) (a+i*h) (b+j*h) h
  in descend 1 0 0 side

type index = { heads:int array; prev:int array; next:int array; items:item array }
let empty cap = {heads=Array.make 8192 (-1); prev=Array.make cap (-1);
                 next=Array.make cap (-1); items=Array.make cap (-1,0,0,0,0)}
let add s x =
  let i = id x and p = home x in
  let j = s.heads.(p) in
  if j>=0 then s.prev.(j) <- i;
  s.items.(i) <- x; s.heads.(p) <- i; s.next.(i) <- j; s.prev.(i) <- -1

let change s i value =
  let x = s.items.(i) in
  if id x >= 0 then (
    let j = s.prev.(i) and k = s.next.(i) in
    if j<0 then s.heads.(home x) <- k else s.next.(j) <- k;
    if k>=0 then s.prev.(k) <- j;
    s.items.(i) <- (-1,0,0,0,0));
  Option.iter (add s) value

(* @query *)
let distance x y a b u v =
  let dx = max 0 (max (a-x) (x-u)) in
  let dy = max 0 (max (b-y) (y-v)) in
  dx*dx+dy*dy
let answer k x y traverse =
  let ds = Array.make k max_int and ids = Array.make k max_int in
  let consider (i,a,b,u,v) =
    let d = distance x y a b u v in
    let better j = d < ds.(j) || (d=ds.(j) && i<ids.(j)) in
    if better (k-1) then (
      let j = ref (k-1) in
      while !j>0 && better (!j-1) do
        ds.(!j) <- ds.(!j-1); ids.(!j) <- ids.(!j-1); decr j
      done;
      ds.(!j) <- d; ids.(!j) <- i)
  in
  traverse consider (fun d -> d<=ds.(k-1)); ids

let search bucket k x y =
  answer k x y (fun consider possible ->
    let rec walk p a b size =
      if possible (distance x y a b (a+size) (b+size)) then (
        bucket p consider;
        if size>1024 then (
          let h = size/2 in
          let first = (if x>=a+h then 1 else 0)+(if y>=b+h then 2 else 0) in
          for j=0 to 3 do
            let c = first lxor j in
            walk (4*p+c) (a+(c mod 2)*h) (b+(c/2)*h) h
          done))
    in walk 1 0 0 side)

let query ?(visit=ignore) s =
  search (fun p consider ->
    visit p;
    let i = ref s.heads.(p) in
    while !i>=0 do consider s.items.(!i); i:=s.next.(!i) done)

(* @reuse *)
let tracked_search s k x y =
  (* Pack the six levels and root into 1 + 4 + ... + 4096 slots. *)
  let slot p =
    let rec find base =
      if p>=base then (base-1)/3 + p-base else find (base/4)
    in find 4096
  in
  let stamps = Array.init 5461 (fun j ->
    A.cell (S.tag (S.nat j) "bucket") 0) in
  let touch p =
    let cell = stamps.(slot p) in
    A.put cell (1 + Option.get (A.peek cell))
  in
  let update i value =
    let old = s.items.(i) in
    let src = if id old<0 then -1 else home old in
    change s i value;
    if src>=0 then touch src;
    Option.iter (fun v ->
      let dst = home v in if dst<>src then touch dst) value
  in
  let visit p = ignore (A.get stamps.(slot p)) in
  let result = A.thunk (S.text "nearest") (fun (k,x,y) ->
    query ~visit s k x y) (k,x,y) in
  update,(fun () -> A.force result)

(* @construction *)
let replayed = ref 0
let insertions = ref 0
let blocks_per_step = 64

(* Each bucket enumerates later input before earlier input, as in
   repeated head insertion. Joining nonempty buckets costs one node. *)
type bucket = Empty | Items of item list | Join of bucket * bucket

let rec visit f = function
  | Empty -> ()
  | Items xs -> List.iter f xs
  | Join (later,earlier) -> visit f later; visit f earlier

let partial leaves =
  incr replayed;
  let heads = Array.make 8192 [] in
  Array.iter (fun cell -> match A.get cell with
    | L.Element (_,items) ->
      insertions := !insertions + Array.length items;
      Array.iter (fun x ->
        let p = home x in heads.(p) <- x :: heads.(p)) items
    | _ -> assert false) leaves;
  Array.map (function [] -> Empty | xs -> Items xs) heads

let merges = ref 0
let combine left right =
  incr merges;
  let a = A.get left in
  let b = A.get right in
  Array.map2 (fun earlier later -> match earlier,later with
    | Empty,x | x,Empty -> x
    | _ -> Join (later,earlier)) a b

(* Postorder makes the right child the preceding destination.
   Leaves deliberately have no dependency on the preceding step. *)
type task = Build of item array L.level_tree A.cell array
          | Merge of bucket array A.cell

let step before _ = function
  | Build cells -> partial cells
  | Merge left -> combine left before

let construction root =
  let rec collect node rest = match A.get node with
    | L.Binary b -> collect b.left (collect b.right rest)
    | L.Element _ -> node::rest
    | L.Empty -> rest
  in
  let cells = Array.of_list (collect root []) in
  let n = Array.length cells and b = blocks_per_step in
  let name = S.text "quadtree" in
  let tasks = ref [] in
  let emit symbol task =
    tasks := (symbol,task) :: !tasks;
    A.cell_at (A.Loop.value_name name symbol)
  in
  let rec fold lo hi =
    if hi-lo=1 then
      emit (S.tag (S.nat lo) "partial")
        (Build (Array.sub cells (lo*b) (min b (n-lo*b))))
    else (
      let mid = (lo+hi)/2 in
      let left = fold lo mid in
      ignore (fold mid hi);
      emit (S.tag (S.nat mid) "merge") (Merge left))
  in
  ignore (fold 0 ((n+b-1)/b));
  A.Loop.make ~name (Array.of_list (List.rev !tasks)) ~init:[||] step

let materialize buckets =
  Array.map (fun bucket ->
    let xs = ref [] in
    visit (fun x -> xs := x :: !xs) bucket;
    List.rev !xs) buckets

(* @edit *)
let edit rng n blocks write kind t =
  let first = blocks.(0) in
  let replace j pos x =
    let a = Array.copy blocks.(j) in a.(pos)<-x; write j a
  in
  match kind with
  | "insert" ->
    let x = random_item rng (n+t-1) in
    write 0 (Array.append [|x|] first); [id x,Some x]
  | "remove" ->
    write 0 (Array.sub first 1 (Array.length first-1)); [id first.(0),None]
  | "hot" ->
    let i = (t-1)/2 in
    let x = if t mod 2=1 then (i,31044,27122,31046,27124)
      else (i,0,0,1,1) in
    replace 0 i x; [i,Some x]
  | "replace" ->
    let i = Random.State.int rng n in
    let x = random_item rng i in
    replace (i/width) (i mod width) x; [i,Some x]
  | "swap" ->
    let last = Array.length blocks-1 in
    let pos = Array.length blocks.(last)-1 in
    let x = first.(0) and y = blocks.(last).(pos) in
    replace 0 0 y; replace last pos x; []
  | _ -> invalid_arg kind

(* @driver *)
let check s blocks =
  let seen = Array.make (Array.length s.items) false in
  Array.iteri (fun p head ->
    let rec loop prev i =
      if i>=0 then (
        assert (not seen.(i) && s.prev.(i)=prev && home s.items.(i)=p);
        seen.(i)<-true; loop i s.next.(i))
    in loop (-1) head) s.heads;
  Array.iter (Array.iter (fun x ->
    let i=id x in assert (seen.(i) && s.items.(i)=x); seen.(i)<-false)) blocks;
  assert (not (Array.exists Fun.id seen))

(* Compare every bucket, including its order, with fresh head insertion. *)
let check_order heads blocks =
  let remaining = Array.copy heads in
  for j=Array.length blocks-1 downto 0 do
    let a = blocks.(j) in
    for i=Array.length a-1 downto 0 do
      let x = a.(i) in
      let p = home x in
      match remaining.(p) with
      | y::rest when x=y -> remaining.(p)<-rest
      | _ -> failwith "wrong bucket or order"
    done
  done;
  assert (Array.for_all ((=) []) remaining)

let () =
  let n = int_of_string Sys.argv.(1) and kind = Sys.argv.(2) in
  let k = int_of_string Sys.argv.(3) and m = Sys.argv.(4) in
  let trial = int_of_string Sys.argv.(5) in
  A.set_mode A.Performance;
  let rng = Random.State.make [|19;n|] in
  let blocks = Array.init ((n+width-1)/width) (fun j ->
    Array.init (min width (n-j*width)) (fun i -> random_item rng (j*width+i))) in
  let root,write = sequence blocks in
  let last = ref (Leaf [||]) and index = ref (empty 0) in
  let build () =
    let s = empty (n+steps) in iter (add s) root; s
  in
  let traced = lazy (construction root) and current = ref [||] in
  let tracked = ref None in
  let results = Array.make (steps+1) [||] in
  let elapsed = ref 0. in
  Gc.full_major ();
  for t=0 to steps do
    A.reset_stats (); replayed:=0; merges:=0; insertions:=0;
    let writes = ref 0 and counts = ref (0,0,0) in
    let apply i v =
      incr writes;
      match !tracked with None -> change !index i v | Some (update,_) -> update i v
    in
    let before_query = ref None in
    let x = 31045 and y = 27123 in
    let start = Sys.time () in
    let patch = if t=0 then [] else edit rng n blocks write kind t in
    results.(t) <- (match m with
      | "trace" ->
        let heads = A.Loop.run (Lazy.force traced) in
        current:=heads;
        search (fun p consider -> visit consider heads.(p)) k x y
      | "scan" -> answer k x y (fun consider _ -> iter consider root)
      | "rebuild" -> query (build ()) k x y
      | "direct" | "derived" | "reuse" ->
        if t=0 then (
          if m<>"direct" then last:=observe root;
          index:=build ();
          if m="reuse" then tracked:=Some (tracked_search !index k x y))
        else if m="direct" then List.iter (fun (i,v) -> apply i v) patch
        else (
          let next = observe root in
          counts:=reconcile !last next apply; last:=next);
        before_query:=Some (A.stats ());
        (match !tracked with None -> query !index k x y | Some (_,ask) -> ask ())
      | _ -> invalid_arg m);
    elapsed:= !elapsed +. (Sys.time () -. start);
    let c,a,b = !counts and st = A.stats () in
    let input = Option.value ~default:st !before_query in
    let reads = st.gets-input.gets and reuses = st.reuses-input.reuses in
    if m="trace" then (
      Printf.printf "%d,%s,%d,%s,%d,%d,%.6f,%d,%d,%d,%d,%d\n"
        n kind k m trial t (!elapsed*.1000.) !replayed !insertions !merges st.gets st.reevaluations;
      if t=steps || Sys.getenv_opt "AUDIT"<>None then check_order (materialize !current) blocks)
    else (
    if m="reuse" then assert ((reads>0 && reuses=0) || (reads=0 && reuses=1));
    Printf.printf "%d,%s,%d,%s,%d,%d,%.6f,%d,%d,%d,%d,%d,%d,%d,%d\n"
      n kind k m trial t (!elapsed*.1000.) c a b !writes input.gets input.reevaluations reads reuses;
    if t>0 && (m="derived" || m="reuse") then assert (!writes=List.length patch);
    if (m="direct" || m="derived" || m="reuse") && (t=steps || Sys.getenv_opt "AUDIT"<>None)
    then check !index blocks)
  done;
  Array.iter (fun ids -> Array.iter (Printf.eprintf "%d ") ids; prerr_newline ()) results
