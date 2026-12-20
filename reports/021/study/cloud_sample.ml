(* Independent of timed execution. Dump initial geometry for the figure. *)
let ()=if Sys.argv.(5)="sample" then (
 let h=fresh initial in
 let on=Array.make n false and chosen=Array.make n false in
 L.iter(fun(i,_)->on.(i)<-true)h;
 Array.iter(fun i->chosen.(i)<-true)changes;
 let a,b=(0,initial.(0)),(n-1,initial.(n-1))in
 let pt i=i,initial.(i)in
 let pivot a b=
   let w=ref 0 in
   for i=1 to n-2 do if cross a b (pt i)>cross a b (pt !w)then w:=i done;
   pt !w in
 let p=pivot a b and q=pivot b a in
 Array.iteri(fun i (x,y)->
    let z=pt i in
    let remains=cross a p z>0 || cross p b z>0 || cross b q z>0 || cross q a z>0 in
    Printf.printf "%d,%s,%d,%d,%d,%b,%b,%b,%b\n" seed scenario i x y on.(i) chosen.(i) remains (z=p||z=q))cloud;
 exit 0)
