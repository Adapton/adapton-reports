  let env = ref (I.const 0) in
  let leaves = Array.map (fun src ->
    let checked = I.map2 !env (I.Var.watch src) ~f:(fun old input ->
      check (fun () -> old) input) in
    env := I.map2 !env checked ~f:(fun old (bound,v,_) -> if bound then v else old);
    I.map checked ~f:(fun (_,_,r) -> Leaf r)) inputs in
