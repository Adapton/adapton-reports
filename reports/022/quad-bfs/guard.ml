(* A local proof of disconnection. Stop as soon as the component
   reaches the edge of the diamond. The radius limits geometry, not work chunks. *)
let guard_pops=ref 0
let trapped probe=
 let seen=ref [] in
 let rec escapes u=
  if List.mem u !seen || not(probe u) then false else (
   bump guard_pops;
   seen:=u:: !seen;
   man u start>=6 || u=goal ||
    (let found=ref false in
     neighbors u(fun v->if not !found then found:=escapes v);
     !found))
 in not(escapes start)
let guard_read u=match lookup !scene u with None->true
 | Some(_,c)->(get_at c projections.(u):bool option)=None
let guarded ()=
 if trapped guard_read then (-1,-1) else memo (Symbol.text "route") weighted ()
let plain_search ()=
 if Sys.argv.(7)="guard" && trapped free then (-1,-1) else weighted ()
