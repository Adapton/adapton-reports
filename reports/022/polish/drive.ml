 let vertices=Array.of_list(L.filter(fun i->i<>0 && i<>n-1)(Array.to_list u @ Array.to_list l))in
 let picks=match Sys.argv.(7)with
 |"random"->changes
 |"pivot"->let first=Array.fold_left(fun best i->if turn 0 (n-1) i>turn 0 (n-1) best then i else best) vertices.(0) vertices in
    Array.init 16(fun i->if i=0 then first else vertices.(i*Array.length vertices/16))
 |_->assert false in
 set_mode(if mode="count"then Performance else Timing);
 Gc.full_major();reset_stats();signals:=0;
 let time=ref 0. in
 let t=Sys.time()in
 let update,ask=if policy="fresh"then
   (fun i restore->active.(i)<-restore),(fun()->ignore(Sys.opaque_identity(fresh initial));None)
   else let put,ask,_,_,_=build()in put,ask in
 let emit j skip t=
  let tree=ask()in time:= !time+.(Sys.time()-.t)*.1e6;
  if mode="check"then (
   let upper,lower=if skip>=0 && boundary.(skip) && scenario<>"circle"then chain true skip,chain false skip else u,l in
   let arr=Dynarray.create()in
   let rec walk node=match get node with
   |Empty->assert false
   |Element(_,chunk)->Array.iter(fun(x,_)->Dynarray.add_last arr x)chunk
   |Binary{left;right;_}->walk left;walk right in
   (match tree with Some tr->walk tr|None->L.iter(fun(i,_)->Dynarray.add_last arr i)(fresh initial));
   let a=ref 0 in let expect i=if i<>skip then(assert(Dynarray.get arr !a=i);incr a)in
   Array.iter expect upper;for i=Array.length lower-2 downto 0 do expect lower.(i)done;
   assert(!a=Dynarray.length arr));
  let z=stats()in
  Printf.printf "%.0f %d %d %d %d %d %d\n" !time !signals z.reevaluations z.misses z.gets (!merged+ !scanned) hull in
 emit 0 (-1)t;
 Array.iteri(fun j i->for b=0 to 1 do
 reset_stats();signals:=0;merged:=0;scanned:=0;
 let t=Sys.time()in update i (b=1);emit (2*j+b+1)(if b=1 then -1 else i)t
 done)picks
