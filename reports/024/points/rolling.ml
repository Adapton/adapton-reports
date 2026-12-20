type repr=Absolute|Relative
type strip={vertical:bool;pos:int;width:int}
type obj={p:point;ex:int;ey:int}
type state={gaps:strip list;objects:obj list}
type action=Open of strip|Close of strip|Add of obj|Remove of obj
type entry=Items of point array | Sub of (int*int*int*int*entry cell) option array
let axis g x y=if g.vertical then x else y
let displacement gs x y =
 L.fold_left(fun (i,j) g->if axis g x y<g.pos then i,j
  else if g.vertical then i+g.width,j else i,j+g.width)(0,0)gs
let extent gs side=L.fold_left(fun (i,j) g->if g.vertical then i+g.width,j else i,j+g.width)(side,side)gs
let rec emit (repr,path,q,x,y,side,tx,ty,gs,os)=
 let v=match q with
 |Bucket(_,a)->
   let ox,oy=if repr=Relative then x,y else 0,0 in
   let encode p ex ey=
    let dx,dy=displacement gs p.x p.y in
    {p with x=p.x+tx+dx+ex-ox;y=p.y+ty+dy+ey-oy}in
   let xs=if gs=[] && tx=0 && ty=0 && ox=0 && oy=0 then a
    else Array.map(fun p->encode p 0 0)a in
   Items(if os=[] then xs else Array.append xs (Array.of_list(L.map(fun o->encode o.p o.ex o.ey)os)))
 |Fork cs->
   let h=side/2 in
   Sub(Array.mapi(fun j t->
    let u=x+j mod 2*h and v=y+j/2*h in
    let objects=L.filter(fun o->o.p.x>=u&&o.p.x<u+h&&o.p.y>=v&&o.p.y<v+h)os in
    match t,objects with Bucket(_, [||]),[]->None|_->
    let cuts=L.filter(fun g->let lo=axis g u v in lo<g.pos&&g.pos<=lo+h)gs in
    let dx,dy=displacement gs u v in
    let w,b=extent cuts h in
    let ax,ay,sx,sy=match repr with
     |Absolute->u+tx+dx,v+ty+dy,tx+dx,ty+dy
     |Relative->u-x+dx,v-y+dy,0,0 in
    let child=path^string_of_int j in
    let link=memo(Symbol.text("emit-"^child))emit(repr,child,t,u,v,h,sx,sy,cuts,objects)in
    Some(ax,ay,w,b,link))cs)in
 cell(Symbol.text path)v
let demand (repr,t,slot)=
 let q=memo(Symbol.text "partition")reduce t in
 let s=get slot in emit(repr,"Q",q,0,0,65536,0,0,s.gaps,s.objects)
let apply s=function
 |Open g->{s with gaps=g::s.gaps}
 |Close g->{s with gaps=L.filter((<>)g)s.gaps}
 |Add o->{s with objects=o::s.objects}
 |Remove o->{s with objects=L.filter(fun z->z.p.id<>o.p.id)s.objects}
let rec crosses g=function
 |Bucket(_,a)->Array.exists(fun p->axis g p.x p.y<g.pos)a && Array.exists(fun p->axis g p.x p.y>=g.pos)a
 |Fork a->Array.exists(crosses g)a
let schedule seed=
 let rng=R.make[|seed;892|]and used=Hashtbl.create 68 in
 let tree k=let _,ps,_=generate 10000 k seed in classify 15 ps in
 let a=tree 8 and b=tree 9 in
 let strips=Array.init 68(fun i->
  let rec draw()=
   let g={vertical=i mod 2=0;pos=1+R.int rng 65535;width=256+32*(i mod 64)}in
   let key=g.vertical,g.pos in
   if Hashtbl.mem used key||not(crosses g a&&crosses g b)then draw()
   else(Hashtbl.add used key ();g)in draw()) in
 let obj i second=
  let g=strips.(i) in let t=R.int rng 65536 in
  let u=1+g.width/(if second then 3 else 2) in
  let x,y,ex,ey=if g.vertical then g.pos-1,t,u,0 else t,g.pos-1,0,u in
  {p={id=10000+2*i+Bool.to_int second;x;y;mark=false};ex;ey} in
 let first=Array.init 68(fun i->obj i false)in
 let last=Array.mapi(fun i o->if i<4 then o else obj i true)first in
 let initial={gaps=Array.sub strips 0 4|>Array.to_list;objects=Array.sub last 0 4|>Array.to_list}in
 let actions=Array.init 64(fun j->let i=j+4 in
  [|Open strips.(i);Add first.(i);Remove last.(j);Close strips.(j);Add last.(i);Remove first.(i)|]) in
 initial,Array.concat(Array.to_list actions)
let kind=function Open _->"open"|Close _->"close"|Add _->"add"|Remove _->"remove"
(* Independent world oracle. Move existing world points at each edit. *)
let position gaps x y=
 let shift vert p=L.fold_left(fun a g->if g.vertical=vert&&g.pos<=p then a+g.width else a)p gaps in
 shift true x,shift false y
