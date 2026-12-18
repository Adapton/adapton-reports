(* Fixed-order, nonrecursive lets. Each site exports one scalar and may use
   one earlier name. Site IDs are indices only because positions never move. *)
module A = Adapton
module L = A.Loop
module Sites = Set.Make(Int)
type rhs = Literal of int | Use of string
type input = { site : int; name : string; rhs : rhs; target : int option }
let sym = A.Symbol.text
let slot i = A.Symbol.call (sym "export") (A.Symbol.nat i)
let checks = ref 0
let read i : int = A.get (A.cell_at (slot i))
let analyze item =
  incr checks;
  match item.rhs, item.target with
  | Literal tag, _ -> tag
  | Use _, None -> 0 (* unbound *)
  | Use _, Some i -> read i
let step before id item =
  let state = A.get before in
  let ty = A.memo (A.Symbol.tag id "analysis") analyze item in
  ignore (A.cell (slot item.site) ty);
  state

let bucket index x = Option.value (Hashtbl.find_opt index x) ~default:Sites.empty
let add index x i = Hashtbl.replace index x (Sites.add i (bucket index x))
let remove index x i =
  let rest = Sites.remove i (bucket index x) in
  if Sites.is_empty rest then Hashtbl.remove index x else Hashtbl.replace index x rest
let resolve defs i = function
  | Literal _ -> None
  | Use x -> Sites.find_last_opt (fun j -> j < i) (bucket defs x)

let make program =
  let defs = Hashtbl.create 16 and uses = Hashtbl.create 16 in
  let items = Array.mapi (fun site (name,rhs) ->
    let target = resolve defs site rhs in
    add defs name site;
    (match rhs with Literal _ -> () | Use x -> add uses x site);
    {site;name;rhs;target}) program in
  let lp = L.make ~name:(sym "defs") ~k:0
    (Array.mapi (fun i x -> sym ("def" ^ string_of_int i),x) items)
    ~init:(A.Hash_trie.empty ~name:(sym "ctx") ~depth:0) step in
  let demand () = ignore (L.run lp) in
  demand ();
  let update item =
    items.(item.site) <- item;
    L.replace lp item.site item in
  let refresh i =
    let item = items.(i) in
    let target = resolve defs i item.rhs in
    if target <> item.target then update {item with target} in
  let rename i name =
    let old = items.(i).name in
    if name <> old then begin
      remove defs old i;
      add defs name i;
      update {items.(i) with name};
      (* Include unresolved uses. Equal types need not imply equal producers. *)
      Sites.iter refresh (bucket uses old);
      Sites.iter refresh (bucket uses name)
    end;
    demand () in
  let literal i tag =
    (match items.(i).rhs with Use _ -> invalid_arg "literal" | Literal _ -> ());
    update {items.(i) with rhs = Literal tag};
    demand () in
  rename, literal, (fun i -> items.(i).target), (fun () -> Hashtbl.length defs)

let test () =
  let p = [|"x",Literal 1; "a",Use "x"; "z",Literal 1; "b",Use "x"; "c",Use "z"|] in
  let rename,literal,target,size = make p in
  let check () =
    let values = Array.make (Array.length p) 0 in
    Array.iteri (fun i (_,rhs) ->
      let rec nearest x j = if j < 0 then None else if fst p.(j)=x then Some j else nearest x (j-1) in
      let producer = match rhs with Use x -> nearest x (i-1) | _ -> None in
      values.(i) <- (match rhs,producer with Literal t,_ -> t | Use _,None -> 0 | Use _,Some j -> values.(j));
      assert (target i = producer && read i = values.(i))) p;
    assert (size () = List.length (List.sort_uniq String.compare (Array.to_list (Array.map fst p)))) in
  let bind i x = p.(i) <- (x,snd p.(i)); rename i x; check () in
  let edit i v = p.(i) <- (fst p.(i),Literal v); literal i v; check () in
  check (); bind 2 "x"; edit 0 2; bind 2 "z"; bind 0 "q"; bind 0 "x";
  let rng = Random.State.make [|17|] in
  for _ = 1 to 1000 do
    if Random.State.bool rng then edit (2 * Random.State.int rng 2) (1 + Random.State.int rng 2)
    else bind (Random.State.int rng 5) [|"x";"z";"a";"b";"c";"q"|].(Random.State.int rng 6)
  done

let bytes () = Gc.compact (); (Gc.stat ()).live_words * (Sys.word_size / 8)
let () =
  if Sys.argv.(1)="test" then test () else
  let n = int_of_string Sys.argv.(1) and mode = Sys.argv.(2) in
  A.set_mode A.Performance;
  let base = bytes () in
  let rename,_,_,size = make (Array.init n (fun i ->
      "x" ^ string_of_int i, if i=1 then Use "x0" else Literal 1)) in
  let prev = ref 0 and initial = A.graph_size () in
  List.iter (fun limit ->
    checks := 0;
    let t = Sys.time () in
    for j = !prev+1 to limit do
      let k = match mode with "toggle" -> j mod 2 | "fresh" -> j | _ -> invalid_arg "mode" in
      rename (n-1) ("z" ^ string_of_int k)
    done;
    let elapsed = Sys.time () -. t in
    let nodes,edges = A.graph_size () in
    let retained = bytes () - base in
    assert (!checks=limit - !prev && size ()=n && (nodes,edges)=initial);
    Printf.printf "%d,stable,%s,%d,%d,%d,%d,%d,%.6f\n%!"
      n mode !prev limit nodes edges retained (elapsed *. 1000.);
    prev := limit
  ) (if n=4 then [0;100;1000;10000;50000;200000] else [0;100;1000;10000;50000]);
  let _keep_alive = Sys.opaque_identity rename in ()
