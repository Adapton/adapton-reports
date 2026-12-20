(* Stable point identity here is x. Include both endpoints. *)
type page={lo:int; values:int array cell}
let pages:page array ref=ref [||]
let owner:int array ref=ref [||]
let indices=ref [||]
let max_len=ref 0
let setup_y y =
 let ids=Array.make n 0 and starts=ref [0] and j=ref 0 in
 for i=1 to n-1 do
   if Symbol.whole_level names.(i)>=height_level then (
     incr j;starts:=i:: !starts);
   ids.(i)<- !j
 done;
 let bounds=Array.of_list (L.rev (n:: !starts)) in
 pages:=Array.init (!j+1)(fun p->
   let lo=bounds.(p) in let len=bounds.(p+1)-lo in
   max_len:=max !max_len len;
   {lo;values=cell (Symbol.tag names.(lo) "ys") (Array.sub y lo len)});
 owner:=ids;indices:=Array.init !max_len Proj.index
let page i= !pages.(!owner.(i))
let read i path=
 let p=page i in get_at p.values (!indices.(i-p.lo)::path)
let point i=i,(read i []:int)
let inspect i=let p=page i in (Option.get(peek p.values)).(i-p.lo)
let edit i v=
 let p=page i in let a=Array.copy(Option.get(peek p.values)) in
 a.(i-p.lo)<-v;put p.values a
