(* Independent exact all-pairs audit. Run from the ordinary, unedited scene. *)
let distances source=
 let d=Array.make n max_int and bins=Array.make 4 [] in
 let insert u p=let i=p mod 4 in bins.(i)<-u::bins.(i);d.(u)<-p in
 insert source 0;
 let rec pop p=
  let i=p mod 4 in
  List.iter(fun u->if d.(u)=p then neighbors u(fun v->
    let q=p+terrain.(v) in if q<d.(v) && free v then insert v q))bins.(i);
  bins.(i)<-[];
  if Array.exists ((<>)[]) bins then pop(p+1)
 in pop 0;d
let ()=
 let target=arg 8 in
 let remove i=let u=targets.(i-1)in let c=Option.get(lookup raw u)in c:=List.remove_assoc u !c in
 for i=1 to target-1 do remove i done;
 let tiles=List.init n Fun.id |> List.filter free in
 let old=List.map(fun u->u,distances u)tiles in
 remove target;
 let gained=ref 0 and shorter=ref 0 in
 List.iter(fun(u,a)->let b=distances u in
  List.iter(fun v->assert(b.(v)<=a.(v));
   if b.(v)<a.(v)then incr(if a.(v)=max_int then gained else shorter))tiles)old;
 let size=List.length tiles in
 let reach u=Array.fold_left(fun k x->if x=max_int then k else k+1)0(distances u)in
 Printf.printf "%d %d %d %d %d %d\n" size (size*(size-1)) !gained !shorter (reach start) (reach targets.(target-1))
