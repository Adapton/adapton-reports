"""Run with the path to adapton-ml at 50a9af89e1cdd272d6c6b3f2ee9efc8536a445d8."""
from pathlib import Path
import json
import shutil
import subprocess as sp
import sys
import tempfile

repo = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
client = repo/'tools/report030/polished'
trial = (client/'reversal.ml').read_text()
# Use the port's trial and its full output check with the gallery's
# deterministic remove/restore pair. No Incremental code is needed.
source = trial[:trial.index('let leaf name')] + trial[trial.index('let trial mode'):trial.index(' if mode="time"')]
source = source[:source.index(' let rng=')]+''' let positions=[|int_of_string Sys.argv.(1)|]in
 set_mode History;
''' + source[source.index(' let times='):]
source = source[:source.index(' let edit,ask,inspect=')]+''' let edit,ask,inspect=Eager.build reverse chunks in
 for e=0 to 2 do
''' + source[source.index('  let p=if e=0'):]
source = source.replace('ask();times','ask();Observe.capture();times')
source += '''
()
let () = trial "check" 24 2 12345 0 true; print_endline (History.to_json (history ()))
'''
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    for name in 'adapton engine symbol siphash history proj level_tree list list_tree hash_trie loop random counters'.split():
        shutil.copy(repo/'src'/(name+'.ml'), d)
    # Log field links in the untimed inspector, outside graph evaluation.
    eager = (client/'eager.ml').read_text()
    eager = eager.replace('let inspect () = match', r"""let rec links t = match Option.get (peek t) with
    | T.Binary {left;right;_} ->
        let name c = Symbol.to_string (cell_name c) in
        Printf.eprintf "%s %s %s\n" (name t) (name left) (name right);
        links left; links right
    | _ -> () in
  let inspect () =
    Printf.eprintf "@\n"; links input; Option.iter links !output;
    match""")
    (d/'eager.ml').write_text(eager)
    shutil.copy(here.parent/'observe.ml',d)
    (d/'example.ml').write_text(source)
    files = sp.check_output(['ocamldep','-sort',*sorted(p.name for p in d.glob('*.ml'))],cwd=d,text=True)
    sp.run(['ocamlopt','-o','example',*files.split()],cwd=d,check=True)
    for i in (6,16):
        (d/'values.txt').write_text('')
        with (here/f'eager-{i}-links.txt').open('w') as links:
            raw = sp.check_output(['./example',str(i)],cwd=d,text=True,stderr=links)
        trace = json.loads(raw)
        sites = {n['nodeId'][0] for n in trace['nodes'] if n['node']['type']=='thunk'}
        assert len(sites)==5
        (here/f'eager-{i}.json').write_text('\n'.join(line.rstrip() for line in raw.splitlines())+'\n')
        shutil.copy(d/'values.txt',here/f'eager-{i}-values.txt')
