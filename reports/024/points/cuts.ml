type repr=Absolute|Relative
type cut=Still|Shift of int*int|Cross of bool*int*int
type entry=Items of point array | Sub of (int*int*int*int*entry cell) option array
let axis vertical x y=if vertical then x else y
let delta vertical width=if vertical then width,0 else 0,width
let local change x y side=match change with
 |Cross(v,pos,width)->
   let lo=axis v x y in
   if pos<=lo then (let a,b=delta v width in Shift(a,b))
   else if pos>=lo+side then Still else change
 |_->change
let extent side=function
 |Cross(v,_,w)->let dx,dy=delta v w in side+dx,side+dy
 |_->side,side
let rec emit (repr,path,q,x,y,side,change)=
 let v=match q with
 |Bucket(_,a)->
   let encode p=
    let dx,dy=match change with
     |Still->0,0|Shift(i,j)->i,j
     |Cross(v,t,w)->if axis v p.x p.y>=t then delta v w else 0,0 in
    let ox,oy=if repr=Relative then x,y else 0,0 in
    {p with x=p.x+dx-ox;y=p.y+dy-oy} in
   Items(if change=Still && (repr=Absolute || (x=0 && y=0)) then a else Array.map encode a)
 |Fork cs->
   let h=side/2 in
   Sub(Array.mapi(fun j t->match t with Bucket(_, [||])->None|_->
     let u=x+j mod 2*h and v=y+j/2*h in
     let part=local change u v h in
     let dx,dy=match part with Shift(a,b)->a,b|_->0,0 in
     let w,b=extent h part in
     let ox,oy,next=match repr with
      |Absolute->u+dx,v+dy,part
      |Relative->u-x+dx,v-y+dy,(match part with Shift _->Still|_->part) in
     let child=path^string_of_int j in
     let link=memo(Symbol.text("emit-"^child))emit(repr,child,t,u,v,h,next) in
     Some(ox,oy,w,b,link))cs) in
 cell(Symbol.text path)v
let demand (repr,t,gap)=
 let q=memo(Symbol.text "partition")reduce t in
 emit(repr,"Q",q,0,0,65536,get gap)
let rec split_stats v t=function
 |Bucket(_,a)->
   let m=Array.fold_left(fun i p->if axis v p.x p.y<t then i+1 else i)0 a in
   (if m>0 && m<Array.length a then 1 else 0),Array.length a-m
 |Fork cs->Array.fold_left(fun(i,j)c->let u,w=split_stats v t c in i+u,j+w)(0,0)cs
let schedule seed aligned=
 let tree k=let _,pts,_=generate 10000 k seed in classify 15 pts in
 let a=tree 8 and b=tree 9 and rng=R.make[|seed;892|]and used=Hashtbl.create 64 in
 Array.init 64(fun i->
  let v=i mod 2=0 in
  let rec choose()=
   let t=if aligned then 32768 else 1+R.int rng 65535 in
   let n,_=split_stats v t a and m,_=split_stats v t b in
   if not aligned && (min n m=0 ||Hashtbl.mem used(v,t)) then choose()
   else (Hashtbl.replace used(v,t)();Cross(v,t,256+32*i)) in choose())
let validate repr c points gap =
 let seen=Array.make(Array.length points)false in
 let v,t,w=match gap with Cross(v,t,w)->v,t,w|_->true,32768,0 in
 let left,top,right,bottom=if v then t-3000,1000,t+w+3000,64000 else 1000,t-3000,64000,t+w+3000 in
 let rec walk query x y width height c=
  if query && (x>=right||y>=bottom||x+width<=left||y+height<=top)then []else
  match Option.get(peek c)with
  |Items ps->Array.fold_left(fun acc p->
    let u,z=if repr=Absolute then p.x,p.y else x+p.x,y+p.y in
    let src=points.(p.id) in
    assert(u=src.x+(if v && src.x>=t then w else 0));
    assert(z=src.y+(if not v && src.y>=t then w else 0));
    assert(u>=x && u<x+width && z>=y && z<y+height);
    if not query then(assert(not seen.(p.id));seen.(p.id)<-true);
    if left<=u && u<right && top<=z && z<bottom then p.id::acc else acc)[]ps
  |Sub cs->Array.fold_left(fun acc->function None->acc|Some(a,b,l,h,d)->
    let u,z=if repr=Absolute then a,b else x+a,y+b in
    assert(u>=x && z>=y && u+l<=x+width && z+h<=y+height);
    walk query u z l h d @ acc)[]cs in
 let all query=walk query 0 0 (65536+if v then w else 0)(65536+if v then 0 else w)c in
 let ids=all false in assert(Array.for_all Fun.id seen);assert(all true=ids)
let run k seed rep aligned repr cuts =
 let n=10000 in
 let keys,pts,_=generate n k seed in
 let times=Array.make 129 0. in
 set_mode(if counts then Performance else Timing);Gc.full_major();
 let tag=Printf.sprintf "%d,%d,%d,%s,%s" k seed rep (if aligned then "mid"else "inside")
  (if repr=Relative then "relative_coord"else "absolute_coord")in
 let start=Sys.time()in
 let _,tree=prepare n (source keys pts k) in
 let gap=cell(Symbol.text "gap")Still in
 let root=thunk(Symbol.text "index")demand(repr,tree,gap)in
 for i=0 to 128 do
  let change=if i mod 2=0 then Still else cuts.(i/2)in
  if counts then (reset_stats();signals:=0;readers:=0;checks:=0);
  if i>0 then put gap change;
  let c=force root in
  times.(i)<-(Sys.time()-.start)*.1e6;
  if counts then(let s=stats()in Printf.printf "%s,%d,%d,%d,%d,%d,%d,%d,%d\n" tag i !signals !readers !checks s.reevaluations s.misses s.puts s.forces)
  else if not timed then validate repr c pts change
 done;
 if timed then (print_string tag;Array.iter(Printf.printf ",%.0f")times;print_newline())
let ()=L.iter(fun seed->L.iter(fun aligned->
 let cuts=schedule seed aligned in
 L.iter(fun k->
 if mode="check"then(
  let _,pts,_=generate 10000 k seed in let q=classify 15 pts in
  Array.iteri(fun i->function Cross(v,t,w)->let n,m=split_stats v t q in
   assert(if aligned then n=0 else n>0);
   Printf.printf "%d,%d,%s,%d,%s,%d,%d,%d,%d\n" k seed (if aligned then "mid"else "inside") i (if v then "x"else "y") t w n m|_->assert false)cuts);
 for rep=1 to (if timed then 6 else 1)do
  L.iter(fun r->run k seed rep aligned r cuts)(if (rep+seed)mod 2=0 then[Absolute;Relative]else[Relative;Absolute])
 done)[8;9])[false;true])[12345;12346;12347]
