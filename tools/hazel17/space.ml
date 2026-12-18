(* Appendix B. Link with the OCaml 5.3.0 adapton.cmxa library.
   Run each pair in a fresh process: ./space 400 B1 (or B5 or direct).
   Columns: n, method, stage, nodes, edges, live bytes above baseline,
   gets, puts, analyses, CPU ms. The latter four are per demand. *)
module A = Adapton
module H = A.Hash_trie
module L = A.Loop
let sym = A.Symbol.text
let n = int_of_string Sys.argv.(1)
let method_ = Sys.argv.(2)
let direct = method_ = "direct"
let depth = match method_ with
  | "direct" -> 0 | "B1" -> H.depth_for n
  | "B5" -> max 0 (H.depth_for n - 4) | _ -> invalid_arg "method"
let slot x = sym ("export-" ^ x)
let lookup env x =
  if direct then A.get (A.cell_at (slot x)) else Option.get (H.find env (sym x))
let checks = ref 0
(* 0 = Int, 1 = Float. Later b's use a as a guard and inherit the previous b. *)
let analyze (env,i,literal) =
  incr checks;
  if i mod 2 = 0 then literal else
    let j = i / 2 in
    let guard = lookup env ("a" ^ string_of_int j) in
    if j = 0 then guard else lookup env ("b" ^ string_of_int (j-1))
let key i = (if i mod 2 = 0 then "a" else "b") ^ string_of_int (i/2)
let step before _ (i,literal) =
  let env = A.get before and x = key i in
  let value = A.memo (sym ("analyze-" ^ x)) analyze (env,i,literal) in
  if direct then (ignore (A.cell (slot x) value); env)
  else H.add env ~name:(sym ("ctx-" ^ x)) (sym x) value
let bytes () =
  Gc.compact ();
  (Gc.stat ()).live_words * (Sys.word_size / 8)
let () =
  assert (n >= 2 && n mod 2 = 0);
  let history = Sys.getenv_opt "TRACE" = Some "1" in
  A.set_mode (if history then A.History else A.Performance);
  A.reset ();
  let base = bytes () in
  let start = ref (Sys.time ()) in
  let init = H.empty ~name:(sym "ctx") ~depth in
  let lp = L.make ~name:(sym "defs") ~k:0
      (Array.init n (fun i -> sym (key i), (i,0))) ~init step in
  let demand stage expected count =
    let env = L.run lp in
    let ms = (Sys.time () -. !start) *. 1000. in
    let nodes,edges = A.graph_size () and s = A.stats () in
    let retained = bytes () - base in
    assert (!checks = count);
    assert (lookup env (key (n-1)) = expected);
    if not history then Printf.printf "%d,%s,%s,%d,%d,%d,%d,%d,%d,%.6f\n%!" n method_ stage nodes edges retained s.gets s.puts !checks ms;
    checks := 0; A.reset_stats ()
  in
  demand "initial" 0 n;
  start := Sys.time ();
  L.replace lp 0 (0,1);
  demand "cascade" 1 (1+n/2);
  if history then print_endline (A.History.to_json (A.history ()));
  ignore (Sys.opaque_identity lp)
