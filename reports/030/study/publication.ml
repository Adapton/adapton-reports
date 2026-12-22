(* Untimed. Compare a deferred Var write with an explicit dependency. *)
module I = Incremental.Make ()
let () =
  let source = I.Var.create 1 and output = I.Var.create 0 in
  let publish = I.map (I.Var.watch source) ~f:(fun x -> I.Var.set output x; x) in
  let direct = I.map publish ~f:Fun.id in
  let read = I.map (I.Var.watch output) ~f:Fun.id in
  let pair = I.observe (I.map2 direct read ~f:(fun x y -> x,y)) in
  List.iter (fun x ->
    I.Var.set source x;
    I.stabilize ();
    let a,b = I.Observer.value_exn pair in
    Printf.printf "PUBLICATION input=%d direct=%d via_var=%d\n" x a b;
    assert (x=a)) [1;2;3]
