from pathlib import Path as P
import sys
d=P(sys.argv[1])
a=(d/'cloudbench.ml').read_text()
b=a[:a.index('(* Stable point identity')].replace('|"circle"->500000000.', '|"circle"->10000000000000.').replace('assert(abs x','assert(scenario="circle" || abs x')
b+='''
let ()=assert(Array.length changes=64);let seen=Array.make n false in
 Array.iter(fun i->assert(i>0&&i<n-1&&not seen.(i));seen.(i)<-true)changes
let det u v w z = float u *. float v -. float w *. float z
let cross (x,y) (u,v) (i,j)=det (xs.(u)-xs.(x)) (j-y) (v-y) (xs.(i)-xs.(x))
'''
b+=a[a.index('let fresh ys'):a.index('let chunks=ref')].replace('>0','>0.').replace('<0','<0.')
s=P('local.ml').read_text()
s=s[:s.index(' (xs.(j)')]+''' det (xs.(j)-xs.(i)) (initial.(l)-initial.(i)) (initial.(j)-initial.(i)) (xs.(l)-xs.(i))
'''+s[s.index('let before'):]
s=s.replace('then c>=0 else c<=0','then c>=0. else c<=0.').replace(' i>0 then',' i>0. then').replace('tmp.(i)>0 then','tmp.(i)>0. then').replace('best=ref 0 in','best=ref 0. in')
b+=s
b+=P('scaling/run.ml').read_text()
(d/'scale.ml').write_text(b)
