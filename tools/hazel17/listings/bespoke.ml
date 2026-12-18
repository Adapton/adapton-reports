open Core
open Haz3lcore
open Language
module H = Adapton.Hash_trie
module S = Adapton.Symbol
module L = Adapton.Loop

let slot x = S.text ("export-" ^ x)

let analyze_trie (_prev, ann, p, def) =
  let ctx =
    List.fold_left (vars_of def) ~init:ctx0
      ~f:(fun ctx x ->
        let cell = Adapton.cell_at (slot x) in
        let entry = Adapton.get cell in
        Ctx.extend ctx entry)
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

  List.iter vars ~f:(fun (x, entry) ->
    ignore (Adapton.cell (slot x) entry));
  prev

let start items =
  let k = 0 in
  let depth = 0 in
  let empty = H.empty ~name:(S.text "ctx") ~depth in
  let lp = L.make ~name:(S.text "defs") ~k
             items ~init:empty check_step in
  ignore (L.run lp);
  lp

let repair lp j input =
  L.replace lp j input;
  ignore (L.run lp)
