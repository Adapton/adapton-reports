"""Reuse the published drivers and generate separate count and timing builds."""
import sys
from pathlib import Path
def read(name):return Path(name+'.ml').read_text()
def sub(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
q=read('quick').split('let run rep alg')[0]
q=sub(q,'Array.init n(fun _->sample())','Array.init n(fun i->if scenario="arc" then -256*i*i else sample())')
q=sub(q,'|"small"->','|"arc"|"small"->')
q=sub(q,'let champion (','let running (')
q=sub(q,'let rec reduce (arg,t)',read('peek_max')+'\n'+read('tournament')+'\nlet rec reduce (arg,t)')
q=sub(q,'memo (Symbol.tag s "leaf") champion (arg,xs)','leaf s arg xs')
it=read('iterator').split('let run rep (alg,level)')[0]
it=it[:it.index(' let i,_=within_space')]+''' let p=within_space (Symbol.tag s "max") (fun()->
   if !method_id="segment" then memo (Symbol.text "certify") peek_segment ((a,b),t)
   else (let i,_=reduce ((true,(a,b)),t) in point i)) in
 let i=fst p in
'''+it[it.index(' let l,r=split_filter'):]
s='let probes=Array.make 5 0\n'+q+'\n'+it+'\n'+read('peek_run')
d=Path(sys.argv[1])
(d/'timed.ml').write_text(s)
s='let building=ref true\nlet seen=ref []\nlet probes=Array.make 5 0\nlet add n=probes.(n)<-probes.(n)+1\n'+s.split("\n",1)[1]
s=sub(s,'let y = Option.get (peek','add 0; let y = Option.get (peek')
s=sub(s,'if above test line i (snd !winner) then','add 1; if above test line i (snd !winner) then')
s=sub(s,'winner:=i,cross a b (point i)','(add 2;(if !building then seen:=i:: !seen);winner:=i,cross a b (point i))')
s=sub(s,'let p = point winner in','add 2; (if !building then seen:=winner:: !seen); let p = point winner in')
s=sub(s,'if above true line i limit','add 1; if above true line i limit')
s=sub(s,'let i=fst p in','''let i=fst p in
 if !building then (
  L.iter(fun x->if x<>i then add 3) !seen;
  seen:=[];add 4);''')
s=s.replace("let ask,export=make","building:=true;seen:=[];let ask,export=make").replace("let built=Array.copy probes in","building:=false;let built=Array.copy probes in")
(d/'count.ml').write_text(s)
