open Core
open Haz3lcore
open Language
module H = Adapton.Hash_trie
module S = Adapton.Symbol
module L = Adapton.Loop

let version_name id = S.text ("ctx-" ^ id)
let version depth id : Ctx.entry H.t =
  let name = version_name id in
  let root = Adapton.cell_at (H.node_name name "/") in
  { name; depth; root }

let analyze_trie (prev, ann, p, def) =
  let ctx =
    List.fold_left (vars_of def) ~init:ctx0
      ~f:(fun ctx x ->
        match H.find prev (S.text x) with
        | Some entry -> Ctx.extend ctx entry
        | None -> ctx)
  in
  let m, out = analyze (ctx, ann, p, def) in
  let n = List.length out.entries - List.length ctx.entries in
  m, List.take out.entries n

let check_step before _ (ann, p, def, id) =
  let prev = Adapton.get before in
  let _, entries =
    Adapton.memo (S.text ("analyze-" ^ id))
      analyze_trie (prev, ann, p, def)
  in
  let vars =
    List.filter_map (List.rev entries)
      ~f:(fun (entry : Ctx.entry) ->
        match entry with
        | VarEntry { name; _ } -> Some (name, entry)
        | _ -> None)
  in

  let final = version_name id in
  let n = List.length vars in
  let _ =
    List.foldi vars ~init:prev ~f:(fun i t (x, entry) ->
      let name =
        if i = n - 1 then final else S.call final (S.text x)
      in
      H.add t ~name (S.text x) entry)
  in
  if n = 0 then
    ignore (Adapton.cell (H.node_name final "/")
              (Adapton.get prev.root));
  version prev.depth id

let start ~k ~bucket items =
  let depth =
    Int.max 0 (H.depth_for (Array.length items) + 1 - bucket)
  in
  let empty = H.empty ~name:(S.text "ctx") ~depth in
  let lp = L.make ~name:(S.text "defs") ~k
             items ~init:empty check_step in
  ignore (L.run lp);
  lp

let repair lp j input =
  L.replace lp j input;
  ignore (L.run lp)
