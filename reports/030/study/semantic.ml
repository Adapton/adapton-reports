(* One external answer must contain the hull and a separate read of its publication. *)
module A = Adapton
module I = Incremental.Make ()

let parse file =
  let tasks = ref [] and edits = ref [] in
  In_channel.with_open_text file (fun ic ->
    In_channel.input_lines ic |> List.iter (fun line ->
      match String.split_on_char ' ' line with
      | ["cell"; "present"; flag] -> edits := (flag="1") :: !edits
      | "task" :: name :: op -> tasks := (name,op) :: !tasks
      | ["demand"; "demand"] -> ()
      | _ -> failwith "bad plan"));
  List.rev !tasks, List.rev !edits

let sequential incremental tasks =
  let nodes = Hashtbl.create 128 in
  let sym = A.Symbol.text in
  let flag = ref true and output = ref [] in
  let present = if incremental then Some (A.cell (sym "present") true) else None in
  let demand name = (Hashtbl.find nodes name) () in
  List.iter (fun (name,op) ->
    let body = match op with
      | ["end"; id] -> let x = int_of_string id in (fun () -> [x])
      | ["join"; left; right] -> (fun () ->
          let xs = demand left in xs @ demand right)
      | ["choose"; a; b] -> (fun () ->
          let yes = match present with Some c -> A.get c | None -> !flag in
          demand (if yes then a else b))
      | ["publish"; hull] -> (fun () ->
          let xs = demand hull in
          (if incremental then ignore (A.cell (sym "published") xs) else output := xs);
          xs)
      | ["first"] -> (fun () ->
          let xs = if incremental then A.get (A.cell_at (sym "published")) else !output in
          [List.hd xs])
      | ["wrap"; x] -> (fun () -> demand x)
      | _ -> failwith "unknown task" in
    let read = if incremental then
        let t = A.thunk (sym name) body () in fun () -> A.force t
      else body in
    Hashtbl.add nodes name read) tasks;
  fun initial value ->
    if not initial then (match present with Some c -> A.put c value | None -> flag := value);
    demand "demand"

let incremental mode tasks =
  let present = I.Var.create true and published = I.Var.create [] in
  let nodes = Hashtbl.create 128 in
  let get = Hashtbl.find nodes in
  let first = function [] -> [-1] | x::_ -> [x] in
  List.iter (fun (name,op) ->
    let node = match op with
      | ["end"; id] -> I.const [int_of_string id]
      | ["join"; l; r] -> I.map2 (get l) (get r) ~f:( @ )
      | ["choose"; a; b] ->
          I.bind (I.Var.watch present) ~f:(fun flag -> get (if flag then a else b))
      | ["publish"; hull] ->
          I.map (get hull) ~f:(fun xs -> I.Var.set published xs; xs)
      | ["first"] when mode="latest" ->
          (* The edge enforces ordering. Read back the variable, ignoring the edge value. *)
          I.map (get "publisher") ~f:(fun _ -> first (I.Var.latest_value published))
      | ["first"] -> I.map (I.Var.watch published) ~f:first
      | ["wrap"; x] -> I.map (get x) ~f:Fun.id
      | _ -> failwith "unknown task" in
    Hashtbl.add nodes name node) tasks;
  let root = I.observe (get "demand") in
  fun initial value ->
    if not initial then I.Var.set present value;
    I.stabilize ();
    if mode="twice" then I.stabilize ();
    I.Observer.value_exn root

let () =
  let method_name = Sys.argv.(1) in
  let tasks,edits = parse Sys.argv.(2) in
  assert (List.hd edits);
  A.set_mode A.Timing;
  let make = match method_name with
    | "adapton" -> sequential true | "fresh" -> sequential false
    | "latest" | "twice" | "watch" -> incremental method_name
    | _ -> invalid_arg "method" in
  let now = Mtime_clock.elapsed_ns in
  let start = now () in
  let ask = make tasks in
  let times = List.mapi (fun i present ->
    let t = if i=0 then start else now () in
    let answer = Sys.opaque_identity (ask (i=0) present) in
    let elapsed = Int64.sub (now ()) t in
    if Sys.argv.(3)="check" then
      print_endline (String.concat " " (List.map string_of_int answer));
    elapsed) edits in
  if Sys.argv.(3)="time" then List.iter (Printf.printf "%Ld\n") times
