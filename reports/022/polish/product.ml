open Engine
let seed=int_of_string Sys.argv.(1)
let dense=Sys.argv.(2)="dense"
let k=int_of_string Sys.argv.(3)
let side=Sys.argv.(4)
let inc=Sys.argv.(5)="inc"
let mode=Sys.argv.(6)
let n=if dense then 128 else 512
let degree=if dense then n else 8
let rng=Random.State.make [|seed|]
(* CSR inputs. Each row samples distinct nonzeros. *)
let generate ()=Array.init n(fun _->
 let a=Array.init n Fun.id in
 for i=0 to degree-1 do
  let j=i+Random.State.int rng(n-i)in let x=a.(i)in a.(i)<-a.(j);a.(j)<-x
 done;
 let cols=Array.sub a 0 degree in Array.sort compare cols;
 Array.map(fun j->j,1+Random.State.int rng 9)cols)
let a=generate() and b=generate()
let cuts=Array.init n(fun i->Symbol.whole_level(Symbol.nat i))
let starts=Array.init n Fun.id |> Array.to_list |> List.filter(fun i->i=0||cuts.(i)>=k)|>Array.of_list
let m=Array.length starts
let stop i=if i+1=m then n else starts.(i+1)
let size i=stop i-starts.(i)
let owner=Array.make n 0
let ()=Array.iteri(fun i l->Array.fill owner l (size i)i)starts
let edits=Array.init 16(fun _->
 let r=Random.State.int rng n and i=Random.State.int rng degree in
 let c,_=(if side="A"then a else b).(r).(i)in
 r,c,(if side="A"then owner.(r)else owner.(c)))
(* Each immutable block has a single omission cell. One absent entry at a time. *)
let blocks=Array.init m(fun j->Array.map(fun row->
 Array.of_list(List.filter(fun (v,_)->owner.(v)=j)(Array.to_list row)))b)
let packed rows=if dense then Array.map(Array.map snd)rows else [||]
let values=packed a and values_b=packed b
let chunks=Array.map packed blocks
let left=ref [||] and right=ref [||]
let omit=ref(-1,-1)
let work=ref 0 and tiles=ref 0
type result=Leaf of int*int*int array array|Branch of result*result
let multiply i j lo hi rows off len (ar,ac) (br,bc)=
 if mode="count"then incr tiles;
 let out=Array.init (hi-lo)(fun u->
  let r=lo+u in let row=Array.make len 0 in
  if dense then (
   let source=values.(r) and block=if inc then chunks.(j)else values_b in
   for v=0 to n-1 do
    if r<>ar || v<>ac then (
     let x=source.(v) and line=block.(v)in
     for t=0 to len-1 do
      if v<>br || t+off<>bc then (
       row.(t)<-row.(t)+x*line.(t))
     done)
   done)
  else (
  Array.iter(fun (v,x)->if r<>ar || v<>ac then
    Array.iter(fun(c,y)->if v<>br||c<>bc then (
      row.(c-off)<-row.(c-off)+x*y))rows.(v))a.(r));
  if dense then row else (
   let packed=Dynarray.create()in
   Array.iteri(fun v x->if x<>0 then (Dynarray.add_last packed (off+v);Dynarray.add_last packed x))row;
   Dynarray.to_array packed))in
 Leaf(i,j,out)
let rec demand (i,p,j,q)=
 let name i p j q=Symbol.text(Printf.sprintf "tile-%d-%d-%d-%d" i p j q)in
 let child i p j q=memo(name i p j q)demand(i,p,j,q)in
 let split l h=
  let best=ref(l+1)in
  for u=l+2 to h-1 do if cuts.(starts.(u))>cuts.(starts.(!best))then best:=u done;
  !best in
 if p-i>1 && p-i>=q-j then let u=split i p in Branch(child i u j q,child u p j q)
 else if q-j>1 then let v=split j q in Branch(child i p j v,child i p v q)
 else multiply i j starts.(i)(stop i)blocks.(j)starts.(j)(size j)(get !left.(i))(get !right.(j))
let fresh ()=
 let x,y=if side="A"then !omit,(-1,-1)else (-1,-1),!omit in
 multiply 0 0 0 n b 0 n x y
let verify tree=
 let actual=Array.make_matrix n n 0 in
 let rec visit=function
 | Branch(l,r)->visit l;visit r
 | Leaf(i,j,rows)->Array.iteri(fun t row->
    let dst=actual.(starts.(i)+t)in
    if dense then Array.blit row 0 dst starts.(j)(Array.length row)
    else for u=0 to Array.length row/2-1 do dst.(row.(2*u))<-row.(2*u+1)done)rows in
 visit tree;
 let plain x side'=
  let y=Array.make_matrix n n 0 in
  Array.iteri(fun r row->Array.iter(fun(c,v)->if side<>side'||(r,c)<> !omit then y.(r).(c)<-v)row)x;y in
 let aa=plain a "A" and bb=plain b "B" in
 for i=0 to n-1 do
  let expected=Array.make n 0 in
  for u=0 to n-1 do
   if aa.(i).(u)<>0 then for j=0 to n-1 do expected.(j)<-expected.(j)+aa.(i).(u)*bb.(u).(j)done
  done;
  assert(expected=actual.(i))
 done
let ()=
 set_mode(if mode="count"then Performance else Timing);
 let init s=Array.init m(fun i->cell(Symbol.tag(Symbol.nat starts.(i))s)(-1,-1))in
 if inc then(left:=init "left";right:=init "right");
 let task=ref None and elapsed=ref 0. in
 Gc.full_major();
 for i=0 to 32 do
  reset_stats();signals:=0;work:=0;tiles:=0;
  let t=Sys.time()in
  if i=0 then(if inc then task:=Some(thunk(Symbol.text "product")demand(0,m,0,m)))
  else(let r,c,h=edits.((i-1)/2)in
   let v=if i mod 2=1 then (r,c)else(-1,-1)in
   if inc then put (if side="A"then !left.(h)else !right.(h))v else omit:=v);
  let answer=if inc then force(Option.get !task)else fresh()in
  elapsed:= !elapsed+.(Sys.time()-.t)*.1e6;
  if mode="check"then (
    if i>0 then (let r,c,_=edits.((i-1)/2)in omit:=(if i mod 2=1 then r,c else -1,-1));
    verify answer);
  let z=stats()in
  Printf.printf "%.0f %d %d %d %d %d %d %d\n" !elapsed !signals z.reevaluations z.misses z.gets !tiles !work m
 done
