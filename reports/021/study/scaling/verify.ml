(* Compare the full ordered boundary to an independent integer monotone chain.
   Deleting a nonvertex or restoring any vertex restores the initial reference. *)
external orient : int array -> int array -> int -> int -> int -> int = "orient" [@@noalloc]
let ()=
 set_mode Timing;
 let order=Array.init n Fun.id in
 Array.sort(fun i j->if before i j then -1 else if before j i then 1 else 0)order;
 let chain upper skip=
  let s=Array.make n 0 and k=ref 0 in
  Array.iter(fun x->if x<>skip then(
   while !k>1 && (let z=orient xs initial s.(!k-2) s.(!k-1) x in if upper then z>=0 else z<=0)do decr k done;
   s.(!k)<-x;incr k))order;Array.sub s 0 !k in
 let u=chain true (-1) and l=chain false (-1)in
 let hull=Array.length u+Array.length l-2 in
 if scenario="circle"then assert(hull=n);
 let boundary=Array.make n false in
 Array.iter(fun i->boundary.(i)<-true)u;Array.iter(fun i->boundary.(i)<-true)l;
 let update,ask,_,_,_=build true in
 let same a b skip=
  let k=ref 0 in Array.iter(fun x->if x<>skip then(assert(b.(!k)=x);incr k))a;
  assert(!k=Array.length b)in
 let check skip=
  let a,b=ask()in
  if skip>=0 && boundary.(skip)&&scenario<>"circle"then(
    assert(a=chain true skip);assert(b=chain false skip))
  else(same u a skip;same l b skip)in
 check (-1);Array.iter(fun i->update i false;check i;update i true;check (-1))changes;
 Printf.printf "%d,%s,%d,%d,129\n" n scenario seed hull
