(* Optional edit selection only. Prefer binders reaching the most uses in later chunks. *)
let () =
  if Sys.getenv_opt "SCOPE_EDITS" = Some "reach" then (
    let last=Array.make width (-1) and count=Array.make n 0 in
    Array.iteri (fun i (key,op) ->
      if op<>0 then last.(key)<-i
      else let p=last.(key) in
        if owner.(i)<>owner.(p) then count.(p)<-count.(p)+1) program;
    let ranked=Array.copy candidates in
    Array.stable_sort (fun a b -> compare count.(b) count.(a)) ranked;
    Array.blit ranked 0 edits 0 (Array.length edits))
