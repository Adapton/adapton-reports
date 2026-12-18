"""python3 probe.py /path/to/hazel/src/adapton_ml > probe.csv
Pinned Hazel 003843e50c773cb4115891fb9c432ce5127b15d5, native OCaml 5.3.0, dune 3.
The original checkout is read-only. Each sample starts a new process.
"""
from pathlib import Path
from subprocess import check_call, check_output
import os, sys, tempfile
src = Path(sys.argv[1])
tree = """let tree lp thunks lo hi =
  let n = hi - lo in
  let level i = Symbol.level lp.symbols.(fst lp.chunks.(lo+i)) in
  let left = Array.make n (-1) and right = Array.make n (-1) in
  let stack = Array.make n 0 and top = ref (-1) in
  for i = 0 to n-1 do
    let h = level i in
    (* Strict comparison retains the first maximum on ties. *)
    while !top >= 0 && level stack.(!top) < h do
      left.(i) <- stack.(!top);
      decr top
    done;
    if !top >= 0 then right.(stack.(!top)) <- i;
    incr top;
    stack.(!top) <- i
  done;
  let rec build i =
    if i < 0 then None else
    let c = lo+i in
    let l = build left.(i) and r = build right.(i) in
    Some (thunk (node_name lp.name lp.symbols.(fst lp.chunks.(c))) run_node (l, thunks.(c), r))
  in
  if n = 0 then None else build stack.(0)

"""
paths = """(* Up to 1023 binary paths through depth 9. *)
let paths = Hashtbl.create 32
let path_symbol path =
  if String.length path > 10 then Symbol.text path else
  match Hashtbl.find_opt paths path with
  | Some s -> s
  | None -> let s = Symbol.text path in Hashtbl.add paths path s; s
let node_name name path = Symbol.call name (path_symbol path)
let child_fields = [| [Proj.Field 1]; [Proj.Field 2] |]
"""
variants = ['base','trie','loop','both']
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'src').mkdir()
    (root/'dune-project').write_text('(lang dune 3.0)')
    (root/'src/dune').write_text('(library (name adapton))')
    (root/'dune').write_text('(executable (name space) (libraries adapton))')
    (root/'space.ml').write_bytes(Path(__file__).with_name('space.ml').read_bytes())
    for v in variants:
        for f in src.glob('*.ml'):
            s=f.read_text()
            if v in ('loop','both') and f.name=='loop.ml':
                s=s[:s.index('let rec tree lp')]+tree+s[s.index('(** [make ~name'):]
            if v in ('trie','both') and f.name=='hash_trie.ml':
                s=s.replace('let node_name name path = Symbol.call name (Symbol.text path)',paths)
                s=s.replace('[ Proj.Field (1 + bit k i) ]','child_fields.(bit k i)')
                assert 'child_fields.(bit k i)' in s and paths in s
            (root/'src'/f.name).write_text(s)
        check_call(['dune','build','space.exe','--profile','release'],cwd=root)
        (root/v).write_bytes((root/'_build/default/space.exe').read_bytes())
        (root/v).chmod(0o700)
    for m in ('B1','B5','direct'):
        for n in (100,400,1000):
            def run(v,trace='0'):
                return check_output([root/v,str(n),m],env=dict(os.environ,TRACE=trace))
            ref=run('base','1')
            for v in variants[1:]:
                assert ref==run(v,'1'), (v,n,m)
    print('variant,trial,n,method,stage,nodes,edges,bytes,gets,puts,analyses,cpu_ms')
    for n in (100,400,1000):
        for m in ('B1','B5','direct'):
            for trial in range(12):
                i=trial%4
                for v in variants[i:]+variants[:i]:
                    for line in run(v).decode().splitlines():
                        print(v,trial,line,sep=',',flush=True)
