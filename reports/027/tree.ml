(* Explicit input level tree, split by the same maximum-level rule as Loop.tree.
   Each declaration chunk retains its own editable source cell. *)
type 'a branch = Branch of 'a branch cell option * 'a * 'a branch cell option
let incremental init f=
 let items=Array.map(fun(a,b)->sym a,(cell(name "src" a)(a,b,-1),cell_at(name "out" a)))chunks in
 let context=Symbol.text "scope" in
 let initial=cell(Symbol.call context(Symbol.text "init"))init in
 let outputs=Array.map(fun(s,_)->cell_at(Loop.value_name context s))items in
 let rec build lo hi=
  if lo>=hi then None else (
   let level i=Symbol.level(fst items.(i)) in
   let mid=ref lo in
   for i=lo+1 to hi-1 do if level i>level !mid then mid:=i done;
   let i= !mid in
   let left=build lo i in let right=build(i+1)hi in
   let s,input=items.(i)in
   let before=if i=0 then initial else outputs.(i-1) in
   Some(cell(Symbol.tag s "branch")(Branch(left,(before,s,input,outputs.(i)),right)))) in
 let tree=Option.get(build 0 m) in
 let rec visit t=
  let Branch(left,((before,s,_,_)as item),right)=get t in
  let child c=memo(Symbol.tag(cell_name c)"visit")visit c in
  Option.iter child left;
  memo(Loop.step_name context s)Loop.run_chunk(f,before,[|let _,_,input,dest=item in s,input,dest|]);
  Option.iter child right in
 let root=thunk (Symbol.text "demand")visit tree in
 let edit j x=let a,b=chunks.(j) in poke (fst(snd items.(j))) (a,b,x) in
 let ask ()=force root in
 let inspect ()=Array.map(fun(_,(_,dst))->Option.get(peek dst))items in
 edit,ask,inspect
