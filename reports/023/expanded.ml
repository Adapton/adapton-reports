(* Expose the data and recursive calls as real cells and thunks for a small
   teaching trace. This changes the granularity of Report 021. *)
let sym fmt=Printf.ksprintf Symbol.text fmt
type source = Leaf of int array | Branch of source cell * source cell
let rec publish = function
 |E->assert false
 |Block a->cell(sym "input-%d" a.(0))(Leaf a),a.(0)
 |Fork(l,r)->let a,i=publish l in let b,j=publish r in
   cell(sym "gap-%d" j)(Branch(a,b)),i
let rec read t=match get t with
 |Leaf a->Block a
 |Branch(a,b)->let x=read a in let y=read b in Fork(x,y)
type link = End | Next of entry cell
and entry = { id:int; key:Symbol.t; tail:link cell }
let reserve i close =
 let label=if close then "close"else string_of_int i in
 let key=if close then Symbol.tag names.(i)"close"else names.(i)in
 let tail=cell_at(sym "tail-%s" label)in
 let c=cell(sym "cons-%s" label){id=i;key;tail}in Next c,tail
let rec hull(a,b,t,dest,rest)=
 match t with
 |E->put dest rest
 |_->let p,skip=winner a b t in
   if p<0 then put dest rest else(
    let mid,tail=reserve p false in
    let l,r=split a p b skip t in
    memo(sym "solve-%d-%d" a p)hull(a,p,l,dest,mid);
    memo(sym "solve-%d-%d" p b)hull(p,b,r,tail,rest))
let solve input =
 let a=0 and b=n-1 in
 let start,d1=reserve a false in let mid,d2=reserve b false in let last,finish=reserve a true in
 let l,r=split a b a (-1)(read input)in
 memo(sym "solve-%d-%d" a b)hull(a,b,l,d1,mid);
 memo(sym "solve-%d-%d" b a)hull(b,a,r,d2,last);
 put finish End;start
let rec pack link =
 let buf=Dynarray.create()in
 let finish next=let chunk=Dynarray.to_array buf in Some{name=snd chunk.(0);chunk;next}in
 let rec go=function
 |End->if Dynarray.is_empty buf then None else finish(thunk(Symbol.text "end")nil())
 |Next c as item->
    let v=get c in
    if not(Dynarray.is_empty buf)&&chunk_boundary v.key height_level then
      finish(thunk(Symbol.tag v.key "more")pack item)
    else(Dynarray.add_last buf(v.id,v.key);go(get v.tail))in
 go link
let run input =
 let first=memo(Symbol.text "solve")solve input in
 chunk_stream_tree(memo(Symbol.text "head")pack first)
let ()=
 set_mode History;
 let t,_,_,_=make_input()in let input,_=publish t in
 let root=thunk(Symbol.text "demand")run input in
 let demand()=snapshot (force root) []in
 let i=changes.(0)in
 demand();put !slots.(owner.(i))i;demand();put !slots.(owner.(i))(-1);demand();
 print_endline(History.to_json(history()))
