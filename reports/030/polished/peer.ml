(* Adapter for Report 026. Share its checker, source chunks and verification. *)
module I = Incremental.Make ()
type tree = Leaf of int array | Pair of tree * tree
let peer () =
  I.State.set_max_height_allowed I.State.t 8192;
  let inputs = Array.map (fun (a,b) -> I.Var.create (a,b,-1)) chunks in
  let env = Array.init width (fun _ -> I.const 0) in
  let leaves = Array.map (fun src ->
    let before = I.all (Array.to_list env) in
    let checked = I.map2 before (I.Var.watch src) ~f:(fun old input ->
      check (Array.get (Array.of_list old)) input) in
    Array.iteri (fun i prev ->
      env.(i) <- I.map2 prev checked ~f:(fun v (mask,u,_) ->
        if has mask i then u.(i) else v)) env;
    I.map checked ~f:(fun (_,_,r) -> Leaf r)) inputs in
  let rec join a b =
    if b-a=1 then leaves.(a) else
    let mid=(a+b)/2 in
    I.map2 (join a mid) (join mid b) ~f:(fun l r -> Pair(l,r)) in
  let root=I.observe (join 0 m) in
  let edit j x=let a,b=chunks.(j) in I.Var.set inputs.(j) (a,b,x) in
  let ask ()=I.stabilize (); ignore(I.Observer.value_exn root) in
  let inspect ()=
    let rec flatten t acc=match t with
      | Leaf r -> r::acc
      | Pair(l,r) -> flatten l (flatten r acc) in
    Array.of_list (flatten (I.Observer.value_exn root) []) in
  edit,ask,inspect
