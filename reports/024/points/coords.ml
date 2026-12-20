type repr=Absolute|Relative
type entry=Items of point array | Sub of (int*int*entry cell) option array
let rec emit (repr,path,q,x,y,side,sx,sy)=
 let v=match q with
 |Bucket(_,a)->
   let dx,dy=if repr=Relative then -x,-y else sx,sy in
   Items(if dx=0 && dy=0 then a else Array.map(fun p->{p with x=p.x+dx;y=p.y+dy})a)
 |Fork cs->
   let h=side/2 in
   Sub(Array.mapi(fun j t->match t with Bucket(_, [||])->None|_->
     let i=j mod 2 and k=j/2 in
     let u=x+h*i and v=y+h*k in
     let a,b=if path="Q" then sx*i,sy*k else sx,sy in
     let ox,oy,tx,ty=match repr with
      |Absolute->u+a,v+b,a,b
      |Relative->h*i+a,h*k+b,0,0 in
     let child=path^string_of_int j in
     let link=memo(Symbol.text("emit-"^child))emit(repr,child,t,u,v,h,tx,ty) in
     Some(ox,oy,link))cs) in
 cell(Symbol.text path)v
let demand (repr,t,gap)=
 let q=memo(Symbol.text "partition")reduce t in
 let dx,dy=get gap in
 emit(repr,"Q",q,0,0,65536,dx,dy)
let validate repr c points skip (dx,dy) =
 let all=Array.make(Array.length points)false in
 let inside x y=x>=7000 && y>=11000 && x<41000 && y<58000 in
 let rec visit query x y side c =
  if query && side<65536 && (x>=41000||y>=58000||x+side<=7000||y+side<=11000)then []else
  match Option.get(peek c)with
  |Items ps->Array.fold_left(fun acc p->
    let u,v=if repr=Absolute then p.x,p.y else x+p.x,y+p.y in
    let src=points.(p.id)in
    assert(u=src.x+src.x/32768*dx && v=src.y+src.y/32768*dy);
    assert(u>=x && u<x+side && v>=y && v<y+side);
    if not query then(assert(not all.(p.id));all.(p.id)<-true);
    if inside u v then p.id::acc else acc)[]ps
  |Sub cs->Array.fold_left(fun acc->function None->acc|Some(a,b,d)->
    let u,v=if repr=Absolute then a,b else x+a,y+b in
    visit query u v (side/2)d @ acc)[]cs in
 let ref_ids=visit false 0 0 65536 c in
 Array.iteri(fun i found->assert(found=(i<>skip)))all;
 assert(visit true 0 0 65536 c=ref_ids)
let run k seed rep seam repr =
 let n=10000 in
 let keys,pts,schedule=generate n k seed in
 let times=Array.make 129 0. in
 set_mode(if counts then Performance else Timing);Gc.full_major();
 let tag=Printf.sprintf "%d,%d,%d,%s,%s" k seed rep (if seam then "strip"else "point")
  (if repr=Relative then "relative_coord"else "absolute_coord")in
 let start=Sys.time()in
 let edit,tree=prepare n (source keys pts k) in
 let gap=cell(Symbol.text "gap")(0,0) in
 let root=thunk(Symbol.text "index")demand(repr,tree,gap)in
 for i=0 to 128 do
  let pair=max 0 ((i-1)/2) and odd=i mod 2=1 in
  let w=if seam&&odd then 256+32*pair else 0 in
  let delta=if pair mod 2=0 then w,0 else 0,w in
  if counts then (reset_stats();signals:=0;readers:=0;checks:=0);
  if i>0 then(if seam then put gap delta else edit schedule.(pair) odd);
  let c=force root in
  times.(i)<-(Sys.time()-.start)*.1e6;
  if counts then(let s=stats()in Printf.printf "%s,%d,%d,%d,%d,%d,%d,%d,%d\n" tag i !signals !readers !checks s.reevaluations s.misses s.puts s.forces)
  else if not timed then validate repr c pts (if not seam&&odd then schedule.(pair)else -1)delta
 done;
 if timed then (print_string tag;Array.iter(Printf.printf ",%.0f")times;print_newline())
let ()=L.iter(fun k->L.iter(fun seed->L.iter(fun seam->
 for rep=1 to (if timed then 3 else 1)do
  L.iter(run k seed rep seam)(if (rep+seed)mod 2=0 then[Absolute;Relative]else[Relative;Absolute])
 done)[false;true])[12345;12346;12347])[8;9]
