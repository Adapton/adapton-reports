(* Untimed. Interpret the same specialized QuickHull plan as the Core ports. *)
module I = Incremental.Make ()

let () =
  let present = I.Var.create true in
  let published = I.Var.create [] in
  let nodes = Hashtbl.create 128 in
  let get = Hashtbl.find nodes in
  let read_first = List.hd in
  let compute = function
    | ["end"; id] -> I.const [int_of_string id]
    | ["join"; left; right] -> I.map2 (get left) (get right) ~f:( @ )
    | ["choose"; a; b] ->
        I.bind (I.Var.watch present) ~f:(fun flag -> get (if flag then a else b))
    | ["publish"; hull] ->
        I.map (get hull) ~f:(fun xs -> I.Var.set published xs; xs)
    | ["first"] ->
        I.map (I.Var.watch published) ~f:(function [] -> [-1] | xs -> [read_first xs])
    | ["wrap"; x] -> I.map (get x) ~f:Fun.id
    | _ -> failwith "unexpected endpoint operation"
  in
  let root = lazy (
    let direct = I.map (get "publisher") ~f:(fun xs -> [read_first xs]) in
    I.observe (I.map2 (get "demand") direct ~f:(fun result first -> result @ first)))
  in
  In_channel.with_open_text Sys.argv.(1) (fun ic ->
    In_channel.input_lines ic |> List.iter (fun line ->
      match String.split_on_char ' ' line with
      | ["cell"; "present"; flag] -> I.Var.set present (flag = "1")
      | "task" :: name :: op -> Hashtbl.add nodes name (compute op)
      | ["demand"; "demand"] ->
          let observer = Lazy.force root in
          I.stabilize ();
          let answer = I.Observer.value_exn observer in
          print_endline (String.concat " " (List.map string_of_int answer))
      | _ -> failwith "unexpected endpoint command"))
