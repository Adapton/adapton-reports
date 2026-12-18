(* Run "rename 100 B1 fresh", "rename 100 direct toggle", etc.
   The last definition is unused. All other definitions stay in the loop.
   Mode "missing" instead changes the first binder with a live use in step 1. *)
module A = Adapton
module H = A.Hash_trie
module L = A.Loop
let sym = A.Symbol.text
let n = int_of_string Sys.argv.(1)
let kind = Sys.argv.(2)
let mode = Sys.argv.(3)
let direct = kind = "direct"
let depth = match kind with
  | "direct" -> 0 | "B1" -> H.depth_for n
  | "B5" -> max 0 (H.depth_for n - 4) | _ -> invalid_arg "method"
let slot x = sym ("export-" ^ x)
let checks = ref 0
let analyze (env,i,x) =
  incr checks;
  let ty =
    if i <> 1 then 1
    else if direct then A.get (A.cell_at (slot "x0"))
    else Option.value (H.find env (sym "x0")) ~default:0
  in x,ty
let step before id (i,x) =
  let env = A.get before in
  let x,ty = A.memo (A.Symbol.tag id "analysis") analyze (env,i,x) in
  if direct then (ignore (A.cell (slot x) ty); env)
  else H.add env ~name:(A.Symbol.tag id "ctx") (sym x) ty
let bytes () = Gc.compact (); (Gc.stat ()).live_words * (Sys.word_size / 8)
let () =
  assert (n >= 3);
  A.set_mode A.Performance;
  let base = bytes () in
  let lp = L.make ~name:(sym "defs") ~k:0
    (Array.init n (fun i -> sym ("def" ^ string_of_int i), (i,"x" ^ string_of_int i)))
    ~init:(H.empty ~name:(sym "ctx") ~depth) step in
  ignore (L.run lp);
  if mode="missing" then (
    L.replace lp 0 (0,"fresh");
    let env = L.run lp in
    let actual = if direct then A.get (A.cell_at (slot "x1"))
      else Option.get (H.find env (sym "x1")) in
    Printf.printf "%s expected 0 (unbound), got %d\n" kind actual
  ) else (
    let prev = ref 0 in
    List.iter (fun limit ->
      checks := 0;
      let t = Sys.time () in
      for j = !prev+1 to limit do
        let k = match mode with "toggle" -> j mod 2 | "fresh" -> j | _ -> invalid_arg "mode" in
        let x = "z" ^ string_of_int k in
        L.replace lp (n-1) (n-1,x);
        ignore (L.run lp)
      done;
      let elapsed = Sys.time () -. t in
      let nodes,edges = A.graph_size () in
      let retained = bytes () - base in
      assert (!checks=limit - !prev);
      Printf.printf "%d,%s,%s,%d,%d,%d,%d,%d,%.6f\n%!"
        n kind mode !prev limit nodes edges retained (elapsed *. 1000.);
      prev := limit
    ) (if n=4 then [0;100;1000;10000;50000;200000] else [0;100;1000;10000;50000]);
    ignore (Sys.opaque_identity lp))
