"""Run with the OCaml run directory printed by rankbuild.py. Count calls with a changed budget alone."""
import subprocess,sys,shutil,os,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
 for p in Path(sys.argv[1]).glob('*.ml'):shutil.copy(p,tmp)
 os.chdir(tmp)
 p=Path('level_tree.ml')
 s=p.read_text().replace('let rec ranked (','''let budget_changes = ref 0
let inspect_call name f ((a,b,c,d) as args) =
 (match Engine.node_find (Engine.resolve name) with
  |Some(Engine.N_thunk t) when t.body.f==Obj.repr f && Option.is_some t.result ->
    let prev:int=Obj.obj (Obj.field t.body.arg 3) in
    if d<>prev && Engine.same_value t.body.arg (Obj.repr (a,b,c,prev)) then incr budget_changes
  |_->());
 memo name f args
let rec ranked (''').replace('memo (Symbol.tag cl.name "orec1") ranked_tail','inspect_call (Symbol.tag cl.name "orec1") ranked_tail').replace('memo (Symbol.tag cl.name "orec2") ranked','inspect_call (Symbol.tag cl.name "orec2") ranked')
 p.write_text(s)
 p=Path('handles.ml')
 p.write_text(p.read_text().replace('ask();ts.', 'T.budget_changes:=0;ask();Printf.eprintf "%d %d %d\\n" i !T.budget_changes (stats()).misses;ts.'))
 subprocess.run(['bash','-ec','ocamlopt -I +unix -o probe unix.cmxa $(ocamldep -sort *.ml)'],check=True)
 for seed in [12345,12346,12347]:
  s=subprocess.run(['./probe','count','anchor',str(seed),'random','1','8','50000'],env=dict(os.environ,DEMAND='150'),capture_output=True,text=True,check=True)
  rows=[list(map(int,row.split())) for row in s.stderr.splitlines()][1:]
  print(seed,rows[42],sum(r[1] for r in rows),sum(r[2] for r in rows))
