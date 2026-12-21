(* Structural test, separate from the timed square products. Each ID owns
   an immutable vector of length 8. A row and a column determine a tile entry. *)
open Engine
type axis = Chunk of int list | Cut of int * int
type output = Tile of int list * int list * int array array | Fork of bool * output * output
let level i = Symbol.whole_level (Symbol.nat i)
let k = 6
let n = 4096
let vectors = Array.init (n+100000) (fun i -> Array.init 8 (fun j -> 1+(i*7+j*3+i/13) mod 47))
let dot i j =
  let s = ref 0 in
  for v=0 to 7 do s := !s + vectors.(i).(v)*vectors.(j).(v) done; !s
let axis_name side id = Symbol.tag (Symbol.nat id) side
let handle side id : axis cell = cell_at (axis_name side id)
(* Outer fixture builds a specification, publishing only changed records.
   ID 0 anchors the first chunk. Odd names distinguish separator forks. *)
let publish side =
  let old = Hashtbl.create 128 in
  let set id x =
    if Hashtbl.find_opt old id <> Some x then (
      ignore (cell (axis_name side id) x); Hashtbl.replace old id x);
    id in
  let rec chunks id acc = function
  | [] -> [id,set (2*id) (Chunk (List.rev acc))]
  | h::t when level h >= k ->
      (id,set (2*id) (Chunk (List.rev acc))) :: chunks h [h] t
  | h::t -> chunks id (h::acc) t in
  let rec tree = function
  | [_,id] -> id
  | h::t ->
      let pick a b = if level b > level a then b else a in
      let pivot = List.fold_left pick (fst (List.hd t)) (List.map fst t) in
      let rec partition acc = function
      | (id,_)::_ as right when id=pivot -> List.rev acc,right
      | x::xs -> partition (x::acc) xs
      | [] -> assert false in
      let l,r = partition [h] t in
      set (2*pivot+1) (Cut (tree l,tree r))
  | [] -> assert false in
  fun ids -> tree (chunks 0 [] ids)
let rows = publish "row"
let cols = publish "col"
let initial = List.init n Fun.id
let () = set_mode Performance
let roots = cell (Symbol.text "axes") (rows initial,cols initial)
let tiles = ref 0
let rec product (i,j) =
  let child a b = memo (Symbol.text (Printf.sprintf "tile/%d/%d" a b)) product (a,b) in
  let priority a = if a mod 2 = 0 then -1 else level (a/2) in
  if priority i >= priority j && priority i >= 0 then (
    match get (handle "row" i) with
    | Cut (l,r) -> Fork (true,child l j,child r j)
    | _ -> assert false)
  else if priority j >= 0 then (
    match get (handle "col" j) with
    | Cut (l,r) -> Fork (false,child i l,child i r)
    | _ -> assert false)
  else match get (handle "row" i),get (handle "col" j) with
  | Chunk rs,Chunk cs ->
      incr tiles;
      let js = Array.of_list cs in
      Tile (rs,cs,Array.map (fun r -> Array.map (dot r) js) (Array.of_list rs))
  | _ -> assert false
let root = thunk (Symbol.text "product") (fun () -> product (get roots)) ()
(* Verify after sampling counters, including axis order and every value. *)
let check rs cs result =
  let r = Array.of_list rs and c = Array.of_list cs in
  let rec visit i j = function
  | Fork (vertical,a,b) ->
      let h,w = visit i j a in
      if vertical then (let h2,w2 = visit (i+h) j b in assert (w=w2);h+h2,w)
      else (let h2,w2 = visit i (j+w) b in assert (h=h2);h,w+w2)
  | Tile (xs,ys,z) ->
      List.iteri (fun u x -> assert (x=r.(i+u));
        List.iteri (fun v y -> assert (y=c.(j+v) && z.(u).(v)=dot x y)) ys) xs;
      List.length xs,List.length ys in
  assert (visit 0 0 result = (Array.length r,Array.length c))
let run label rs cs =
  reset_stats (); tiles := 0;
  let pair = rows rs,cols cs in
  if get roots <> pair then put roots pair;
  let output = force root in
  let s = stats () in
  Printf.printf "%s,%d,%d,%d\n%!" label !tiles s.reevaluations s.misses;
  check rs cs output
let () =
  print_endline "edit,tiles,reevaluations,misses";
  run "initial" initial initial;
  List.iter (fun (tag,pred) ->
    let rec choose i = if pred (level i) then i else choose (i+1) in
    let id = choose n in
    let extra = List.concat_map (fun i -> if i=n/3 then [id;i] else [i]) initial in
    List.iter (fun (axis,a,b) ->
      run ("insert-"^axis^tag) a b;
      run ("delete-"^axis^tag) initial initial)
      ["row",extra,initial; "column",initial,extra])
    ["-interior",(fun l -> l<k); "-separator",(fun l -> l=k)]
