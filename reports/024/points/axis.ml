(* Ordered by original-space cut position. A marked cut starts a leaf.
   Prefix widths restart in every leaf. Forks cache the subtree total. *)
module Axis = struct
 type item={key:int;level:int;sum:int}
 type t=E|Leaf of item array|Fork of {l:t;r:t;priority:int;first:item;last:int;total:int}
 let total=function E->0|Leaf a->a.(Array.length a-1).sum|Fork f->f.total
 let first=function Leaf a->a.(0)|Fork f->f.first|E->assert false
 let last=function Leaf a->a.(Array.length a-1).key|Fork f->f.last|E->assert false
 let fork l r=match l,r with E,t|t,E->t|_->
  Fork{l;r;priority=(first r).level;first=first l;last=last r;total=total l+total r}
 let rank=function Fork f->f.priority|_-> -1
 (* The earliest seam wins ties. *)
 let rec join a b=match a,b with E,t|t,E->t|_->
  let p=(first b).level in
  match a,b with
  |Fork f,_ when f.priority>=p && f.priority>=rank b->fork f.l (join f.r b)
  |_,Fork f when f.priority>p->fork (join a f.l) f.r
  |_->fork a b
 let rec take_first=function
 |E->assert false|Leaf a->a,E
 |Fork f->let a,t=take_first f.l in a,fork t f.r
 let rec extend t b=match t with
 |E->Leaf b
 |Leaf a->let n=total t in Leaf(Array.append a (Array.map(fun v->{v with sum=n+v.sum})b))
 |Fork f->fork f.l (extend f.r b)
 let concat a b=match a,b with E,t|t,E->t|_->
  if (first b).level>=4*Symbol.level_unit then join a b
  else let head,rest=take_first b in join (extend a head) rest
 let upper a x=
  let rec go lo hi=if lo>=hi then lo else
   let m=(lo+hi)/2 in if a.(m).key<=x then go (m+1) hi else go lo m
  in go 0 (Array.length a)
 let rec split t x=match t with
 |E->E,E
 |_ when x<(first t).key->E,t
 |_ when x>=last t->t,E
 |Leaf a->let i=upper a x in let w=a.(i-1).sum in
   Leaf(Array.sub a 0 i),Leaf(Array.init (Array.length a-i)(fun j->
    let v=a.(i+j) in {v with sum=v.sum-w}))
 |Fork f->if x<last f.l then let l,r=split f.l x in l,fork r f.r
   else let l,r=split f.r x in fork f.l l,r
 let insert t g=
  let level=Symbol.level(Symbol.tag (Symbol.nat g.pos) (if g.vertical then "x-cut" else "y-cut")) in
  let a,b=split t g.pos in concat (concat a (Leaf[|{key=g.pos;level;sum=g.width}|])) b
 let remove t g=let a,b=split t g.pos in concat (fst(split a (g.pos-1))) b
 let rec prefix t x=match t with
 |E->0
 |Fork f->if x<=(last f.l) then prefix f.l x else total f.l+prefix f.r x
 |Leaf a->let i=upper a x in if i=0 then 0 else a.(i-1).sum
 let rec lengths=function E->[]|Leaf a->[Array.length a]|Fork f->lengths f.l @ lengths f.r
end
type indexed={xs:Axis.t;ys:Axis.t;live:obj list}
let update s=function
 |Open g->if g.vertical then {s with xs=Axis.insert s.xs g} else {s with ys=Axis.insert s.ys g}
 |Close g->if g.vertical then {s with xs=Axis.remove s.xs g} else {s with ys=Axis.remove s.ys g}
 |Add o->{s with live=o::s.live}
 |Remove o->{s with live=L.filter(fun z->z.p.id<>o.p.id)s.live}
let build_axes s=L.fold_left(fun z g->update z (Open g)){xs=Axis.E;ys=Axis.E;live=s.objects}s.gaps
let rec emit (repr,path,q,x,y,side,tx,ty,xs,ys,os)=
 let v=match q with
 |Bucket(_,a)->
   let ox,oy=if repr=Relative then x,y else 0,0 in
   let encode p ex ey=
    let dx=Axis.prefix xs p.x and dy=Axis.prefix ys p.y in
    {p with x=p.x+tx+dx+ex-ox;y=p.y+ty+dy+ey-oy}in
   let ps=if xs=Axis.E && ys=Axis.E && tx=0 && ty=0 && ox=0 && oy=0 then a
    else Array.map(fun p->encode p 0 0)a in
   Items(if os=[] then ps else Array.append ps (Array.of_list(L.map(fun o->encode o.p o.ex o.ey)os)))
 |Fork cs->
   let h=side/2 in
   let west,east=Axis.split xs (x+h) and north,south=Axis.split ys (y+h) in
   Sub(Array.mapi(fun j t->
    let u=x+j mod 2*h and v=y+j/2*h in
    let objects=L.filter(fun o->o.p.x>=u&&o.p.x<u+h&&o.p.y>=v&&o.p.y<v+h)os in
    match t,objects with Bucket(_, [||]),[]->None|_->
    let cx,dx=if j mod 2=0 then west,0 else east,Axis.total west in
    let cy,dy=if j<2 then north,0 else south,Axis.total north in
    let ax,ay,sx,sy=match repr with
     |Absolute->u+tx+dx,v+ty+dy,tx+dx,ty+dy
     |Relative->u-x+dx,v-y+dy,0,0 in
    let child=path^string_of_int j in
    let link=memo(Symbol.text("emit-"^child))emit(repr,child,t,u,v,h,sx,sy,cx,cy,objects)in
    Some(ax,ay,h+Axis.total cx,h+Axis.total cy,link))cs)in
 cell(Symbol.text path)v
let demand (repr,t,slot)=
 let q=memo(Symbol.text "partition")reduce t in
 let s=get slot in emit(repr,"Q",q,0,0,65536,0,0,s.xs,s.ys,s.live)
