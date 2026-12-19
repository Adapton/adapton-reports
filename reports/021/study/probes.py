"""Add diagnostic counters to a disposable copy. Never used for timings."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def patch(path,edits):
 s=path.read_text()
 for a,b in edits:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 path.write_text(s)
p='let probes=Array.make 7 0\nlet inc i n=probes.(i)<-probes.(i)+n\n'
patch(root/'engine.ml',[
 ('let edge_signaled (x : edge) =',p+'let edge_signaled (x : edge) = inc 0 1;'),
 ('let rec force_slot ?repairing ?(proj = Proj.none) (s : slot) (t : thunk_node) : value =','let rec force_slot ?repairing ?(proj = Proj.none) (s : slot) (t : thunk_node) : value =\n  if Option.is_some repairing then inc 1 1;'),
 ('let (edge : edge) = trace.(i) in','let (edge : edge) = trace.(i) in inc 2 1;')])
patch(root/'bench.ml',[
 ('let winner=ref (-1,0) in','inc 3 (Array.length chunk); let winner=ref (-1,0) in'),
 ('let a=ref [] and b=ref [] in','inc 4 (Array.length chunk); let a=ref [] and b=ref [] in'),
 ('|Hull(a,b,t)::rest->','|Hull(a,b,t)::rest->inc 5 1;'),
 ('else advance ((point i,s)::acc) rest','else (inc 6 1; advance ((point i,s)::acc) rest)'),
 ('reset_stats();put !cells.(i) v;\n   let edit','reset_stats();Array.fill probes 0 7 0;put !cells.(i) v;\n   let edit'),
 ('let s=stats() in\n   assert(export()', '''let s=stats() in
   Printf.eprintf "%d,%s,%d,%s,%d" seed scenario level alg (j+1);
   Array.iter (Printf.eprintf ",%d") probes;Printf.eprintf "\\n";
   assert(export()''')])
