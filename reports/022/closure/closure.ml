open Engine
let n = int_of_string Sys.argv.(1)
let shape = Sys.argv.(2)
let seed = int_of_string Sys.argv.(3)
let k = int_of_string Sys.argv.(4)
let mode = Sys.argv.(5)
let inc = k > 0
let rng = Random.State.make [|seed|]
let draw m = Random.State.int rng m
let graph = Array.make n []
let choices = ref []
let edge ?(edit=false) u v =
  graph.(u) <- v :: graph.(u);
  if edit then choices := (u,v) :: !choices
let ring start len edit =
  for i=0 to len-1 do edge ~edit (start+i) (start+(i+1) mod len) done
let () =
  match shape with
  | "head" | "tail" ->
    for i=0 to n-2 do
      edge ~edit:(if shape="head" then i<n/8 else i>=n-1-n/8) i (i+1)
    done
  | "arm" | "shortcut" ->
    for t=0 to n/4-1 do
      let i=t*4 in
      edge ~edit:(shape="arm") i (i+1); edge i (i+2);
      edge (i+1) (i+3); edge (i+2) (i+3);
      edge ~edit:(shape="shortcut") i (i+3);
      if i+4<n then edge (i+3) (i+4)
    done
  | "rings" -> for t=0 to n/16-1 do ring (16*t) 16 true done
  | "ring" -> ring 0 n true
  | "bridge" | "spare" ->
    ring 0 (n/2) false; ring (n/2) (n/2) false;
    edge ~edit:true 0 (n/2);
    if shape="spare" then edge ~edit:true 1 (1+n/2)
  | _ -> invalid_arg shape
let choices = Array.of_list !choices
let edits = Array.init 16 (fun _ -> choices.(draw (Array.length choices)))
let none = -1,-1
let words = (n+61)/62
let add bits v =
  bits.(v/62) <- bits.(v/62) lor (1 lsl (v mod 62))
let union dst src =
  for i=0 to words-1 do dst.(i) <- dst.(i) lor src.(i) done
let visited = ref 0
(* Tarjan pops sinks first. Successor rows are ready when a component closes.
   A singleton gets its own bit only via a self-loop. *)
let solve low high (x,y) outside =
  (* count vertices *)
  let size = high-low in
  let index = Array.make size (-1) and link = Array.make size 0 in
  let rows = Array.make size [||] and stack = Array.make size 0 in
  let top = ref 0 and next = ref 0 in
  let rec visit u =
    let i=u-low in
    index.(i) <- !next; link.(i) <- !next; incr next;
    stack.(!top) <- u; incr top;
    List.iter (fun v ->
      if (u<>x || v<>y) && v<high then (
        let j=v-low in
        if index.(j)<0 then (visit v; link.(i) <- min link.(i) link.(j))
        else if Array.length rows.(j)=0 then link.(i) <- min link.(i) index.(j)
      )) graph.(u);
    if link.(i)=index.(i) then (
      let bits=Array.make words 0 and stop= !top in
      decr top;
      while stack.(!top)<>u do decr top done;
      for p= !top to stop-1 do rows.(stack.(p)-low) <- bits done;
      for p= !top to stop-1 do
        let a=stack.(p) in
        List.iter (fun b ->
          if a<>x || b<>y then (
            let other=if b>=high then outside b else rows.(b-low) in
            if bits != other then union bits other;
            add bits b
          )) graph.(a)
      done)
  in
  for u=low to high-1 do if index.(u-low)<0 then visit u done;
  rows
type tree = Leaf of int * int array array | Branch of tree * tree
let plain () =
  let omit = ref none in
  (fun e -> omit:=e), (fun () -> Leaf(0,solve 0 n !omit (fun _ -> assert false))),1,n
