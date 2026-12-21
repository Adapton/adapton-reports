(* Select the requested item by median-of-three partitioning. Keys include
   original position, so there are no ties during selection. *)
let rec select a k l h =
 if l<h then (
  let m=(l+h)/2 in
  let x=a.(l) and y=a.(m) and z=a.(h) in
  let p=Int.max (Int.min x y) (Int.min (Int.max x y) z) in
  let i=ref l and j=ref h in
  while !i <= !j do
   while a.(!i)<p do incr i done;
   while a.(!j)>p do decr j done;
   if !i <= !j then (
    let t=a.(!i) in a.(!i)<-a.(!j);a.(!j)<-t;incr i;decr j)
  done;
  if k <= !j then select a k l !j else if k >= !i then select a k !i h)
let prefix a cuts rank =
 let x=Array.copy a in
 select x (rank-1) 0 (Array.length x-1);
 let pivot=x.(rank-1) in
 let stop=Array.fold_left(fun b c->if c>pivot then Int.min b c else b)max_int cuts in
 let m=ref rank in
 for j=rank to Array.length x-1 do
  if x.(j)<stop then (x.(!m)<-x.(j);incr m)
 done;
 let ans=Array.sub x 0 !m in
 Array.stable_sort Int.compare ans;ans
let () =
 let arg i=int_of_string Sys.argv.(i) in
 let n=arg 1 and seed=arg 2 and rank=arg 3 and check=arg 4<>0 in
 let next s=s:=((!s*48271)land 0xffffffff)mod 0x7fffffff; !s in
 let r=ref seed in
 let a=Array.init n(fun i->next r mod(137*n)*n+i) in
 let cuts=Array.init(Array.length Sys.argv-5)(fun j->a.(arg (5+j))) in
 let u=ref(seed+71) and w=ref(seed+107) and ids=Array.init n Fun.id in
 let edits=Array.init 128(fun i->let j=i+next u mod(n-i)in
  let p=ids.(j)in ids.(j)<-ids.(i);p,next w mod(137*n)*n+p)in
 let times=Array.make 129 0. in
 Gc.full_major();
 let start=Unix.gettimeofday() in
 for i=0 to 128 do
  if i>0 then (let p,x=edits.(i-1)in a.(p)<-x);
  let ans=Sys.opaque_identity(prefix a cuts rank)in
  times.(i)<-1e9*.(Unix.gettimeofday()-.start);
  if check then (
   let gold=Array.copy a in Array.stable_sort Int.compare gold;
   assert(ans=Array.sub gold 0 (Array.length ans));Printf.printf "%d\n" (Array.length ans))
 done;
 if not check then (print_string "[";Array.iteri(fun i x->Printf.printf "%s%.0f"(if i=0 then "" else ",")x)times;print_endline "]")
