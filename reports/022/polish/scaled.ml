open Engine
let seed=int_of_string Sys.argv.(1)
let dense=Sys.argv.(2)="dense"
let k=int_of_string Sys.argv.(3)
let side=Sys.argv.(4)
let inc=Sys.argv.(5)="inc"
let mode=Sys.argv.(6)
let n=int_of_string Sys.argv.(7)
let ()=set_mode(if mode="count"then Performance else Timing);Gc.full_major()
let gen=Sys.time()
let degree=if dense then n else 8
let rng=Random.State.make [|seed|]
(* CSR inputs. Each row samples distinct nonzeros. *)
let generate ()=
 let a=Array.init n Fun.id and swaps=Array.make degree 0 in
 Array.init n(fun _->
 for i=0 to degree-1 do
  let j=i+Random.State.int rng(n-i)in swaps.(i)<-j;let x=a.(i)in a.(i)<-a.(j);a.(j)<-x
 done;
 let cols=if dense then Array.init n Fun.id else Array.sub a 0 degree in
 for i=degree-1 downto 0 do
  let j=swaps.(i)in let x=a.(i)in a.(i)<-a.(j);a.(j)<-x
 done;
 if not dense then Array.sort compare cols;
 Array.map(fun j->j,1+Random.State.int rng 9)cols)
let a=generate() and b=generate()
let prep=Sys.time()
let cuts=if not inc then [||] else Array.init n(fun i->Symbol.whole_level(Symbol.nat i))
let starts=if not inc then [|0|] else Array.init n Fun.id |> Array.to_list |> List.filter(fun i->i=0||cuts.(i)>=k)|>Array.of_list
let m=Array.length starts
let stop i=if i+1=m then n else starts.(i+1)
let size i=stop i-starts.(i)
let owner=if inc then Array.make n 0 else [||]
let ()=if inc then Array.iteri(fun i l->Array.fill owner l (size i)i)starts
let edits=Array.init 16(fun _->
 let r=Random.State.int rng n and i=Random.State.int rng degree in
 let c,_=(if side="A"then a else b).(r).(i)in
 r,c,(if not inc then 0 else if side="A"then owner.(r)else owner.(c)))
(* Each immutable block has a single omission cell. One absent entry at a time. *)
(* Split the sorted rows in one pass. A dense block copies only values. *)
let blocks=if not inc || dense then [||] else (
 let dst=Array.init m(fun _->Array.make n [||])in
 Array.iteri(fun r row->
   let rec loop u=if u<degree then (
    let j=owner.(fst row.(u))and v=ref(u+1)in
    while !v<degree && owner.(fst row.(!v))=j do incr v done;
    dst.(j).(r)<-Array.sub row u (!v-u);
    loop !v)
   in loop 0)b;dst)
let packed rows=if dense then Array.map(Array.map snd)rows else [||]
let values=packed a and values_b=if inc then [||]else packed b
let chunks=if inc && dense then Array.init m(fun j->
 Array.map(fun row->Array.init(size j)(fun c->snd row.(starts.(j)+c)))b)else [||]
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
 else multiply i j starts.(i)(stop i)(if dense then [||]else blocks.(j))starts.(j)(size j)(get !left.(i))(get !right.(j))
let fresh ()=
 let x,y=if side="A"then !omit,(-1,-1)else (-1,-1),!omit in
 multiply 0 0 0 n b 0 n x y
(* Independent integer reference. Compute the full product once. Any
   single omission subtracts exactly one contribution in an affected entry. *)
let reference=lazy(
 let aa=Array.make_matrix n n 0 and bb=Array.make_matrix n n 0 in
 let fill x y=Array.iteri(fun i row->Array.iter(fun(j,v)->y.(i).(j)<-v)row)x in
 fill a aa;fill b bb;
 let c=Array.make_matrix n n 0 in
 for i=0 to n-1 do
  for v=0 to n-1 do
   if aa.(i).(v)<>0 then Array.iter(fun(j,y)->c.(i).(j)<-c.(i).(j)+aa.(i).(v)*y)b.(v)
  done
 done;aa,bb,c)
let verify tree=
 let aa,bb,c=Lazy.force reference in
 let r,s= !omit and entries=ref 0 in
 let rec visit=function
 | Branch(l,u)->visit l;visit u
 | Leaf(i,j,rows)->
  assert(Array.length rows=size i);
  Array.iteri(fun t row->
   let x=starts.(i)+t in
   let cur=ref 0 in
   for y=starts.(j)to stop j-1 do
    let z=if dense then row.(y-starts.(j))else
      if !cur<Array.length row && row.(!cur)=y then(cur:= !cur+2;row.(!cur-1))else 0 in
    let lost=if r<0 then 0 else if side="A" && x=r then aa.(r).(s)*bb.(s).(y)
      else if side="B" && y=s then aa.(x).(r)*bb.(r).(s)else 0 in
    assert(c.(x).(y)-lost=z);incr entries
   done;
   assert(dense || !cur=Array.length row))rows
 in visit tree;assert(!entries=n*n)
let ()=
 set_mode(if mode="count"then Performance else Timing);
 let init s=Array.init m(fun i->cell(Symbol.tag(Symbol.nat starts.(i))s)(-1,-1))in
 if inc then(left:=init "left";right:=init "right");
 let task=ref None and elapsed=ref 0. in
 let ready=Sys.time()in
 elapsed:=(ready-.prep)*.1e6;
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
  Printf.printf "%.0f %d %d %d %d %d %d %d %.0f %.0f %d\n" !elapsed !signals z.reevaluations z.misses z.gets !tiles !work m ((ready-.prep)*.1e6) ((prep-.gen)*.1e6) (Array.fold_left max 0 (Array.init m size))
 done