let place gs o=let x,y=position gs o.p.x o.p.y in x+o.ex,y+o.ey
let advance world old action=
 match action with
 |Add o->assert(world.(o.p.id)=None);world.(o.p.id)<-Some(place old.gaps o)
 |Remove o->assert(world.(o.p.id)=Some(place old.gaps o));world.(o.p.id)<-None
 |(Open g|Close g)->
  let u,v=position old.gaps (g.pos-1)(g.pos-1)in
  let t=axis g u v+1 in
  let w=match action with Open _->g.width|_-> -g.width in
  Array.iteri(fun i->function None->()|Some(x,y)->
   let n=axis g x y in
   if n>=t then(assert(n>=t-w);world.(i)<-Some(if g.vertical then x+w,y else x,y+w)))world
let validate repr c s world seen step=
 let present=Array.make(Array.length world)false in
 let width,height=extent s.gaps 65536 in
 let l=(step*1237)mod 49000 and t=(step*1979)mod 47000 in
 let r=l+18000 and b=t+20000 in
 let rec walk query x y w h c=
  if query&&(x>=r||y>=b||x+w<=l||y+h<=t)then []else
  match Option.get(peek c)with
  |Items a->Array.fold_left(fun acc p->
    let u,v=if repr=Absolute then p.x,p.y else x+p.x,y+p.y in
    assert(world.(p.id)=Some(u,v)&&u>=x&&u<x+w&&v>=y&&v<y+h);
    if not query then(assert(not present.(p.id));present.(p.id)<-true);
    if u>=l&&u<r&&v>=t&&v<b then p.id::acc else acc)[]a
  |Sub cs->Array.fold_left(fun acc->function None->acc|Some(i,j,a,b,d)->
    let u,v=if repr=Absolute then i,j else x+i,y+j in
    assert(u>=x&&v>=y&&u+a<=x+w&&v+b<=y+h);
    walk query u v a b d @ acc)[]cs in
 let all query=walk query 0 0 width height c in
 let ids=all false in assert(all true=ids);
 let coords=Dynarray.create()in
 Array.iteri(fun id p->assert(present.(id)=Option.is_some p);
  Option.iter(fun(x,y)->Dynarray.add_last coords (x*100000+y))p)world;
 let a=Dynarray.to_array coords in Array.sort compare a;
 assert(not(Hashtbl.mem seen a));Hashtbl.add seen a ()
let run k seed rep repr (initial,actions)=
 let n=10000 in
 let keys,pts,_=generate n k seed in
 let times=Array.make 385 0. in
 let world=Array.make 10136 None and seen=Hashtbl.create 385 in
 let check=mode="check"||mode="smoke" in
 if check then(
  Array.iter(fun p->world.(p.id)<-Some(position initial.gaps p.x p.y))pts;
  L.iter(fun o->world.(o.p.id)<-Some(place initial.gaps o))initial.objects);
 set_mode(if counts then Performance else Timing);Gc.full_major();
 let tag=Printf.sprintf "%d,%d,%d,%s" k seed rep (if repr=Relative then "relative_coord"else "absolute_coord")in
 let start=Sys.time()in
 let _,tree=prepare n (source keys pts k)in
 let slot=cell(Symbol.text "edits")initial in
 let root=thunk(Symbol.text "index")demand(repr,tree,slot)in
 let state=ref initial in
 for i=0 to (if mode="smoke" then 6 else 384)do
  if counts then(reset_stats();signals:=0;readers:=0;checks:=0);
  if i>0 then(
   let action=actions.(i-1)in
   if check then advance world !state action;
   state:=apply !state action;put slot !state);
  let c=force root in
  times.(i)<-(Sys.time()-.start)*.1e6;
  if counts then(let s=stats()in Printf.printf "%s,%d,%s,%d,%d,%d,%d,%d,%d,%d\n" tag i (if i=0 then "build"else kind actions.(i-1)) !signals !readers !checks s.reevaluations s.misses s.puts s.forces)
  else if check then validate repr c !state world seen i
 done;
 if timed then(print_string tag;Array.iter(Printf.printf ",%.0f")times;print_newline());
 if check then Printf.printf "%s,%d\n" tag (Hashtbl.length seen)
let ()=L.iter(fun seed->
 let inputs=schedule seed in
 if mode="check" then (
  let initial,actions=inputs in
  let f=open_out_gen [Open_creat;Open_append;Open_text]0o644 "rolling-actions.csv"in
  let log i a=let id,x,y,w=match a with
   |Open g|Close g->(if g.vertical then "x"else "y"),g.pos,0,g.width
   |Add o|Remove o->string_of_int o.p.id,o.p.x,o.p.y,max o.ex o.ey in
   Printf.fprintf f "%d,%d,%s,%s,%d,%d,%d\n" seed i (kind a) id x y w in
  L.iter(fun g->log 0 (Open g))initial.gaps;
  L.iter(fun o->log 0 (Add o))initial.objects;
  Array.iteri(fun i a->log(i+1)a)actions;close_out f);
 L.iter(fun k->for rep=1 to (if timed then 6 else 1)do
 L.iter(fun r->run k seed rep r inputs)(if (rep+seed)mod 2=0 then[Absolute;Relative]else[Relative;Absolute])
 done)[8;9])[12345;12346;12347]
