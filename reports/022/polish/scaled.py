"""Build the size sweep from the original pilot kernel and instrument setup."""
from pathlib import Path
import subprocess
p=Path('product.ml').read_text()
p=p.replace('let n=if dense then 128 else 512','let n=int_of_string Sys.argv.(7)\nlet ()=set_mode(if mode="count"then Performance else Timing);Gc.full_major()\nlet gen=Sys.time()')
p=p.replace('let generate ()=Array.init n(fun _->\n let a=Array.init n Fun.id in','''let generate ()=
 let a=Array.init n Fun.id and swaps=Array.make degree 0 in
 Array.init n(fun _->''').replace('let x=a.(i)in','swaps.(i)<-j;let x=a.(i)in')
p=p.replace('let cols=Array.sub a 0 degree in Array.sort compare cols;', '''let cols=if dense then Array.init n Fun.id else Array.sub a 0 degree in
 for i=degree-1 downto 0 do
  let j=swaps.(i)in let x=a.(i)in a.(i)<-a.(j);a.(j)<-x
 done;
 if not dense then Array.sort compare cols;''')
p=p.replace('let cuts=Array.init','''let prep=Sys.time()
let cuts=if not inc then [||] else Array.init''').replace('let starts=Array.init','let starts=if not inc then [|0|] else Array.init')
p=p.replace('let owner=Array.make n 0','let owner=if inc then Array.make n 0 else [||]').replace('let ()=Array.iteri','let ()=if inc then Array.iteri').replace('r,c,(if side','r,c,(if not inc then 0 else if side')
p=p[:p.index('let blocks=')]+'''(* Split the sorted rows in one pass. A dense block copies only values. *)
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
''' +p[p.index('let left='):]
p=p.replace('(stop i)blocks.(j)','(stop i)(if dense then [||]else blocks.(j))')
p=p[:p.index('let verify tree=')]+'''(* Independent integer reference. Compute the full product once. Any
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
''' +p[p.index('let ()=\n set_mode'):]
p=p.replace(' Gc.full_major();\n for i=0',' let ready=Sys.time()in\n elapsed:=(ready-.prep)*.1e6;\n for i=0')
p=p.replace('%.0f %d %d %d %d %d %d %d\\n','%.0f %d %d %d %d %d %d %d %.0f %.0f %d\\n').replace('!tiles !work m\n','!tiles !work m ((ready-.prep)*.1e6) ((prep-.gen)*.1e6) (Array.fold_left max 0 (Array.init m size))\n')
Path('scaled.ml').write_text(p)
subprocess.run(['bash','-c',Path('product.sh').read_text().replace('product.ml','scaled.ml').replace('product-$','scaled-$')],check=True)
