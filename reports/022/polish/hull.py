from pathlib import Path as P
q=P('../../021/study')
quick=(q/'quick.ml').read_text()
s=quick.split('let sample')[0].replace('let edits=128','let edits=32')
s+=(q/'cloud.ml').read_text().split('let inputs:')[0].replace('|"circle"->500000000.', '|"circle"->10000000000000.').replace('assert(abs x','assert(scenario="circle" || abs x')
s+="""
let height_level=k
let names=Array.init n Symbol.nat
let boundary i=Symbol.whole_level names.(i)>=k
let det u v w z = float u *. float v -. float w *. float z
let cross (x,y) (u,v) (i,j)=det (xs.(u)-xs.(x)) (j-y) (v-y) (xs.(i)-xs.(x))
let turn a b c=cross (a,initial.(a))(b,initial.(b))(c,initial.(c))
let before i j=xs.(i)<xs.(j)||xs.(i)=xs.(j)&&initial.(i)<initial.(j)
let policy=Sys.argv.(5)
let isolated=policy="isolate"
let mode=Sys.argv.(6)
"""
s+=quick[quick.index('let fresh ys'):quick.index('let chunks=ref')].replace('>0','>0.').replace('<0','<0.').replace('let p=pt i in let z','if active.(i) then let p=pt i in let z')
v=(q/'scaling/single.ml').read_text().replace('int cell array','(int*bool) list cell array').replace('"omit")(-1)','"omit")[]').replace('if undo then -1 else i','if undo then [] else [i,true]')
v=v.replace('if get_eq !slots.(owner.(i)) i then !second,i else i,-1','''i,!second
let absent i=(get_at !slots.(owner.(i)) [Proj.key i]:bool option)<>None
let plan (a,b,t)=
 let i,second=winner a b t in
 i,second,split a i b (-1) t
let partition a b t=
 match t with
 |Fork _ when isolated ->
   let i,second,pair=memo(Symbol.call names.(a)(Symbol.tag names.(b)"geometry")) plan (a,b,t)in
   if absent i then second,(if second<0 then E,E else split a second b i t)else i,pair
 |_->let i,second=winner a b t in
   let p,skip=if absent i then second,i else i,-1 in
   p,(if p<0 then E,E else split a p b skip t)
let sides t=split 0 (n-1) 0 (-1)t''')
v=v.replace('let p,skip=winner a b t in','let p,(l,r)=partition a b t in').replace('let l,r=split a p b skip t in','').replace('let u,l=split 0 b 0 (-1)t in','let u,l=if isolated then memo(Symbol.text "sides") sides t else sides t in')
if __import__('sys').argv[1]=='count':
 v=v.replace('let n=Array.length xs in','let n=Array.length xs in scanned:= !scanned+n;').replace('let z=turn a b i in','incr merged;let z=turn a b i in')
print(s+v)
print((q/'scaling/verify.ml').read_text().split(' let update,ask')[0])
print(P('drive.ml').read_text())
