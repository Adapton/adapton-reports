"""Assemble two native drivers using the Report 021 sources."""
from pathlib import Path
import sys
def read(s):return Path(s+'.ml').read_text()
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
q=read('quick').split('let run rep alg')[0]
q=replace(q,'Array.init n(fun _->sample())','Array.init n(fun i->if scenario="arc" then -256*i*i else sample())')
q=replace(q,'|"small"->','|"arc"|"small"->')
q=replace(q,'let rec reduce (arg,t)',read('tournament')+'\nlet rec reduce (arg,t)')
q=replace(q,'memo (Symbol.tag s "leaf") champion (arg,xs)','leaf s arg xs')
q+='\n'+read('iterator').split('let run rep (alg,level)')[0]+'\n'+read('tour_run')
q='let probe=Array.make 3 0 and build=Array.make 6 0\n'+q
d=Path(sys.argv[1])
(d/'timed.ml').write_text(q)
q='let exact=ref []\n'+q
q=replace(q,'assert(i>=0);\n let p=point i in',"""assert(i>=0);
 L.iter (fun x->if x<>i then build.(5)<-build.(5)+1) !exact;
 exact:=[]; let p=point i in""")
q=replace(q,'let winner=ref (-1,0) in','''let len=Array.length chunk in
 probe.(0)<-probe.(0)+len;
 build.(0)<-build.(0)+len;
 build.(1)<-build.(1)+1;
 build.(2)<-max build.(2) len;
 let winner=ref (-1,0) in''')
q=replace(q,'winner:=i,cross a b (point i)','(exact:=i:: !exact;probe.(1)<-probe.(1)+1;winner:=i,cross a b (point i))')
q=replace(q,'let j= !gap in','probe.(2)<-probe.(2)+1;let j= !gap in')
q=replace(q,'let start=Sys.time() in','exact:=[];Array.fill probe 0 3 0;Array.fill build 0 6 0;let start=Sys.time() in')
q=replace(q,'let snapshot=Array.copy probe in','''build.(3)<-probe.(1); build.(4)<-probe.(2);
  let initial_build=Array.copy build in
  let snapshot=Array.copy probe in''')
q=replace(q,'Array.iter(Printf.printf ",%d") build;', 'Array.iter(Printf.printf ",%d") initial_build;')
(d/'count.ml').write_text(q)