let incremental () =
  (* forbid cuts inside the span of any backward edge *)
  let end_at = Array.init n Fun.id in
  Array.iteri (fun u -> List.iter (fun v -> end_at.(v) <- max u end_at.(v))) graph;
  let pending=ref (-1) and until=ref 0 and cuts=ref [0,0] in
  for i=0 to n-2 do
    until := max !until end_at.(i);
    pending := max !pending (Symbol.whole_level (Symbol.nat (i+1)));
    if i>= !until then (
      if !pending>=k then cuts:=(i+1,!pending):: !cuts;
      pending:= -1)
  done;
  let bounds=Array.of_list (List.rev ((n,0):: !cuts)) in
  let m=Array.length bounds-1 in
  let pos i=fst bounds.(i) in
  let owner=Array.make n 0 and longest=ref 0 in
  for i=0 to m-1 do
    let len=pos(i+1)-pos i in
    Array.fill owner (pos i) len i; longest:=max len !longest
  done;
  let name i s=Symbol.tag (Symbol.nat (pos i)) s in
  let input=Array.init m (fun i -> cell (name i "edit") none) in
  let outputs=Array.init m (fun i -> thunk_at (name i "rows")) in
  let block i =
    let read v =
      let j=owner.(v) in
      (force outputs.(j)).(v-pos j) in
    solve (pos i) (pos(i+1)) (get input.(i)) read in
  Array.iteri (fun i _ -> ignore(thunk (name i "rows") block i)) outputs;
  let rec demand (l,h) =
    if h=l+1 then Leaf(pos l,force outputs.(l))
    else (
      let at=ref (l+1) in
      for j=l+2 to h-1 do
        if snd bounds.(j)>snd bounds.(!at) then at:=j
      done;
      let child a b = memo (Symbol.text (Printf.sprintf "range-%d-%d" (pos a) (pos b))) demand (a,b) in
      let right=child !at h in
      Branch(child l !at,right)) in
  let root=thunk (Symbol.text "closure") demand (0,m) in
  let last=ref 0 in
  (fun ((u,_) as e) -> if u>=0 then last:=owner.(u); put input.(!last) e),
  (fun () -> force root),m,!longest
let flatten tree =
  let rows=Array.make n [||] in
  let rec walk = function
    | Leaf(i,a) -> Array.blit a 0 rows i (Array.length a)
    | Branch(l,r) -> walk l;walk r in
  walk tree; rows
let check_ref (x,y) =
  let todo=Array.make n 0 and seen=Array.make n (-1) in
  Array.init n (fun src ->
    let bits=Array.make words 0 and count=ref 0 in
    let expand a=List.iter (fun b ->
      if (a<>x || b<>y) && seen.(b)<>src then (
        seen.(b)<-src;add bits b;todo.(!count)<-b;incr count)) graph.(a) in
    expand src;
    while !count>0 do decr count;expand todo.(!count) done;
    bits)
let changes a b =
  let num=ref 0 in
  Array.iteri (fun i row -> Array.iteri (fun j bits ->
    let v=ref (bits lxor b.(i).(j)) in
    while !v<>0 do incr num; v:= !v land (!v-1) done) row) a;
  !num
let () =
  set_mode (if mode="count" then Performance else Timing);Gc.full_major();
  let t=Sys.time() in
  let submit,answer,m,longest=if inc then incremental() else plain() in
  let elapsed=ref (Sys.time()-.t) and prev=ref [||] in
  for i=0 to 32 do
    reset_stats();signals:=0;visited:=0;
    let edit=if i mod 2=1 then edits.(i/2) else none in
    let start=Sys.time() in
    if i>0 then submit edit;
    let out=Sys.opaque_identity (answer()) in
    elapsed:= !elapsed+.(Sys.time()-.start);
    let s=stats() in
    let pairs=if mode="count" || mode="check" then (
      let rows=flatten out in
      if mode="check" then assert(rows=check_ref edit);
      let d=if i=0 then 0 else changes !prev rows in
      prev:=rows;d) else 0 in
    Printf.printf "%.0f %d %d %d %d %d %d %d %d %d %d %d\n"
      (!elapsed*.1e6) !signals s.reevaluations s.misses s.gets s.forces !visited pairs m longest (fst edit) (snd edit)
  done
