open Adapton
module T=Level_tree
type point={id:int;x:int;y:int;mark:bool}
type block=point array * int
type quad=Bucket of int * point array | Fork of quad array
type node=Points of point array | Children of node cell option array
let vacant=Bucket(0,[||])
let quadrant bit p=((p.x lsr bit) land 1)+2*((p.y lsr bit) land 1)
let split bit xs =
 let buf=Array.init 4(fun _->Dynarray.create()) in
 Array.iter(fun p->Dynarray.add_last buf.(quadrant bit p) p)xs;
 Array.map Dynarray.to_array buf
let marked xs=Array.fold_left(fun s p->if p.mark then s+1 else s)0 xs
let rec classify bit xs =
 let m=marked xs in
 if Array.length xs=0 then vacant else if m<2 || bit<0 then Bucket(m,xs)
 else Fork(Array.map(classify(bit-1))(split bit xs))
let active (a,skip)=
 if skip<0 then a else Array.init(Array.length a-1)(fun i->a.(if i<skip then i else i+1))
let leaf _ b=classify 15 (active b)
let children bit=function
 |Fork a->a
 |Bucket(_,xs)->Array.map(fun a->Bucket(marked a,a))(split bit xs)
let rec join (path,bit,a,b)=match a,b with
 |Bucket(_, [||]),t|t,Bucket(_, [||])->t
 |Bucket(i,x),Bucket(j,y) when i+j<2 || bit<0->Bucket(i+j,Array.append x y)
 |_->let l=children bit a and r=children bit b in
  Fork(Array.init 4(fun j->
   let p=path^string_of_int j in
   memo (Symbol.text p) join (p,bit-1,l.(j),r.(j))))
let combine gap l r=within_space (Symbol.tag gap "join")(fun()->join ("J",15,l,r))
let rec publish(path,q)=
 let node=match q with
 |Bucket(_,xs)->Points xs
 |Fork a->Children(Array.mapi(fun j t->
   match t with Bucket(_, [||])->None |_->
   let p=path^string_of_int j in Some(memo(Symbol.text("emit-"^p))publish(p,t)))a) in
 cell(Symbol.text path)node
let reduce tree=T.reduce tree (Bucket(0,[||])) leaf combine
let build tree=publish("Q",memo(Symbol.text "partition") reduce tree)
(* Outer construction from K-cut blocks, with a direct handle per ID. *)
type source=Chunk of Symbol.t*point array|Pair of Symbol.t*source*source
let source keys points k =
 let starts=Dynarray.create()in
 Array.iteri(fun i s->if i=0 || Symbol.whole_level s>=k then Dynarray.add_last starts i) keys;
 let len=Dynarray.length starts in
 let at i=if i=len then Array.length keys else Dynarray.get starts i in
 let rec go lo hi=if hi=lo+1 then Chunk(keys.(at lo),Array.sub points (at lo) (at hi-at lo))
 else (let m=ref(lo+1)in
 for i=lo+2 to hi-1 do if Symbol.level keys.(at i)>Symbol.level keys.(at !m)then m:=i done;
 Pair(keys.(at !m),go lo !m,go !m hi))in go 0 len
let incremental n src =
 let owner=Array.make n None in
 let rec input=function
 |Chunk(s,xs)->
   let c=cell(Symbol.tag s "items")(T.Element(s,(xs,-1)))in
   Array.iteri(fun i p->owner.(p.id)<-Some(c,s,xs,i))xs;c
 |Pair(symbol,a,b)->let left=input a in let right=input b in
   cell(Symbol.tag symbol "fork")(T.Binary{left;right;symbol;level=Symbol.level symbol})in
 let tree=input src in
 let root=thunk(Symbol.text "index")build tree in
 let edit id remove=let c,s,xs,i=Option.get owner.(id)in
  put c (T.Element(s,(xs,if remove then i else -1))) in
 edit,(fun()->force root),tree
let rec export c=match Option.get(peek c)with
 |Points xs->Bucket(marked xs,xs)
 |Children cs->Fork(Array.map(function None->vacant|Some c->export c)cs)
(* A downstream client observes only output cells. *)
let rec range (x,y,side,c) (l,t,r,b as box)=
 if x>=r||y>=b||x+side<=l||y+side<=t then [] else
 match Option.get(peek c)with
 |Points xs->Array.fold_left(fun ids p->if l<=p.x&&p.x<r&&t<=p.y&&p.y<b then p.id::ids else ids)[]xs
 |Children cs->let h=side/2 in
  Array.mapi(fun j child->match child with None->[]|Some child->range(x+j mod 2*h,y+j/2*h,h,child)box)cs|>Array.to_list|>Stdlib.List.concat
