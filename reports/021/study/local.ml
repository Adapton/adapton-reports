(* A summary holds two x-monotone chains, each in increasing x order.
   The lower chain is read backwards on export. *)
let turn i j l =
 (xs.(j)-xs.(i))*(initial.(l)-initial.(i))-
 (initial.(j)-initial.(i))*(xs.(l)-xs.(i))
let before i j=xs.(i)<xs.(j)||xs.(i)=xs.(j)&&initial.(i)<initial.(j)
let combine upper a b=
 let na=Array.length a and nb=Array.length b in
 let out=Array.make(na+nb)0 and m=ref 0 and i=ref 0 and j=ref 0 in
 while !i<na|| !j<nb do
   let x=if !j=nb|| !i<na&&before a.(!i)b.(!j)then(
     let v=a.(!i)in incr i;v)else(let v=b.(!j)in incr j;v)in
   while !m>=2 && (let c=turn out.(!m-2)out.(!m-1)x in if upper then c>=0 else c<=0)do decr m done;
   out.(!m)<-x;incr m
 done;
 if !m=na+nb then out else Array.sub out 0 !m
let join (a,b)(c,d)=combine true a c,combine false b d

(* QuickHull with a private candidate buffer per evaluated leaf. *)
let local (lo,hi) absent =
 let a=ref(-1) and b=ref(-1)in
 for i=lo to hi-1 do if i<>absent then(
   if !a<0||before i !a then a:=i;
   if !b<0||before !b i then b:=i)done;
 if !a<0 then [||],[||] else if !a= !b then [|!a|],[|!a|]else
 let tmp=Array.make(hi-lo)0 in
 let side u v=
   let m=ref 0 in
   for i=lo to hi-1 do if i<>absent&&turn u v i>0 then(tmp.(!m)<-i;incr m)done;
   let rec go u v l r rest=
     if l=r then rest else (
       let p=ref tmp.(l) and best=ref 0 in
       for i=l to r-1 do
         let z=tmp.(i)in let h=turn u v z in
         if h> !best||h= !best&&before z !p then(p:=z;best:=h)
       done;
       let p= !p in
       let mid=ref l in
       for i=l to r-1 do if turn u p tmp.(i)>0 then(
         let x=tmp.(i)in tmp.(i)<-tmp.(!mid);tmp.(!mid)<-x;incr mid) done;
       let stop=ref !mid in
       for i= !mid to r-1 do if turn p v tmp.(i)>0 then(
         tmp.(!stop)<-tmp.(i);incr stop)done;
       go u p l !mid (p::go p v !mid !stop rest)) in
   u::go u v 0 !m [v] in
 let up=side !a !b in Array.of_list up,Array.of_list(L.rev(side !b !a))
let closed (u,l)=
 let pt i=i,initial.(i) in
 L.map pt(Array.to_list u @ L.tl(L.rev(Array.to_list l)))
let boundary i=Symbol.whole_level names.(i)>=height_level
let leaf (span,c)=local span (get c)
let merge (a,b)=let x=force a in let y=force b in join x y
let build engine=
 let owner=Array.make n 0 and ranges=ref [] and lo=ref 0 in
 for i=1 to n do
   if i=n||boundary i then(
     ranges:=(!lo,i):: !ranges;lo:=i)
 done;
 let ranges=Array.of_list(L.rev !ranges) in
 Array.iteri(fun j(l,r)->Array.fill owner l (r-l)j)ranges;
 let len=Array.length ranges in
 let gaps=Array.map(fun(i,_)->Symbol.level names.(i))ranges in
 let left=Array.make len (-1) and right=Array.make len (-1)in
 let stack=Stack.create()in
 for i=1 to len-1 do
   while not(Stack.is_empty stack)&&gaps.(Stack.top stack)<=gaps.(i)do
     left.(i)<-Stack.pop stack done;
   if not(Stack.is_empty stack)then right.(Stack.top stack)<-i;
   Stack.push i stack
 done;
 let root=ref(-1) in while not(Stack.is_empty stack)do root:=Stack.pop stack done;
 let depth=ref 0 in
 let rec fold level gap l leaf branch=
   if gap<0 then(depth:=max !depth level;leaf l)else(
     let a=fold(level+1)left.(gap)l leaf branch in
     let b=fold(level+1)right.(gap)gap leaf branch in branch gap a b)in
 let longest=Array.fold_left(fun x(l,r)->max x(r-l))0 ranges in
 if engine then(
   let slots=Array.map(fun(l,_)->cell(Symbol.tag names.(l)"skip")(-1))ranges in
   let root=fold 0 !root 0
     (fun j->thunk (Symbol.tag names.(fst ranges.(j))"local")leaf (ranges.(j),slots.(j)))
     (fun j a b->thunk(Symbol.tag names.(fst ranges.(j))"combine")merge(a,b)) in
   (fun i undo->put slots.(owner.(i))(if undo then -1 else i)),(fun()->force root),len,longest, !depth)
 else(
   let slots=Array.make len (-1) in
   let query()=fold 0 !root 0 (fun j->local ranges.(j)slots.(j))(fun _->join)in
   (fun i undo->slots.(owner.(i))<-(if undo then -1 else i)),query,len,longest, !depth)
