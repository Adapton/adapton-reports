"""Run in reports/028 with PORT set to the pinned adapton-ml/src and OUT to a scratch directory."""
from pathlib import Path as P
import os,shutil,subprocess
root=P(os.environ['OUT']).resolve();root.mkdir(exist_ok=True)
port=P(os.environ['PORT'])
def read(s):return P('../'+s).read_text()
bridge="""//Provides: bench_arg
//Requires: caml_string_of_jsstring
function bench_arg(i){return caml_string_of_jsstring(globalThis.benchArgs[i]||"")}
//Provides: bench_time
function bench_time(u){return globalThis.performance.now()/1000}
//Provides: bench_emit
function bench_emit(v){globalThis.out.push(v);return 0}
"""
common="""open Adapton
external arg_at:int->string="bench_arg"
external browser_now:unit->float="bench_time"
external emit:float->unit="bench_emit"
let args=Array.init 8 arg_at
let number i=int_of_string args.(i)
let measuring=args.(1)="count"
let reset_counts()=if measuring then (reset_stats();signals:=0;Counters.clear())
let record work=if measuring then(let s=stats() in Stdlib.List.iter(fun v->emit(float_of_int v))[!signals;s.reevaluations;s.misses;s.gets;s.puts;work])
"""
for name in ['reverse','scope','quad','sort']:
 d=root/name;d.mkdir(exist_ok=True)
 for mod in 'adapton engine symbol siphash history proj level_tree list list_tree hash_trie loop random counters'.split():
  shutil.copy(port/(mod+'.ml'),d)
 def sub(file,old,new):
  p=d/(file+'.ml');s=p.read_text();assert old in s,old;p.write_text(s.replace(old,new))
 sub('engine','let set_signaled','let signals=ref 0\nlet set_signaled')
 sub('engine','    x.signaled <- b;', '    if b && !counting && not x.signaled then incr signals; x.signaled <- b;')
 sub('counters','if Engine.history_mode () then','if Engine.history_mode () then')
 sub('counters','else Hashtbl.replace','else if !Engine.counting then Hashtbl.replace')
 # Explicit 32-bit wrap, followed by unsigned reduction before conversion to an OCaml int.
 sub('random','((state * 48271) land 0xFFFF_FFFF) mod 0x7fffffff','Int64.(to_int (rem (logand (mul (of_int state) 48271L) 0xffffffffL) 0x7fffffffL))')
 if name=='reverse':
  s=read('022/study/reverse.ml').split('let ()=\n let mode=')[0]
  s=s[:s.index(' if mode="time" then (')]+''' if mode="time" then Array.iter emit times
let ()=trial args.(1) (number 2) (number 3) (number 4) 1 (args.(5)="inc")
'''
  s=s.replace('set_mode Timing','set_mode(if measuring then Performance else Timing)').replace('  let p=if e=0','  reset_counts();let p=if e=0').replace('  if mode="check"', '  if measuring then record(Counters.get "items"); if mode="check"').replace('let chunk=reverse b','Counters.add "items" (Array.length(snd b));let chunk=reverse b')
 elif name=='scope':
  s=read('026/multi.ml').replace('"counts"','"count"')
  s=s[:s.index('  if mode="count" then Printf')]+'''  if measuring then record !work
 )times;
 if mode="time" then Array.iter emit times
'''
 elif name=='quad':
  ix=read('024/points/index.ml').replace('   let p=path^string_of_int j in','   match l.(j),r.(j) with Bucket(_, [||]),t|t,Bucket(_, [||])->t|_->\n   let p=path^string_of_int j in',1)
  ix=ix.replace('let source keys',read('024/points/fuse.ml')+'\nlet source keys').replace('let leaf _ b=classify','let leaf _ b=Counters.add "items" (Array.length(fst b));classify')
  (d/'index.ml').write_text(ix)
  s=read('024/points/driver.ml').split('let ()=if trace')[0].replace('Observe.capture();','').replace('signals:=0;readers:=0;checks:=0','signals:=0;Counters.clear()')
  s=s.replace('  {id;x;y;mark','  let x,y=if args.(6)="cluster" then(let c=R.int rng 8 in 4096+(c mod 4)*16384+x/8,12288+(c/4)*32768+y/8)else x,y in\n  {id;x;y;mark')
  s=s[:s.index('  if counts then(let s=stats')]+'''  if counts then record(Counters.get "items")
'''+s[s.index('  else if not timed then'):]
  s=s[:s.index(' if timed then(Printf')]+''' if timed then Array.iter emit times
let ()=trial (number 2) (number 3) (number 4) 1 (args.(5)="inc")
'''
 else:
  sh=read('025/sweep.sh')
  s=sh.split("<<'DRIVER'\n")[1].split('\nDRIVER')[0]
  s=s[:s.index('let edits=')]+'''let edits=
 let a=ref(seed+71) and b=ref(seed+107) and ids=Array.init n Fun.id in
 Array.init 128(fun i->a:=Random.next !a;b:=Random.next !b;
 let j=i+ !a mod(n-i)in let p=ids.(j)in ids.(j)<-ids.(i);p,!b mod(137*n))
let ()=
 set_mode(if measuring then Performance else Timing);
 let times=Array.make 129 0. and a=Array.copy raw in
 let start=browser_now()in
 let edit,ask,inspect=if policy="fresh"then fresh raw else build "direct" raw k in
 for i=0 to 128 do
  reset_counts();
  if i>0 then(let p,x=edits.(i-1)in edit p x;a.(p)<-fst a.(p),x);
  ask();times.(i)<-(browser_now()-.start)*.1e6;
  if measuring then record(Counters.get "chunkMerged");
  if mode="check" && policy<>"fresh" then(let expected=Array.copy a in Array.stable_sort(fun (_,u)(_,v)->Int.compare u v)expected;ignore(inspect expected))
 done;
 if mode="time" then Array.iter emit times
'''
  s=s.replace('edit p x;a.(p)','edit p x;if mode="check" then a.(p)')
  patch=sh.split("<<'PATCH'\n")[1].split('\nPATCH')[0]
  subprocess.run(['python3','-c',patch],cwd=d,check=True)
  sub('level_tree','Sys.argv.(2)="anchor" || Sys.argv.(2)="pin"','true')
 (d/'driver.ml').write_text(common+s.replace('Sys.argv','args').replace('Sys.time()','browser_now()'))
 (d/'bridge.js').write_text(bridge)
 subprocess.run('ocamlc -no-check-prims -o test.byte $(ocamldep -sort *.ml) && js_of_ocaml compile --target-env browser --wrap-with-fun=trial --opt=2 bridge.js test.byte -o ../'+name+'.js',cwd=d,shell=True,check=True)
