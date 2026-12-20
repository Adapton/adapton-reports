(* All points in a nonempty filtered segment have positive signed area.
   Input order is increasing x, including on the lower hull. *)
let peek_best (a,b) best chunk =
  Array.iter (fun (_,i) ->
    let y = Option.get (peek !cells.(i)) in
    let area = cross a b (i,y) in
    if area > snd !best then best := (i,area)) chunk

let confirm ((a,b) as line) winner chunks =
  let p = point winner in
  let score = cross a b p in
  L.iter (Array.iter (fun (_,i) ->
    if i <> winner then (
      let limit = if i < winner then score - 1 else score in
      if above true line i limit then failwith "inconsistent winner"
    ))) chunks;
  p,score

let peek_leaf ((_,line),chunk) =
  let best = ref (-1,0) in
  peek_best line best chunk;
  let (i,_),score = confirm line (fst !best) [chunk] in
  i,score

(* Read membership normally. Only the search for the best y peeks.
   Retain array references just for the lifetime of this evaluation. *)
let peek_segment (line,t) =
  let best = ref (-1,0) and chunks = ref [] in
  let rec visit node = match get node with
    | Empty -> ()
    | Element (_,xs) ->
        peek_best line best xs;
        chunks := xs :: !chunks
    | Binary {left;right;_} -> visit left; visit right
  in
  visit t;
  fst (confirm line (fst !best) !chunks)

let method_id=ref "scan"
let champion arg =
  match !method_id with
  | "leaf" | "leaf5" -> peek_leaf arg
  | _ -> running arg
