module I = Incremental.Make ()
type output = Empty | Chunk of Symbol.t * item array | Node of output * output
let peer chunks =
  let vars=Array.map (fun (_,b)-> I.Var.create b) chunks in
  let rec make a b =
    if b-a=1 then
      I.map (I.Var.watch vars.(a)) ~f:(fun block->
        let r=reverse block in
        if Array.length r=0 then Empty else Chunk(fst chunks.(a),r))
    else let mid=(a+b)/2 in
      I.map2 (make mid b) (make a mid) ~f:(fun r l->
        match r,l with Empty,v | v,Empty -> v | _ -> Node(r,l)) in
  let root=I.observe (make 0 (Array.length chunks)) in
  let edit j x=I.Var.set vars.(j) (x,snd(snd chunks.(j))) in
  let ask ()=I.stabilize (); ignore(I.Observer.value_exn root) in
  let rec walk t acc=match t with
    | Empty -> acc | Chunk(s,b) -> (s,b)::acc
    | Node(r,l) -> walk r (walk l acc) in
  edit,ask,(fun () -> walk (I.Observer.value_exn root) [])
