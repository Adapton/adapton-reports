(* Each original level-7 leaf is already a named subproblem. Refine it
   along its surviving input gaps, using the rightmost maximum on ties
   (the <= tie rule in Level_tree.from_list_rec). *)
let threshold=ref (-1)
let rec compete ((arg,xs) as job) =
  let len=Array.length xs in
  let gap=ref 0 and high=ref (-1) in
  for i=1 to len-1 do
    let h=Symbol.level (fst xs.(i)) in
    if h>= !high then (gap:=i; high:=h)
  done;
  if !high < !threshold * Symbol.level_unit then champion job
  else (
    let j= !gap in
    let anchor=fst xs.(j) in
    let left=memo (Symbol.tag anchor "matchL") compete (arg,Array.sub xs 0 j) in
    let right=memo (Symbol.tag anchor "matchR") compete (arg,Array.sub xs j (len-j)) in
    if snd left >= snd right then left else right)

(* Use the original champion function unchanged for Scan. *)
let leaf s arg xs =
  let f=if !threshold<0 then champion else compete in
  memo (Symbol.tag s "leaf") f (arg,xs)
